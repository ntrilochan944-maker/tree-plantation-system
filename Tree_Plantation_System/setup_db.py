"""
Database Initialization & Verification Script
Tree Plantation and Monitoring System
Run this script to initialize the MySQL database and populate it with initial tables and sample data.
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from backend.database import check_connection, execute_script_file, DB_HOST, DB_PORT, DB_USER, DB_NAME


def run_setup():
    print("=" * 60)
    print("🌲 Tree Plantation & Monitoring System - Database Setup")
    print("=" * 60)
    print(f"Target Host: {DB_HOST}:{DB_PORT}")
    print(f"User:        {DB_USER}")
    print(f"Database:    {DB_NAME}")
    print("-" * 60)

    # 1. Test Server Connectivity
    print("[1/2] Testing MySQL connection...")
    ok, msg = check_connection()
    if not ok:
        print(f"❌ Connection failed: {msg}")
        print("\nPlease check that:")
        print("  1. MySQL or MariaDB service is running (e.g. XAMPP, WampServer, or MySQL Windows Service).")
        print("  2. Your credentials in .env match your local MySQL configuration.")
        return False
    print(f"✅ {msg}")

    # 2. Execute SQL Schema and Data
    sql_path = Path(__file__).resolve().parent / "database" / "tree_plantation.sql"
    print(f"\n[2/2] Executing schema script from: {sql_path.name}...")
    try:
        success, exec_msg = execute_script_file(str(sql_path))
        print(f"✅ {exec_msg}")
        print("\n🎉 Database setup completed successfully!")
        print("Default Admin Credentials:")
        print("  Username: admin")
        print("  Password: admin123")
        print("=" * 60)
        return True
    except Exception as e:
        print(f"❌ Error executing schema: {e}")
        return False


if __name__ == '__main__':
    success = run_setup()
    sys.exit(0 if success else 1)
