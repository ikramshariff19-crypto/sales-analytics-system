import os
from typing import List
import csv


# -----------------------------
# Q1 / Main pipeline function
# -----------------------------
def read_sales_file(file_path: str) -> List[str]:
    """
    Reads sales data file handling encoding issues.
    Returns list of raw lines.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Input file not found: {file_path}")

    encodings = ("utf-8", "latin-1", "cp1252")

    for enc in encodings:
        try:
            with open(file_path, "r", encoding=enc, errors="strict") as f:
                return f.readlines()
        except UnicodeDecodeError:
            continue

    # fallback
    with open(file_path, "r", encoding="latin-1", errors="replace") as f:
        return f.readlines()


# -----------------------------
# Q2 Task 1.1 function
# -----------------------------
def read_sales_data(filename: str) -> List[str]:
    """
    Reads sales data from file handling encoding issues.
    Skips header and empty lines.
    """
    encodings = ("utf-8", "latin-1", "cp1252")

    try:
        for enc in encodings:
            try:
                with open(filename, "r", encoding=enc, errors="strict") as f:
                    lines = f.readlines()
                break
            except UnicodeDecodeError:
                continue
        else:
            with open(filename, "r", encoding="latin-1", errors="replace") as f:
                lines = f.readlines()
    except FileNotFoundError:
        print(f"Error: File not found: {filename}")
        raise

    cleaned = []
    header_skipped = False
    for ln in lines:
        if not ln.strip():
            continue
        low = ln.lower().replace(" ", "")
        if not header_skipped and "transactionid|date|productid" in low:
            header_skipped = True
            continue
        cleaned.append(ln.strip())

    return cleaned


# -----------------------------
# Output helpers
# -----------------------------
def write_clean_csv(output_path: str, records: list[dict]) -> None:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    if not records:
        return
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)


def write_text(output_path: str, content: str) -> None:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)
