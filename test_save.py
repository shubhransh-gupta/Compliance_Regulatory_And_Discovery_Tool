#!/usr/bin/env python3

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from backend.database import DatabaseManager

# Test the save functionality
db_manager = DatabaseManager()

# Test data
test_config = {
    'company_name': 'Test Company',
    'company_type': 'Bank',
    'licenses': ['RBI Banking License'],
    'business_lines': ['Retail Banking'],
    'products': ['Personal Loans'],
    'laws': ['RBI Act'],
    'keywords': ['KYC', 'AML'],
    'teams': ['Compliance Team']
}

print("Testing save_company_config...")
print(f"Test data: {test_config}")

try:
    result = db_manager.save_company_config(test_config)
    print(f"Save result: {result}")
    
    # Check if data was saved
    import sqlite3
    conn = sqlite3.connect('database/regulatory_monitor.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM company_config')
    rows = cursor.fetchall()
    conn.close()
    
    print(f"Rows in company_config table: {len(rows)}")
    for row in rows:
        print(f"  {row}")
        
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
