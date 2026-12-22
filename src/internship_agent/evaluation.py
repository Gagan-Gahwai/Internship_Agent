from datetime import date

FIELDS = ["work_mode", "is_paid", "stipend", "last_date"]
WORK_MODES = ["onsite", "remote", "hybrid", None]
IS_PAID_VALUES = [True, False, None]


def digits_only(text):
    result = ""
    for character in str(text):
        if character.isdigit():
            result = result + character
    return result


def same_value(field, expected, predicted):
    if field == "stipend":
        return digits_only(expected) == digits_only(predicted)
    return expected == predicted


def judge(field, expected, predicted):
    if expected is None and predicted is None:
        return "nothing"
    if expected is None:
        return "invented"
    if predicted is None:
        return "missed"
    if same_value(field, expected, predicted):
        return "correct"
    return "wrong"


def precision_recall(counts):
    correct = counts["correct"]
    wrong = counts["wrong"]
    invented = counts["invented"]
    missed = counts["missed"]

    found = correct + wrong + invented
    existing = correct + wrong + missed

    if found == 0:
        precision = None
    else:
        precision = correct / found

    if existing == 0:
        recall = None
    else:
        recall = correct / existing

    return precision, recall


def label_problems(label):
    problems = []
    for field in FIELDS:
        if field not in label:
            problems.append(field + " is missing")
            continue
        value = label[field]
        if value == "TODO":
            problems.append(field + " is still TODO")
        elif field == "work_mode" and value not in WORK_MODES:
            problems.append("work_mode must be onsite, remote, hybrid or null")
        elif field == "is_paid" and value not in IS_PAID_VALUES:
            problems.append("is_paid must be true, false or null (no quotes)")
        elif field == "stipend" and value is not None:
            if not isinstance(value, str) or digits_only(value) == "":
                problems.append("stipend must be text with a number, or null")
        elif field == "last_date" and value is not None:
            try:
                date.fromisoformat(value)
            except (ValueError, TypeError):
                problems.append("last_date must look like 2026-12-31 or be null")
    return problems