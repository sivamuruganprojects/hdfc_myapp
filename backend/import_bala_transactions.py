"""Import Bala's transactions from Excel to database"""
import os
import sys
import logging
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
import glob

try:
    import openpyxl
except ImportError:
    sys.exit("Missing dependency: pip install openpyxl")

try:
    from sqlalchemy import create_engine, text
    from sqlalchemy.orm import sessionmaker
except ImportError:
    sys.exit("Missing dependency: pip install sqlalchemy psycopg2-binary")

from app.database import SessionLocal
from app.models.user import User
from app.models.account import Account

# ── Config ─────────────────────────────────────────────────────────────────────
# Find Bala's Excel file
excel_files = glob.glob("HDFC_Transactions_Bala_*.xlsx")
if not excel_files:
    sys.exit("❌ Bala's Excel file not found!")

EXCEL_FILE = Path(excel_files[0])
SHEET_NAME = "Transactions"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger(__name__)

# Get Bala's account
db = SessionLocal()
bala = db.query(User).filter(User.name == "Bala").first()
if not bala:
    sys.exit("❌ Bala user not found!")

account = db.query(Account).filter(Account.customer_id == bala.customer_id).first()
if not account:
    sys.exit("❌ Bala account not found!")

ACCOUNT_NUMBER = account.account_number
log.info(f"Importing for Bala - Account: {ACCOUNT_NUMBER}")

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

    # 2. Import
    log.info("Importing %d records for account %s...", len(records), ACCOUNT_NUMBER)
    try:
        inserted, skipped = import_records(db, records, ACCOUNT_NUMBER)
        db.commit()
    except Exception as exc:
        db.rollback()
        log.error("Import failed: %s", exc)
        raise

    # 3. Update account balance
    if records:
        final_balance = records[-1]['balance']
        db.execute(
            text("UPDATE accounts SET balance = :bal WHERE account_number = :acct"),
            {"bal": float(final_balance), "acct": ACCOUNT_NUMBER}
        )
        db.commit()
        log.info("Updated account balance to ₹%s", final_balance)

    # 4. Summary
    log.info("─" * 50)
    log.info("Import complete!")
    log.info("  Inserted : %d", inserted)
    log.info("  Skipped  : %d (duplicate reference_id)", skipped)
    log.info("  Total    : %d", len(records))
    log.info("─" * 50)

    db.close()


if __name__ == "__main__":
    main()
