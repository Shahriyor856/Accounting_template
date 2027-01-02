import sqlite3
import sys
from datetime import date, datetime
from pathlib import Path

DB_PATH = Path(__file__).parent / "accounting.db"

TRIAL_BALANCE_SQL = """
WITH totals AS (
    SELECT
        a.code, 
        a.name,
        COALESCE((SELECT SUM(amount) FROM journal 
            WHERE debit_account = a.code AND date <= :as_at), 0) AS debit_total,
        COALESCE((SELECT SUM(amount) FROM journal
            WHERE credit_account = a.code AND date <= :as_at), 0) AS credit_total
            FROM accounts a
)
SELECT 
code, 
name, 
debit_total, 
credit_total, 
MAX(debit_total - credit_total, 0) AS balance_dr,
MAX(credit_total - debit_total, 0) AS balance_cr
FROM totals
ORDER BY code
"""


def trial_balance(conn, as_at):
    return conn.execute(TRIAL_BALANCE_SQL, {"as_at": as_at}).fetchall()


def print_trial_balance(as_at):
    conn = sqlite3.connect(DB_PATH)
    rows = trial_balance(conn, as_at)
    conn.close()

    print(f"Trial Balance as at {as_at}")
    print(f"{'Account':<22}{'Debit':>12}{'Credit':>12}{'Bal Dr':>12}{'Bal Cr':>12}")
    for code, name, d, c, bdr, bcr in rows:
        print(f"{name:<22}{d:>12,}{c:>12,}{bdr:>12,}{bcr:>12,}")

    totals = [sum(r[i] for r in rows) for i in (2, 3, 4, 5)]
    print(f"{'Totals':<22}" + "".join(f"{t:>12,}" for t in totals))
    ok = totals[0] == totals[1] and totals[2] == totals[3]
    print("Check:", "OK" if ok else "ERROR")


def check_date(text):
    try:
        d = datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        raise SystemExit(f"Bad date '{text}'. Use YYYY-MM-DD, for example 2027-01-02")
    print(f"(date read as {d:%d-%B-%Y})")
    return d.isoformat()


if __name__ == "__main__":
    args = sys.argv[1:]
    today = date.today().isoformat()
    report = args[0] if args else "tb"
    if report == "tb":
        print_trial_balance(check_date(args[1]) if len(args) > 1 else today)
    else:
        print("Use: tb [date]")
