#!/usr/bin/env python3

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from backend.database import DatabaseManager

# Run enhanced analysis on all circulars
print("Starting enhanced analysis of all circulars...")
print("This will improve risk assessment, relevance scoring, and keyword matching.")
print("Please wait...")

db_manager = DatabaseManager()

try:
    result = db_manager.enhance_circular_analysis()
    if result:
        print("\n✅ Enhanced analysis completed successfully!")
        print("All circulars have been re-analyzed with:")
        print("- Better risk assessment")
        print("- Improved relevance scoring")
        print("- Enhanced keyword matching")
        print("- More accurate severity classification")
        print("\nYou can now refresh the dashboard to see the improved results.")
    else:
        print("\n❌ Enhanced analysis failed. Please check the logs for details.")
        
except Exception as e:
    print(f"\n❌ Error during enhanced analysis: {e}")
    import traceback
    traceback.print_exc()
