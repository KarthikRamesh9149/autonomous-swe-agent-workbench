from datetime import datetime


def parse_rows(text: str) -> list[dict]:
    rows = []
    header = text.strip().splitlines()[0].split(",")
    for line in text.strip().splitlines()[1:]:
        values = line.split(",")
        row = dict(zip(header, values, strict=False))
        row["revenue"] = float(row.get("revenue") or 0)
        row["created_at"] = datetime.fromisoformat(row["created_at"].replace("Z", ""))
        rows.append(row)
    return rows


def duplicate_customers(rows: list[dict]) -> set[str]:
    return set()
