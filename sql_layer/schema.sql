PRAGMA foreign_keys = ON;

CREATE TABLE
    IF NOT EXISTS accounts (
        code INTEGER PRIMARY KEY,
        name TEXT NOT NULL UNIQUE,
        type TEXT NOT NULL CHECK (
            type IN (
                'Assets',
                'Liability',
                'Equity',
                'Revenue',
                'Expense'
            )
        ),
        statement TEXT NOT NULL CHECK (statement IN ('BS', 'IS')),
        normal_side TEXT NOT NULL CHECK (normal_side IN ('Dr', 'Cr'))
    );

CREATE TABLE
    IF NOT EXISTS journal (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT NOT NULL,
        doc_no INTEGER,
        doc_type TEXT,
        description TEXT,
        debit_account INTEGER NOT NULL REFERENCES accounts (code),
        credit_account INTEGER NOT NULL REFERENCES accounts (code),
        amount INTEGER NOT NULL CHECK (amount > 0)
    )