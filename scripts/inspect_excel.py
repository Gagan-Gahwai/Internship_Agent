from openpyxl import load_workbook

from internship_agent.config import get_settings


def main() -> None:
    settings = get_settings()
    path = settings.data_dir / settings.output_filename
    rows = list(load_workbook(path).active.iter_rows(values_only=True))
    header = rows[0]
    print("file:", path)
    print("columns:", header)
    print("data rows:", len(rows) - 1)
    for row in rows[1:6]:
        item = dict(zip(header, row))
        print("-", str(item.get("Title"))[:40], "|", item.get("Searched Role"), "|", item.get("First Seen"))


if __name__ == "__main__":
    main()