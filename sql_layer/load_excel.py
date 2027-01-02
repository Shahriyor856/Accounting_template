import sqlite3
from datetime import datetime
from pathlib import Path

from openpyxl import load_workbook

BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "accounting.db"
EXCEL_PATH = BASE_DIR.parent / "Accounting.xlsx"


def clean(value):
    """Remove spaces arount text, leave other values as they are."""
    return value.strip() if isinstance(value, str) else value


def read_accounts(wb):
    ws = wb["Accounts"]
    accounts = []
    for row in ws.iter_rows(min_row=2, max_col=5, values_only=True):
        code, name, acc_type, statement, normal_side = (clean(v) for v in row)
        if code is None:
            continue  # empty row
        accounts.append((int(code), name, acc_type, statement, normal_side))
    return accounts


def read_journal(wb, name_to_code):
    ws = wb["Journal"]
    rows, problems = [], []
    for excel_row, row in enumerate(
        ws.iter_rows(min_row=2, max_col=7, values_only=True), start=2
    ):
        date, doc_no, doc_type, description, debit, credit, amount = (
            clean(v) for v in row
        )
        if all(
            v is None
            for v in (date, doc_no, doc_type, description, debit, credit, amount)
        ):
            continue  # empty row
        if not isinstance(date, datetime):
            problems.append(
                f"Row {excel_row}: date is missing or not a real date({date!r})"
            )
            continue
        if not isinstance(amount, (int, float)) or amount <= 0:
            problems.append(
                f"Row {excel_row}: amount must be a positive number({amount!r})"
            )
            continue
        rows.append(
            (
                date.strftime("%Y-%m-%d"),
                doc_no,
                doc_type,
                description,
                name_to_code[debit],
                name_to_code[credit],
                int(amount),
            )
        )
    return rows, problems


def load_excel():
    wb = load_workbook(EXCEL_PATH, data_only=True)
    accounts = read_accounts(wb)
    name_to_code = {a[1]: a[0] for a in accounts}
    journal, problems = read_journal(wb, name_to_code)

    if problems:
        print("Fix these in Excel first:")
        for p in problems:
            print(" -", p)
        return

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("DELETE FROM journal")
    conn.execute("DELETE FROM accounts")
    conn.executemany("INSERT INTO accounts VALUES (?, ?, ?, ?, ?)", accounts)
    conn.executemany(
        "INSERT INTO journal "
        "(date, doc_no, doc_type, description, debit_account, credit_account, amount)"
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        journal,
    )
    conn.commit()
    conn.close()
    print(
        f"Loaded {len(accounts)} accounts and {len(journal)} journal entries into {DB_PATH}"
    )


if __name__ == "__main__":
    load_excel()
