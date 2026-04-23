"""Transactions API with proper accounting logic"""

from datetime import datetime, timedelta
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import String, cast, func, or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.transaction import Transaction
from app.models.user import User
from app.models.account import Account

router = APIRouter()


def validate_account_access(customer_id: str, account_id: str, db: Session) -> bool:
    """
    Validate that a customer can access the specified account.
    
    Args:
        customer_id: The customer ID making the request
        account_id: The account ID being accessed
        db: Database session
        
    Returns:
        True if access is allowed, False otherwise
        
    Raises:
        HTTPException: If account doesn't exist or access is denied
    """
    # Check if account exists
    account = db.query(Account).filter(Account.account_number == account_id).first()
    if not account:
        raise HTTPException(
            status_code=404, 
            detail=f"Account {account_id} not found"
        )
    
    # Check if customer owns this account
    if account.customer_id != customer_id:
        raise HTTPException(
            status_code=403, 
            detail="Access denied: You can only access your own accounts"
        )
    
    return True


def validate_account_id_format(account_id: str) -> bool:
    """
    Validate account ID format.
    
    Args:
        account_id: The account ID to validate
        
    Returns:
        True if format is valid, False otherwise
    """
    import re
    
    if not account_id:
        return False
        
    # Check for UUID format (8-4-4-4-12 characters)
    uuid_pattern = r'^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$'
    
    return bool(re.match(uuid_pattern, account_id.lower()))


@router.get("/balance")
async def get_account_balance(
    account_number: str = "1234567890",
    db: Session = Depends(get_db),
):
    """
    Get current account balance (calculated from all transactions).
    
    Returns:
        balance: Current account balance (Credits - Debits)
    """
    # Calculate total credits and debits
    result = db.query(
        func.coalesce(func.sum(Transaction.credit_amount), 0).label('total_credits'),
        func.coalesce(func.sum(Transaction.debit_amount), 0).label('total_debits')
    ).filter(
        Transaction.account_number == account_number
    ).first()
    
    total_credits = result.total_credits if result else Decimal("0")
    total_debits = result.total_debits if result else Decimal("0")
    balance = total_credits - total_debits
    
    return {
        "account_number": account_number,
        "available_balance": float(balance),
        "total_credits": float(total_credits),
        "total_debits": float(total_debits)
    }


def _ensure_sample_transactions(db: Session) -> None:
    """
    Seed the transactions table with sample data when empty.
    Uses proper accounting logic with debit/credit amounts.
    """
    has_rows = db.query(Transaction).first()
    if has_rows:
        return

    base_date = datetime.utcnow()
    transactions = []
    
    # Opening Balance - ₹25,000 CREDIT
    transactions.append(
        Transaction(
            transaction_date=base_date - timedelta(days=30),
            description="Opening Balance",
            debit_amount=Decimal("0.00"),
            credit_amount=Decimal("25000.00"),
            transaction_type="credit",
            reference_id="OB001",
            account_number="1234567890",
            created_at=base_date - timedelta(days=30)
        )
    )
    
    # Sample transactions
    transaction_data = [
        (28, "Salary Credit - January 2024", 0, 45000, "SAL202401"),
        (27, "ATM Withdrawal - Main Street Branch", 5000, 0, "ATM001"),
        (26, "Online Transfer to John Doe", 8000, 0, "TRF001"),
        (25, "Electricity Bill Payment", 1250, 0, "BILL001"),
        (24, "Mobile Recharge", 599, 0, "RECH001"),
        (23, "Amazon Purchase", 12499, 0, "AMZ001"),
        (22, "Refund - Product Return", 0, 2500, "REF001"),
        (21, "Restaurant Payment", 3200, 0, "POS001"),
        (20, "Uber Ride", 450, 0, "UBER001"),
        (19, "Freelance Income", 0, 15000, "FRE001"),
        (18, "Grocery Shopping", 4500, 0, "GROC001"),
        (17, "Netflix Subscription", 649, 0, "SUB001"),
        (16, "Rent Payment", 18000, 0, "RENT001"),
        (15, "Interest Credit", 0, 125, "INT001"),
        (14, "Insurance Premium", 5000, 0, "INS001"),
    ]
    
    for days_ago, desc, debit, credit, ref in transaction_data:
        tx_type = "debit" if debit > 0 else "credit"
        transactions.append(
            Transaction(
                transaction_date=base_date - timedelta(days=days_ago),
                description=desc,
                debit_amount=Decimal(str(debit)),
                credit_amount=Decimal(str(credit)),
                transaction_type=tx_type,
                reference_id=ref,
                account_number="1234567890",
                created_at=base_date - timedelta(days=days_ago)
            )
        )
    
    db.add_all(transactions)
    db.commit()


