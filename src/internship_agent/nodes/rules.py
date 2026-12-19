import re
from datetime import date

from internship_agent.guardrails import DEADLINE_WORDS, UNPAID_WORDS
from internship_agent.schemas import Extraction, WorkMode

# ---------- work mode ----------
MODE_PATTERNS: dict[WorkMode, re.Pattern[str]] = {
    WorkMode.HYBRID: re.compile(r"\bhybrid\b", re.I),
    WorkMode.REMOTE: re.compile(r"\bremote\b|\bwork from home\b|\bwfh\b", re.I),
    WorkMode.ONSITE: re.compile(
        r"\bon[\s-]?site\b|\bwork from (?:the )?office\b|\bin[\s-]office\b|\boffice[\s-]based\b",
        re.I,
    ),
}
NEGATION = re.compile(r"\b(?:no|not|without|non)[\s-]*$", re.I)
# "hybrid" can also mean "hybrid models" in data science, so it needs a work label on the line

HYBRID_LABEL = re.compile(
    r"\b(?:work\s?mode|mode of work|work\s?location|work type|work setup|"
    r"work arrangement|workplace|location|job type)\b",
    re.I,
)

HYBRID_CONTEXT = re.compile(
    r"\bhybrid[\s-]+(?:mode|work|working|setup|internship|role|position|opportunity)\b",
    re.I,
)

def _is_negated(line: str, start: int) -> bool:
    return bool(NEGATION.search(line[max(0, start - 12) : start]))


def _find_work_mode(lines: list[str]) -> tuple[WorkMode | None, str | None]:
    found: dict[WorkMode, str] = {}
    for line in lines:
        for mode, pattern in MODE_PATTERNS.items():
            if mode is WorkMode.HYBRID and not HYBRID_LABEL.search(line):
                continue
            for m in pattern.finditer(line):
                if not _is_negated(line, m.start()):
                    found.setdefault(mode, m.group(0))
    if WorkMode.HYBRID in found:
        return WorkMode.HYBRID, found[WorkMode.HYBRID]
    if len(found) == 1:  # two different modes = unclear, so we return nothing
        mode, evidence = next(iter(found.items()))
        return mode, evidence
    return None, None


# ---------- stipend ----------
PAY_KEYWORD = re.compile(r"\b(?:stipend|salary|ctc|compensation|paid)\b", re.I)
SKIP_PAY_LINE = re.compile(
    r"\b(?:ppo|pre[\s-]placement|conversion|after (?:the )?internship|"
    r"post[\s-]internship|full[\s-]time\s+(?:job|role|employment|employee|position|offer))\b",
    re.I,
)
UNPAID_RE = re.compile("|".join(re.escape(w) for w in UNPAID_WORDS), re.I)
_NUM = r"\d+(?:,\d+)*(?:\.\d+)?(?:\s?(?:k|l|lpa|lakhs?|lacs?)\b)?"
_CUR = r"(?:₹|\b(?:rs\.?|inr))\s*"
AMOUNT = re.compile(
    rf"{_CUR}{_NUM}(?:\s*(?:-|–|—|to)\s*(?:{_CUR})?{_NUM})?"
    r"(?:\s*(?:/|per|a)\s*(?:month|year|annum|week))?",
    re.I,
)


def _find_pay(lines: list[str]) -> tuple[bool | None, str | None, str | None]:
    paid: tuple[str, str] | None = None  # (stipend text, evidence)
    unpaid_evidence: str | None = None
    for line in lines:
        if SKIP_PAY_LINE.search(line):
            continue
        m_unpaid = UNPAID_RE.search(line)
        if m_unpaid and unpaid_evidence is None:
            unpaid_evidence = m_unpaid.group(0)
        if paid is None:
            keyword, amount = PAY_KEYWORD.search(line), AMOUNT.search(line)
            if keyword and amount and re.search(r"[1-9]", amount.group(0)):
                start = min(keyword.start(), amount.start())
                end = max(keyword.end(), amount.end())
                paid = (amount.group(0).strip(), line[start:end])
    if paid and unpaid_evidence:  # both found = unclear, so we return nothing
        return None, None, None
    if paid:
        return True, paid[0], paid[1]
    if unpaid_evidence:
        return False, None, unpaid_evidence
    return None, None, None


# ---------- apply deadline ----------
_MONTHS = {
    m: i
    for i, m in enumerate(
        ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"],
        start=1,
    )
}
_MON = r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?"
DATE_PATTERNS = [
    # 31st December 2026 | 31 Dec 2026 | 31-Dec-2026
    (re.compile(rf"\b(\d{{1,2}})(?:st|nd|rd|th)?[\s\-/]+{_MON}[\s\-/,]+(\d{{4}})\b", re.I), "dmy"),
    # December 31, 2026
    (re.compile(rf"\b{_MON}\s+(\d{{1,2}})(?:st|nd|rd|th)?,?\s+(\d{{4}})\b", re.I), "mdy"),
    # 2026-12-31
    (re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b"), "ymd"),
    # 31/12/2026 or 31-12-2026 (day first, as in India)
    (re.compile(r"\b(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})\b"), "dmy_num"),
]
DEADLINE_RE = re.compile("|".join(re.escape(w) for w in DEADLINE_WORDS), re.I)
MAX_GAP = 40  # the date must be close to the deadline word


def _to_date(kind: str, g: tuple[str, ...]) -> date | None:
    try:
        if kind == "dmy":
            return date(int(g[2]), _MONTHS[g[1].lower()[:3]], int(g[0]))
        if kind == "mdy":
            return date(int(g[2]), _MONTHS[g[0].lower()[:3]], int(g[1]))
        if kind == "ymd":
            return date(int(g[0]), int(g[1]), int(g[2]))
        return date(int(g[2]), int(g[1]), int(g[0]))
    except (ValueError, KeyError):
        return None


def _first_date_after(line: str, pos: int) -> tuple[int, int, date] | None:
    best: tuple[int, int, date] | None = None
    for pattern, kind in DATE_PATTERNS:
        for m in pattern.finditer(line, pos):
            parsed = _to_date(kind, m.groups())
            if parsed and (best is None or m.start() < best[0]):
                best = (m.start(), m.end(), parsed)
                break
    return best


def _find_deadline(lines: list[str]) -> tuple[date | None, str | None]:
    for line in lines:
        for keyword in DEADLINE_RE.finditer(line):
            hit = _first_date_after(line, keyword.end())
            if hit and hit[0] - keyword.end() <= MAX_GAP:
                start, end, found = hit
                return found, line[keyword.start() : end]
    return None, None


# ---------- main ----------
def rules_extract(description: str) -> Extraction:
    lines = [line.strip() for line in (description or "").splitlines() if line.strip()]
    mode, mode_evidence = _find_work_mode(lines)
    is_paid, stipend, pay_evidence = _find_pay(lines)
    last_date, date_evidence = _find_deadline(lines)
    return Extraction(
        work_mode=mode,
        work_mode_evidence=mode_evidence,
        is_paid=is_paid,
        is_paid_evidence=pay_evidence,
        stipend=stipend,
        stipend_evidence=pay_evidence if stipend else None,
        last_date=last_date,
        last_date_evidence=date_evidence,
    )