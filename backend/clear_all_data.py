"""Clear all data from all tables"""
from sqlalchemy import text
from app.database import SessionLocal

def clear_all_data():
    """Delete all records from all tables"""
    db = SessionLocal()
    
    try:
        print("⚠️  WARNING: This will delete ALL data from ALL tables!")
        print("="*80)
        
        # Get counts before deletion
        print("\nCurrent record counts:")
        print("-"*80)
        
        tables = ['transactions', 'beneficiaries', 'accounts', 'users']
        counts_before = {}
        
        for table in tables:
            result = db.execute(text(f"SELECT COUNT(*) FROM {table}"))
            count = result.fetchone()[0]
            counts_before[table] = count
            print(f"  {table:20} : {count:6} records")
        
        total_before = sum(counts_before.values())
        print("-"*80)
        print(f"  {'TOTAL':20} : {total_before:6} records")
        
        if total_before == 0:
            print("\n✅ Database is already empty!")
            return
        
        print("\n" + "="*80)
        print("🗑️  Deleting all records...")
        print("="*80)
        
        # Delete in correct order (respecting foreign keys)
        # 1. Delete transactions first (no foreign key dependencies)
        result = db.execute(text("DELETE FROM transactions"))
        print(f"  ✅ Deleted {counts_before['transactions']} transaction(s)")
        
        # 2. Delete beneficiaries (references accounts)
        result = db.execute(text("DELETE FROM beneficiaries"))
        print(f"  ✅ Deleted {counts_before['beneficiaries']} beneficiary/beneficiaries")
        
        # 3. Delete accounts (references users)
        result = db.execute(text("DELETE FROM accounts"))
        print(f"  ✅ Deleted {counts_before['accounts']} account(s)")
        
        # 4. Delete users (no dependencies)
        result = db.execute(text("DELETE FROM users"))
        print(f"  ✅ Deleted {counts_before['users']} user(s)")
        
        db.commit()
        
        print("\n" + "="*80)
        print("✅ All data deleted successfully!")
        print("="*80)
        
        # Verify deletion
        print("\nVerifying deletion:")
        print("-"*80)
        
        for table in tables:
            result = db.execute(text(f"SELECT COUNT(*) FROM {table}"))
            count = result.fetchone()[0]
            print(f"  {table:20} : {count:6} records")
        
        print("-"*80)
        print(f"  {'TOTAL':20} : {0:6} records")
        
        print("\n" + "="*80)
        print("📝 Summary:")
        print("="*80)
        print(f"  Total records deleted: {total_before}")
        print(f"  Database is now empty")
        print("\n  To add new data:")
        print("    1. Create users via admin panel: http://127.0.0.1:8000/admin-users")
        print("    2. Create accounts for users")
        print("    3. Make transfers between accounts")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    print("\n" + "="*80)
    print("⚠️  CLEAR ALL DATABASE DATA")
    print("="*80)
    print("\nThis script will DELETE ALL records from:")
    print("  - transactions")
    print("  - beneficiaries")
    print("  - accounts")
    print("  - users")
    print("\n⚠️  This action CANNOT be undone!")
    print("="*80)
    
    response = input("\nType 'DELETE ALL' to confirm: ")
    
    if response == "DELETE ALL":
        print("\n✅ Confirmed. Proceeding with deletion...\n")
        clear_all_data()
    else:
        print("\n❌ Deletion cancelled. No data was deleted.")
