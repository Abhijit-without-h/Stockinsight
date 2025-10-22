#!/usr/bin/env python3
"""
Database setup script for StockInsight
Run this to create the PostgreSQL database and tables
"""

import sys
import os
from dotenv import load_dotenv
import psycopg2
from psycopg2 import sql
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

load_dotenv()

def setup_database():
    """Create database and tables if they don't exist."""
    
    db_host = os.getenv('DB_HOST', 'localhost')
    db_user = os.getenv('DB_USER', os.getenv('USER'))
    db_password = os.getenv('DB_PASSWORD', '')
    db_name = os.getenv('DB_NAME', 'stockinsight')
    
    print("=" * 60)
    print("StockInsight Database Setup")
    print("=" * 60)
    print(f"Host: {db_host}")
    print(f"User: {db_user}")
    print(f"Database: {db_name}")
    print()
    
    try:
        print("Connecting to PostgreSQL server...")
        connection = psycopg2.connect(
            host=db_host,
            user=db_user,
            password=db_password,
            database='postgres'
        )
        connection.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = connection.cursor()
        print("✓ Connected successfully")
        
        cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (db_name,))
        exists = cursor.fetchone()
        
        if not exists:
            print(f"\nCreating database '{db_name}'...")
            cursor.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(db_name)))
            print(f"✓ Database '{db_name}' created")
        else:
            print(f"✓ Database '{db_name}' already exists")
        
        cursor.close()
        connection.close()
        
        print("\nConnecting to database...")
        connection = psycopg2.connect(
            host=db_host,
            user=db_user,
            password=db_password,
            database=db_name
        )
        cursor = connection.cursor()
        
        print("\nCreating 'stocks' table if it doesn't exist...")
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS stocks (
            id SERIAL PRIMARY KEY,
            symbol VARCHAR(10) NOT NULL,
            date DATE NOT NULL,
            open DECIMAL(10,2),
            high DECIMAL(10,2),
            low DECIMAL(10,2),
            close DECIMAL(10,2),
            volume BIGINT,
            UNIQUE (symbol, date)
        )
        """
        cursor.execute(create_table_sql)
        connection.commit()
        print("✓ Table 'stocks' is ready")
        
        cursor.execute("SELECT tablename FROM pg_tables WHERE schemaname = 'public'")
        tables = cursor.fetchall()
        print(f"\nAvailable tables in '{db_name}':")
        for table in tables:
            print(f"  - {table[0]}")
        
        cursor.execute("SELECT COUNT(*) FROM stocks")
        count = cursor.fetchone()[0]
        print(f"\nCurrent records in 'stocks' table: {count}")
        
        cursor.close()
        connection.close()
        
        print("\n" + "=" * 60)
        print("✓ Database setup completed successfully!")
        print("=" * 60)
        print("\nNext steps:")
        print("1. Run: python fetcher.py (to fetch initial stock data)")
        print("2. Run: streamlit run streamlit_app.py (to start the app)")
        print()
        
        return True
        
    except psycopg2.OperationalError as e:
        print(f"\n✗ Error: Could not connect to PostgreSQL server")
        print(f"Details: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure PostgreSQL is installed and running:")
        print("   - macOS: brew services start postgresql")
        print("   - Linux: sudo systemctl start postgresql")
        print("2. Check your .env file credentials")
        print("3. Test connection: psql -U postgres")
        return False
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        return False

if __name__ == "__main__":
    if not os.path.exists('.env'):
        print("⚠ Warning: .env file not found!")
        print("Please create a .env file with the following content:")
        print()
        print("DB_HOST=localhost")
        print("DB_USER=postgres")
        print("DB_PASSWORD=your_password")
        print("DB_NAME=stockinsight")
        print("GEMINI_API_KEY=your_api_key")
        print()
        sys.exit(1)
    
    success = setup_database()
    sys.exit(0 if success else 1)
