"""Offline CSV cleanup with explicit key selection and spreadsheet-safe export."""
import csv
import io
from pathlib import Path


def clean(text, key):
    reader = csv.reader(io.StringIO(text.lstrip("\ufeff"), newline=""), strict=True)
    try:
        headers = [cell.strip() for cell in next(reader)]
    except StopIteration:
        raise ValueError("The CSV is empty.") from None
    if not headers or any(not h for h in headers) or len(set(headers)) != len(headers):
        raise ValueError("Column names must be nonempty and unique.")
    if key not in headers:
        raise ValueError("Choose a column from the CSV header.")
    index = headers.index(key)
    seen, rows, duplicates, blank_keys = set(), [], 0, 0
    for number, row in enumerate(reader, 2):
        if not row:
            continue
        if len(row) != len(headers):
            raise ValueError(f"Record {number} has {len(row)} fields, expected {len(headers)}.")
        row = [cell.strip() for cell in row]
        value = row[index].casefold()
        if not value:
            blank_keys += 1
        elif value in seen:
            duplicates += 1
            continue
        else:
            seen.add(value)
        rows.append(row)
    return headers, rows, {"kept": len(rows), "duplicates_removed": duplicates, "blank_keys_kept": blank_keys}


def safe_cell(value):
    # Prefix cells that spreadsheet applications may interpret as formulas.
    return "'" + value if value.startswith(("\t", "\r", "\n")) or value.lstrip().startswith(("=", "+", "-", "@")) else value


def export(headers, rows):
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow([safe_cell(x) for x in headers])
    writer.writerows([safe_cell(x) for x in row] for row in rows)
    return output.getvalue()


def read_headers(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as source:
        try:
            return [v.strip() for v in next(csv.reader(source, strict=True))]
        except StopIteration:
            return []