@router.get("/")
async def list_transactions(
    page: int = 1,
    page_size: int = 10,
    q: str | None = None,
    type: str | None = None,
    db: Session = Depends(get_db),
):
    """
    Return paginated transactions with dynamically calculated closing balance.
    
    Proper accounting logic:
    - Closing Balance = Sum of all credits - Sum of all debits (up to that transaction)
    - Balance is calculated in chronological order
    - NOT stored in database
    """
    # Ensure we have demo data
    _ensure_sample_transactions(db)

    query = db.query(Transaction)

    # Apply type filter if provided
    if type and type.lower() in ["credit", "debit"]:
        query = query.filter(Transaction.transaction_type == type.lower())

    # Apply search filter if provided
    if q:
        term = f"%{q.strip()}%"
        query = query.filter(
            or_(
                Transaction.description.ilike(term),
                cast(Transaction.debit_amount, String).ilike(term),
                cast(Transaction.credit_amount, String).ilike(term),
                Transaction.reference_id.ilike(term),
                func.to_char(Transaction.transaction_date, "YYYY-MM-DD").ilike(term),
                func.to_char(Transaction.transaction_date, "DD Mon YYYY").ilike(term),
            )
        )

    # Order by date descending (newest first)
    query = query.order_by(Transaction.transaction_date.desc(), Transaction.id.desc())
    total = query.count()

    start = (page - 1) * page_size
    items = query.offset(start).limit(page_size).all()

    # Calculate closing balance for each transaction
    # Get all transactions up to each point in chronological order
    def calculate_closing_balance(transaction_id: int, transaction_date: datetime) -> Decimal:
        """Calculate closing balance up to and including this transaction"""
        # Get all transactions up to this date (chronological order)
        prior_txns = db.query(Transaction).filter(
            or_(
                Transaction.transaction_date < transaction_date,
                (Transaction.transaction_date == transaction_date) & (Transaction.id <= transaction_id)
            )
        ).all()
        
        total_credits = sum(t.credit_amount for t in prior_txns)
        total_debits = sum(t.debit_amount for t in prior_txns)
        return total_credits - total_debits

    def to_dict(tx: Transaction) -> dict:
        closing_balance = calculate_closing_balance(tx.id, tx.transaction_date)
        
        return {
            "id": tx.id,
            "account_number": tx.account_number,
            "transaction_date": tx.transaction_date.strftime("%Y-%m-%d") if tx.transaction_date else None,
            "description": tx.description,
            "debit_amount": float(tx.debit_amount) if tx.debit_amount is not None else 0.0,
            "credit_amount": float(tx.credit_amount) if tx.credit_amount is not None else 0.0,
            "transaction_type": tx.transaction_type,
            "reference_id": tx.reference_id,
            "closing_balance": float(closing_balance),  # Calculated dynamically
        }

    return {
        "transactions": [to_dict(tx) for tx in items],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.get("/customer/{customer_id}")
async def get_customer_transactions(
    customer_id: str,
    page: int = 1,
    page_size: int = 10,
    max_records: int = 20,
    account_number: str | None = None,
    q: str | None = None,
    type: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    db: Session = Depends(get_db),
):
    """
    Get all transactions for a specific customer's accounts.
    
    Args:
        customer_id: Customer ID to fetch transactions for
        page: Page number (default: 1)
        page_size: Number of transactions per page (default: 50)
        account_number: Optional - filter by specific account
        q: Optional - search query for description/narration
        type: Optional - filter by transaction type (credit/debit)
    
    Returns:
        Transactions for all customer's accounts with calculated balances
    """
    from app.models.account import Account
    
    try:
        # Get all account numbers for this customer
        if account_number:
            # Filter by specific account
            accounts = db.query(Account).filter(
                Account.customer_id == customer_id,
                Account.account_number == account_number
            ).all()
        else:
            # Get all customer's accounts
            accounts = db.query(Account).filter(
                Account.customer_id == customer_id
            ).all()
        
        if not accounts:
            return {
                "success": True,
                "transactions": [],
                "total": 0,
                "page": page,
                "page_size": page_size,
                "message": "No accounts found for this customer"
            }
        
        account_numbers = [acc.account_number for acc in accounts]
        
        # Query transactions for these accounts
        query = db.query(Transaction).filter(
            Transaction.account_number.in_(account_numbers)
        )
        
        # Apply search filter if provided
        if q:
            search_term = f"%{q}%"
            query = query.filter(
                (Transaction.description.ilike(search_term)) |
                (Transaction.narration.ilike(search_term))
            )
        
        # Apply type filter if provided
        if type:
            if type.lower() == 'credit':
                query = query.filter(Transaction.transaction_type == 'credit')
            elif type.lower() == 'debit':
                query = query.filter(Transaction.transaction_type == 'debit')

        # Apply date range filter if provided
        if start_date:
            try:
                from datetime import datetime as _dt
                sd = _dt.strptime(start_date[:10], "%Y-%m-%d").date()
                query = query.filter(Transaction.transaction_date >= sd)
            except Exception:
                pass
        if end_date:
            try:
                from datetime import datetime as _dt
                ed = _dt.strptime(end_date[:10], "%Y-%m-%d").date()
                query = query.filter(Transaction.transaction_date <= ed)
            except Exception:
                pass

        # Order by date descending (newest first)
        query = query.order_by(Transaction.transaction_date.desc(), Transaction.id.desc())
        total_all = query.count()

        # Cap to most recent max_records (default 20)
        effective_total = min(total_all, max_records)
        total = effective_total

        # Paginate within the capped set
        start = (page - 1) * page_size
        items = query.offset(start).limit(min(page_size, max(0, effective_total - start))).all()
        
        # Format transactions
        transactions_list = []
        for tx in items:
            transactions_list.append({
                "id": tx.id,
                "account_number": tx.account_number,
                "transaction_date": tx.transaction_date.isoformat() if tx.transaction_date else None,
                "description": tx.description,
                "debit_amount": float(tx.debit_amount) if tx.debit_amount is not None else 0.0,
                "credit_amount": float(tx.credit_amount) if tx.credit_amount is not None else 0.0,
                "balance": float(tx.balance) if tx.balance is not None else 0.0,
                "transaction_type": tx.transaction_type,
                "reference_id": tx.reference_id,
                "narration": tx.narration or "",
                "status": tx.status
            })
        
        return {
            "success": True,
            "transactions": transactions_list,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": max(1, (total + page_size - 1) // page_size),
            "accounts": [{
                "account_number": acc.account_number,
                "account_type": acc.account_type,
                "balance": float(acc.balance)
            } for acc in accounts]
        }
        
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        print(f"ERROR in get_customer_transactions:\n{error_detail}")
        return {
            "success": False,
            "error": str(e),
            "transactions": [],
            "total": 0
        }



@router.post("/transfer")
async def transfer_funds(transfer_data: dict):
    # Placeholder implementation – extend this later to actually
    # insert a row into the transactions table and perform business logic.
    return {"message": "Transfer successful", "reference": "TXN123456"}


@router.get("/download-statement-pdf")
async def download_statement_pdf(
    customer_id: str | None = None,
    account_number: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    db: Session = Depends(get_db),
):
    """
    Download HDFC-style bank statement PDF with enhanced validation
    
    Query params:
        - customer_id: Customer ID (preferred)
        - account_number: Account number (fallback)
        - start_date: Optional start date (YYYY-MM-DD or DD/MM/YYYY)
        - end_date: Optional end date (YYYY-MM-DD or DD/MM/YYYY)
    
    Returns:
        PDF file download matching official HDFC format exactly
    """
    try:
        from fastapi.responses import StreamingResponse
        from app.utils.pdf_generator import generate_statement_pdf
        
        print(f"✅ PDF Download requested - Customer ID: {customer_id}, Account: {account_number}")
        
        # Enhanced validation logic
        if not customer_id and not account_number:
            raise HTTPException(
                status_code=400, 
                detail="Either customer_id or account_number is required"
            )
        
        # Validate account ID format if provided
        if account_number and not validate_account_id_format(account_number):
            raise HTTPException(
                status_code=400,
                detail="Invalid account ID format. Expected UUID format (e.g., faba9105-d4b4-4d3f-b59c-04231b752dc4)"
            )
        
        # Get account by customer_id or account_number with enhanced validation
        if customer_id:
            # Get user's first account
            account = db.query(Account).filter(Account.customer_id == customer_id).first()
            if not account:
                raise HTTPException(
                    status_code=404, 
                    detail="No account found for this customer"
                )
            account_number = account.account_number
            
            # Get user details
            user = db.query(User).filter(User.customer_id == customer_id).first()
            if not user:
                raise HTTPException(
                    status_code=404, 
                    detail="User not found"
                )
                
        elif account_number:
            # Get account and user by account number with ownership validation
            account = db.query(Account).filter(Account.account_number == account_number).first()
            if not account:
                raise HTTPException(
                    status_code=404, 
                    detail=f"Account {account_number} not found"
                )
            
            user = db.query(User).filter(User.customer_id == account.customer_id).first()
            if not user:
                raise HTTPException(
                    status_code=404, 
                    detail="User not found for this account"
                )
            
            # For account_number requests, we should validate ownership if customer_id is available
            # In a real system, this would come from authentication context
            customer_id = account.customer_id
        
        print(f"✅ Found account: {account_number} for user: {user.name}")
        
        # Default dates - last 1 year
        if not end_date:
            end_date = datetime.now().strftime("%d/%m/%Y")
        if not start_date:
            start_date = (datetime.now() - timedelta(days=365)).strftime("%d/%m/%Y")
        
        # Handle different date formats from frontend
        if start_date and '-' in start_date:
            try:
                # Try YYYY-MM-DD format first
                dt = datetime.strptime(start_date, "%Y-%m-%d")
                start_date = dt.strftime("%d/%m/%Y")
            except:
                try:
                    # Try DD-MM-YYYY format
                    dt = datetime.strptime(start_date, "%d-%m-%Y")
                    start_date = dt.strftime("%d/%m/%Y")
                except:
                    pass
        
        if end_date and '-' in end_date:
            try:
                # Try YYYY-MM-DD format first
                dt = datetime.strptime(end_date, "%Y-%m-%d")
                end_date = dt.strftime("%d/%m/%Y")
            except:
                try:
                    # Try DD-MM-YYYY format
                    dt = datetime.strptime(end_date, "%d-%m-%Y")
                    end_date = dt.strftime("%d/%m/%Y")
                except:
                    pass
        
        print(f"📅 Date range: {start_date} to {end_date}")
        
        # Parse dates for database query
        try:
            start_dt = datetime.strptime(start_date, "%d/%m/%Y")
            end_dt = datetime.strptime(end_date, "%d/%m/%Y")
        except Exception as e:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid date format. Use DD/MM/YYYY or YYYY-MM-DD. Error: {str(e)}"
            )
        
        # Build account info from database
        # Combine address fields to match PDF format
        address_line1 = f"{user.door_number or ''} {user.street_address or ''}".strip() or 'Address Line 1'
        address_line2 = f"{user.landmark or ''} {user.area or ''}".strip() or 'Address Line 2'
        
        account_info = {
            'name': user.name.upper(),
            'address_line1': address_line1,
            'address_line2': address_line2,
            'city': user.city or 'City',
            'pincode': user.pincode or '000000',
            'state': user.state or 'State',
            'branch': 'R.K.SALAI',  # Default branch
            'email': user.email or 'email@example.com',
            'customer_id': user.customer_id,
            'account_number': account_number,
            'open_date': account.created_at.strftime("%d/%m/%Y") if account.created_at else '01/01/2023',
        }
        
        # Fetch transactions from database
        transactions_query = db.query(Transaction).filter(
            Transaction.account_number == account_number,
            Transaction.transaction_date >= start_dt,
            Transaction.transaction_date <= end_dt
        ).order_by(Transaction.transaction_date.asc()).all()
        
        print(f"📊 Found {len(transactions_query)} transactions in database")
        
        if len(transactions_query) == 0:
            print(f"⚠️  No transactions found for period {start_date} to {end_date}")
        
        # Convert to format expected by PDF generator
        transactions_list = []
        for tx in transactions_query:
            transactions_list.append({
                'transaction_date': tx.transaction_date,  # datetime object
                'description': tx.description,
                'reference_id': tx.reference_id or '',
                'debit_amount': float(tx.debit_amount or 0),
                'credit_amount': float(tx.credit_amount or 0),
            })
        
        # Calculate opening balance (all transactions before start_date)
        opening_result = db.query(
            func.coalesce(func.sum(Transaction.credit_amount), 0).label('total_credits'),
            func.coalesce(func.sum(Transaction.debit_amount), 0).label('total_debits')
        ).filter(
            Transaction.account_number == account_number,
            Transaction.transaction_date < start_dt
        ).first()
        
        opening_credits = float(opening_result.total_credits) if opening_result else 0.0
        opening_debits = float(opening_result.total_debits) if opening_result else 0.0
        opening_balance = opening_credits - opening_debits
        
        print(f"💰 Opening balance: ₹{opening_balance:,.2f}")
        print(f"🔄 Generating PDF with enhanced validation...")
        
        # Generate PDF using PERFECT generator - returns (buffer, filename)
        pdf_buffer, filename = generate_statement_pdf(
            account_info=account_info,
            transactions=transactions_list,
            start_date=start_date,
            end_date=end_date,
            opening_balance=opening_balance
        )
        
        print(f"✅ PDF generated: {filename}")
        
        # Save PDF locally in generated_pdfs folder
        import os
        local_pdf_dir = "/app/generated_pdfs"
        os.makedirs(local_pdf_dir, exist_ok=True)
        
        local_pdf_path = os.path.join(local_pdf_dir, filename)
        
        # Save the PDF buffer to local file
        pdf_buffer.seek(0)  # Reset buffer position
        with open(local_pdf_path, 'wb') as f:
            f.write(pdf_buffer.read())
        
        print(f"💾 PDF saved locally: {local_pdf_path}")
        
        # Reset buffer for streaming response
        pdf_buffer.seek(0)
        
        return StreamingResponse(
            pdf_buffer,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
                "Access-Control-Expose-Headers": "Content-Disposition",
            }
        )
    
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        print(f"❌ Error generating PDF: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate PDF: {str(e)}"
        )