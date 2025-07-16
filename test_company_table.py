#!/usr/bin/env python3

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from backend.database import DatabaseManager

# Test the new Company table functionality
db_manager = DatabaseManager()

# Test data
test_company_data = {
    'company_name': 'Navi Technologies',
    'company_type': 'NBFC',
    'licenses': ['RBI NBFC License', 'Digital Lending License'],
    'business_lines': ['Personal Loans', 'Home Loans', 'Digital Payments'],
    'products': ['Personal Loan App', 'Home Loan Portal', 'Payment Gateway'],
    'laws': ['RBI Act', 'NBFC Regulations', 'Digital Lending Guidelines'],
    'keywords': ['KYC', 'AML', 'Credit Risk', 'Digital Lending', 'NBFC'],
    'teams': ['Compliance Team', 'Risk Team', 'Legal Team'],
    'risk_thresholds': {
        'monetary': {
            'high': 1000000,
            'medium': 100000,
            'low': 10000
        },
        'time_urgency': {
            'high': 7,
            'medium': 30,
            'low': 90
        }
    }
}

print("Testing new Company table functionality...")
print(f"Test data: {test_company_data}")

try:
    # Test saving company data
    result = db_manager.save_company(test_company_data)
    print(f"Save result: {result}")
    
    # Test retrieving company data
    retrieved_data = db_manager.get_company()
    print(f"Retrieved data: {retrieved_data}")
    
    # Check if data was saved correctly
    import sqlite3
    conn = sqlite3.connect('database/regulatory_monitor.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM company')
    rows = cursor.fetchall()
    conn.close()
    
    print(f"Rows in company table: {len(rows)}")
    for row in rows:
        print(f"  {row}")
        
    # Test filtered circulars
    print("\nTesting filtered circulars...")
    filtered_result = db_manager.get_circulars_filtered_by_company(page=1, per_page=5)
    print(f"Filtered circulars count: {filtered_result['total_count']}")
    print(f"Sample circulars: {len(filtered_result['circulars'])}")
        
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
