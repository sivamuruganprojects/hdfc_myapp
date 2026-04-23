"""
import_transactions.py
─────────────────────────────────────────────────────────────────
Reads HDFC_Transactions_Jothimalar_2022_2024.xlsx and imports
all rows into the `transactions` table of the HDFC Banking DB.

Usage:
    python import_transactions.py

Requirements:
    pip install openpyxl sqlalchemy psycopg2-binary

Environment variable (optional – defaults to docker-compose URL):
    DATABASE_URL=postgresql://postgres:postgres@localhost:5432/hdfc_banking
─────────────────────────────────────────────────────────────────
"""

import os
import sys
import logging
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

try:
    import openpyxl
except ImportError:
    sys.exit("Missing dependency: pip install openpyxl")

try:
    from sqlalchemy import create_engine, text
    from sqlalchemy.orm import sessionmaker
except ImportError:
    sys.exit("Missing dependency: pip install sqlalchemy psycopg2-binary")

# ── Config ─────────────────────────────────────────────────────────────────────
EXCEL_FILE = Path(__file__).parent / "HDFC_Transactions_Jothimalar_2022_2024.xlsx"
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@db:5432/hdfc_banking"
)
SHEET_NAME = "Transactions"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger(__name__)


# ── Helpers ────────────────────────────────────────────────────────────────────
def to_decimal(val, default=Decimal("0.00")) -> Decimal:
    if val is None or val == "":
        return default
    try:
        return Decimal(str(val)).quantize(Decimal("0.01"))
    except InvalidOperation:
        return default


def parse_date(val) -> datetime:
    if isinstance(val, datetime):
        return val
    if isinstance(val, str):
        for fmt in ("%d-%b-%Y", "%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
            try:
                return datetime.strptime(val.strip(), fmt)
            except ValueError:
                continue
    raise ValueError(f"Cannot parse date: {val!r}")


def read_excel(path: Path) -> list[dict]:
    log.info("Reading Excel: %s", path)
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb[SHEET_NAME]
    rows = list(ws.iter_rows(values_only=True))
    wb.close()

    if not rows:
        raise RuntimeError("Sheet is empty.")

    # Header row: #, Date, Description, Debit (₹), Credit (₹), Balance (₹),
    #              Type, Reference ID, Status, Narration
    headers = [str(h).strip() if h else "" for h in rows[0]]
    log.info("Headers detected: %s", headers)

    records = []
    for i, row in enumerate(rows[1:], start=2):
        data = dict(zip(headers, row))

        # Skip blank rows
        if not data.get("Description"):
            continue

        try:
            records.append({
                "transaction_date": parse_date(data.get("Date")),
                "description":      str(data.get("Description", "")).strip(),
                "debit_amount":     to_decimal(data.get("Debit (₹)")),
                "credit_amount":    to_decimal(data.get("Credit (₹)")),
                "balance":          to_decimal(data.get("Balance (₹)")),
                "transaction_type": str(data.get("Type", "")).strip().lower() or None,
                "reference_id":     str(data.get("Reference ID", "")).strip() or None,
                "status":           str(data.get("Status", "SUCCESS")).strip(),
                "narration":        str(data.get("Narration", "")).strip() or None,
            })
        except Exception as exc:
            log.warning("Row %d skipped — %s", i, exc)

    log.info("Parsed %d transaction rows from Excel.", len(records))
    return records


# ── Account validation ─────────────────────────────────────────────────────────
ACCOUNT_NUMBER = "50100186089670"  # Jothimalar's account

def validate_account(session) -> bool:
    result = session.execute(
        text("SELECT account_number FROM accounts WHERE account_number = :acct"),
        {"acct": ACCOUNT_NUMBER},
    ).fetchone()
    if result:
        log.info("Account verified: %s", ACCOUNT_NUMBER)
        return True
    log.warning(
        "Account %s not found in accounts table. "
        "Transactions will still be inserted but FK may fail — "
        "set account_number=NULL or create the account first.",
        ACCOUNT_NUMBER,
    )
    return False


# ── Import ──────────────────────────────────────────────────────────────────────
INSERT_SQL = text("""
    INSERT INTO transactions
        (transaction_date, description, debit_amount, credit_amount,
         balance, transaction_type, reference_id, account_number,
         status, narration, created_at)
    VALUES
        (:transaction_date, :description, :debit_amount, :credit_amount,
         :balance, :transaction_type, :reference_id, :account_number,
         :status, :narration, :created_at)
""")


def import_records(session, records: list[dict], account_number: str) -> tuple[int, int]:
    inserted = 0
    skipped = 0
    now = datetime.utcnow()

    for rec in records:
        rec["account_number"] = account_number
        rec["created_at"] = now
        
        # Check if reference_id already exists (if provided)
        if rec.get("reference_id"):
            exists = session.execute(
                text("SELECT 1 FROM transactions WHERE reference_id = :ref_id"),
                {"ref_id": rec["reference_id"]}
            ).fetchone()
            
            if exists:
                skipped += 1
                continue
        
        try:
            result = session.execute(INSERT_SQL, rec)
            if result.rowcount:
                inserted += 1
        except Exception as e:
            log.warning("Failed to insert transaction: %s - %s", rec.get("reference_id"), e)
            skipped += 1

    return inserted, skipped


# ── Main ────────────────────────────────────────────────────────────────────────
def main():
    if not EXCEL_FILE.exists():
        sys.exit(f"Excel file not found: {EXCEL_FILE}")

    # 1. Read Excel
    records = read_excel(EXCEL_FILE)
    if not records:
        sys.exit("No records to import.")

    # 2. Connect DB
    log.info("Connecting to database …")
    try:
        engine = create_engine(DATABASE_URL, echo=False)
        Session = sessionmaker(bind=engine)
    except Exception as exc:
        sys.exit(f"DB connection error: {exc}")

    with Session() as session:
        # 3. Validate account
        acct_exists = validate_account(session)
        acct_num = ACCOUNT_NUMBER if acct_exists else None

        # 4. Import
        log.info("Importing %d records …", len(records))
        try:
            inserted, skipped = import_records(session, records, acct_num)
            session.commit()
        except Exception as exc:
            session.rollback()
            log.error("Import failed: %s", exc)
            raise

    # 5. Summary
    log.info("─" * 50)
    log.info("Import complete!")
    log.info("  Inserted : %d", inserted)
    log.info("  Skipped  : %d (duplicate reference_id)", skipped)
    log.info("  Total    : %d", len(records))
    log.info("─" * 50)


if __name__ == "__main__":
    main()
