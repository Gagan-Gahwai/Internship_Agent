import json
import sys

from internship_agent.config import get_settings
from internship_agent.evaluation import FIELDS, judge, label_problems, precision_recall
from internship_agent.guardrails import verify_extraction
from internship_agent.nodes.rules import rules_extract


def percent(value):
    if value is None:
        return "n/a"
    return str(round(value * 100)) + "%"


def main():
    settings = get_settings()
    run_name = "baseline"
    if len(sys.argv) > 1:
        run_name = sys.argv[1]

    folder = settings.data_dir / "golden"
    labels_path = folder / "labels.json"
    if not labels_path.exists():
        print("No labels.json yet. Run scripts/build_golden.py first.")
        return
    labels = json.loads(labels_path.read_text(encoding="utf-8"))

    counts = {}
    for field in FIELDS:
        counts[field] = {"correct": 0, "wrong": 0, "invented": 0, "missed": 0, "nothing": 0}

    mistakes = []
    skipped = []
    used = 0

    for case_name, label in labels.items():
        problems = label_problems(label)
        if problems:
            skipped.append((case_name, problems[0]))
            continue

        posting_path = folder / "postings" / (case_name + ".txt")
        if not posting_path.exists():
            skipped.append((case_name, "posting file is missing"))
            continue

        description = posting_path.read_text(encoding="utf-8")
        found = verify_extraction(rules_extract(description), description)
        predicted = found.model_dump(mode="json")
        used += 1

        for field in FIELDS:
            result = judge(field, label[field], predicted[field])
            counts[field][result] += 1
            if result in ("wrong", "invented", "missed"):
                mistakes.append((case_name, label["title"], field, result, label[field], predicted[field]))

    print("cases used:", used, "| skipped:", len(skipped))
    for case_name, problem in skipped[:5]:
        print("  skipped", case_name, "-", problem)

    if used == 0:
        print("No labeled cases yet. Fill labels.json and replace every TODO.")
        return

    print()
    print("field         correct  wrong  invented  missed  precision  recall")
    report = {}
    for field in FIELDS:
        c = counts[field]
        precision, recall = precision_recall(c)
        line = field.ljust(12)
        line = line + str(c["correct"]).rjust(8)
        line = line + str(c["wrong"]).rjust(7)
        line = line + str(c["invented"]).rjust(10)
        line = line + str(c["missed"]).rjust(8)
        line = line + percent(precision).rjust(11)
        line = line + percent(recall).rjust(8)
        print(line)

        entry = dict(c)
        entry["precision"] = precision
        entry["recall"] = recall
        report[field] = entry

    print()
    print("mistakes:", len(mistakes))
    for case_name, title, field, result, expected, predicted in mistakes:
        print(" ", case_name, "|", str(title)[:35], "|", field, "|", result, "| expected:", expected, "| got:", predicted)

    report_path = folder / ("report-" + run_name + ".json")
    report_path.write_text(json.dumps({"cases_used": used, "fields": report}, indent=2), encoding="utf-8")
    print()
    print("saved:", report_path)


if __name__ == "__main__":
    main()