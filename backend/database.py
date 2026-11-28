"""
Database Connection and Query Helpers
Tree Plantation and Monitoring System
Supports both mysql-connector-python and PyMySQL seamlessly with configurable credentials.
"""

import os
import re
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables if .env exists
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')

DB_HOST = os.getenv('DB_HOST', '127.0.0.1')
DB_PORT = int(os.getenv('DB_PORT', '3307'))
DB_USER = os.getenv('DB_USER', 'root')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'Tree@12345')
DB_NAME = os.getenv('DB_NAME', 'tree_plantation_db')

# Try importing mysql.connector, fallback to pymysql
DRIVER = None
try:
    import mysql.connector
    from mysql.connector import errorcode
    DRIVER = 'mysql.connector'
except ImportError:
    try:
        import pymysql
        import pymysql.cursors
        DRIVER = 'pymysql'
    except ImportError:
        DRIVER = None


def get_db_connection(use_database=True):
    """
    Establish and return a MySQL connection using available driver.
    """
    if DRIVER is None:
        raise RuntimeError("No MySQL driver available. Please install 'mysql-connector-python' or 'PyMySQL'.")

    db_arg = DB_NAME if use_database else None

    if DRIVER == 'mysql.connector':
        kwargs = {
            'host': DB_HOST,
            'port': DB_PORT,
            'user': DB_USER,
            'password': DB_PASSWORD,
            'autocommit': True
        }
        if db_arg:
            kwargs['database'] = db_arg
        return mysql.connector.connect(**kwargs)

    elif DRIVER == 'pymysql':
        kwargs = {
            'host': DB_HOST,
            'port': DB_PORT,
            'user': DB_USER,
            'password': DB_PASSWORD,
            'autocommit': True,
            'cursorclass': pymysql.cursors.DictCursor
        }
        if db_arg:
            kwargs['database'] = db_arg
        return pymysql.connect(**kwargs)


def check_connection():
    """
    Test database connection and return (success: bool, message: str)
    """
    try:
        conn = get_db_connection(use_database=False)
        cursor = conn.cursor()
        cursor.execute("SELECT VERSION()")
        version = cursor.fetchone()
        cursor.close()
        conn.close()
        return True, f"Connected to MySQL server (Driver: {DRIVER}, Version: {version[0] if isinstance(version, tuple) else list(version.values())[0]})"
    except Exception as e:
        return False, str(e)


def query_db(query, args=(), one=False):
    """
    Execute a parameterized SELECT query and return results as list of dicts or single dict.
    """
    conn = get_db_connection()
    try:
        if DRIVER == 'mysql.connector':
            cursor = conn.cursor(dictionary=True)
        else:
            cursor = conn.cursor()

        cursor.execute(query, args)
        rows = cursor.fetchall()
        cursor.close()
        return (rows[0] if rows else None) if one else rows
    finally:
        conn.close()


def modify_db(query, args=()):
    """
    Execute an INSERT, UPDATE, or DELETE query and return the last inserted ID.
    """
    conn = get_db_connection()
    try:
        if DRIVER == 'mysql.connector':
            cursor = conn.cursor(dictionary=True)
        else:
            cursor = conn.cursor()

        cursor.execute(query, args)
        last_id = cursor.lastrowid
        cursor.close()
        return last_id
    finally:
        conn.close()


def execute_script_file(sql_file_path):
    """
    Execute raw multi-statement SQL script (e.g. tree_plantation.sql) to initialize database and tables.
    """
    if not os.path.isabs(sql_file_path):
        sql_file_path = os.path.join(BASE_DIR, sql_file_path)

    if not os.path.exists(sql_file_path):
        raise FileNotFoundError(f"SQL file not found at: {sql_file_path}")

    with open(sql_file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Split into discrete statements ignoring comment lines
    # Connect initially without specifying DB_NAME so CREATE DATABASE works
    conn = get_db_connection(use_database=False)
    try:
        cursor = conn.cursor()
        statements = []
        current = []
        for line in content.splitlines():
            stripped = line.strip()
            if stripped.startswith('--') or stripped.startswith('/*') or not stripped:
                continue
            current.append(line)
            if stripped.endswith(';'):
                statement = '\n'.join(current).strip()
                if statement:
                    statements.append(statement)
                current = []

        for stmt in statements:
            if stmt:
                cursor.execute(stmt)

        cursor.close()
        return True, f"Successfully executed {len(statements)} SQL statements from {Path(sql_file_path).name}"
    finally:
        conn.close()
