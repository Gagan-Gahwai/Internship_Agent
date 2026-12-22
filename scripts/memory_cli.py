import sys

from internship_agent.memory import block_company, load_memory, save_memory, unblock_company

WORK_MODES = ["onsite", "remote", "hybrid"]


def show(memory):
    preferences = memory["preferences"]
    print("locations      :", preferences["locations"])
    print("work modes     :", preferences["work_modes"])
    print("paid only      :", preferences["paid_only"])
    print("not interested :", memory["blocked_companies"])


def main():
    memory = load_memory()
    arguments = sys.argv[1:]

    if len(arguments) == 0 or arguments[0] == "show":
        show(memory)
        return

    command = arguments[0]
    values = arguments[1:]

    if command == "locations":
        memory["preferences"]["locations"] = values
    elif command == "modes":
        for mode in values:
            if mode not in WORK_MODES:
                print("modes can only be: onsite, remote, hybrid")
                return
        memory["preferences"]["work_modes"] = values
    elif command == "paid-only":
        if len(values) != 1 or values[0] not in ["on", "off"]:
            print("use: paid-only on   or   paid-only off")
            return
        memory["preferences"]["paid_only"] = values[0] == "on"
    elif command == "block":
        name = " ".join(values)
        if not block_company(memory, name):
            print("not added: the name is empty or already in the list")
    elif command == "unblock":
        name = " ".join(values)
        if not unblock_company(memory, name):
            print("this company was not in the list")
    else:
        print("unknown command:", command)
        print("commands: show, locations, modes, paid-only, block, unblock")
        return

    save_memory(memory)
    show(memory)


if __name__ == "__main__":
    main()