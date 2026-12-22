import json
import random
import re
from datetime import date

from internship_agent.config import get_settings

KEY_WORDS = re.compile(
    "stipend|salary|ctc|paid|unpaid|compensation|₹|inr|rs\\.|lpa|apply|deadline|"
    "last date|last day|closing|closes|remote|hybrid|work from|office|on-site|onsite|"
    "wfh|work mode|work location",
    re.IGNORECASE,
)


def show_key_lines(text):
    shown = 0
    for line in text.splitlines():
        line = line.strip()
        if line and KEY_WORDS.search(line):
            print("   >", line[:200])
            shown = shown + 1
    if shown == 0:
        print("   (no key lines found)")


def ask_work_mode():
    while True:
        answer = input("work mode  o=onsite  r=remote  h=hybrid  n=not said : ").strip().lower()
        if answer == "o":
            return "onsite"
        if answer == "r":
            return "remote"
        if answer == "h":
            return "hybrid"
        if answer == "n":
            return None
        print("   please type o, r, h or n")


def ask_paid():
    while True:
        answer = input("paid?  p=paid  u=unpaid  n=not said : ").strip().lower()
        if answer == "p":
            return True
        if answer == "u":
            return False
        if answer == "n":
            return None
        print("   please type p, u or n")


def ask_stipend():
    while True:
        answer = input("stipend text as written, with the number (Enter = none) : ").strip()
        if answer == "":
            return None
        has_digit = False
        for character in answer:
            if character.isdigit():
                has_digit = True
        if has_digit:
            return answer
        print("   a stipend needs a number. Press Enter if there is none")


def ask_last_date():
    while True:
        answer = input("last date to APPLY as YYYY-MM-DD (Enter = none) : ").strip()
        if answer == "":
            return None
        try:
            date.fromisoformat(answer)
            return answer
        except ValueError:
            print("   please write it like 2026-12-31")


def main():
    settings = get_settings()
    folder = settings.data_dir / "golden"
    labels_path = folder / "labels.json"
    labels = json.loads(labels_path.read_text(encoding="utf-8"))

    todo_names = []
    for name, label in labels.items():
        if label["work_mode"] == "TODO":
            todo_names.append(name)

    random.seed(1)
    random.shuffle(todo_names)

    print("cases to label:", len(todo_names), "| already labeled:", len(labels) - len(todo_names))
    print("Rules: judge from the posting text only. Not sure = not said.")
    print("A walk-in, interview or start date is NOT a last date to apply.")
    print("Tip: label 20 cases first, then run the eval. Type q to stop.")

    done_now = 0
    for name in todo_names:
        label = labels[name]
        text = (folder / "postings" / (name + ".txt")).read_text(encoding="utf-8")

        print()
        print("=" * 70)
        print(name, "|", label["title"], "|", label["company"])
        show_key_lines(text)

        while True:
            command = input("Enter = label this case | f = full text | s = skip | q = quit : ").strip().lower()
            if command == "f":
                print(text)
            else:
                break

        if command == "q":
            break
        if command == "s":
            continue

        label["work_mode"] = ask_work_mode()
        label["is_paid"] = ask_paid()
        label["stipend"] = ask_stipend()
        label["last_date"] = ask_last_date()

        labels_path.write_text(json.dumps(labels, indent=2, ensure_ascii=False), encoding="utf-8")
        done_now = done_now + 1
        print("saved. labeled this session:", done_now)

    print("done. labeled this session:", done_now)


if __name__ == "__main__":
    main()