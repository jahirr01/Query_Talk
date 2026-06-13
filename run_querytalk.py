# QueryTalk Quick Start Script
# Run this to start the application with the college database

import os
import sys

# Change to the QueryTalk directory
os.chdir(os.path.dirname(os.path.abspath(__file__)))

print("=" * 60)
print("🚀 QueryTalk - Natural Language to SQL Interface")
print("=" * 60)
print()
print("📋 PRE-DEFINED DEMO QUERIES (Tested & Working):")
print("-" * 60)
print("1. Show students with CGPI greater than 8")
print("2. List all departments")
print("3. Show faculty in Computer Engineering")
print("4. List courses in semester 5")
print("5. Show all students in final year")
print()
print("💡 TIPS FOR PRESENTATION:")
print("-" * 60)
print("• The system automatically uses the college.db database")
print("• Select 'STUDENT', 'DEPARTMENT', 'FACULTY', or 'COURSE' table")
print("• Visualizations are auto-generated for numeric data")
print("• Query history is saved automatically")
print()
print("🎯 To start the application, run:")
print("   streamlit run app.py")
print()
print("=" * 60)

# Import and check database
try:
    import sqlite3
    conn = sqlite3.connect('college.db')
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    print(f"✅ Database connected! Tables found: {[t[0] for t in tables]}")
    
    # Show row counts
    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
        count = cursor.fetchone()[0]
        print(f"   • {table[0]}: {count} rows")
    
    conn.close()
except Exception as e:
    print(f"❌ Database error: {e}")
    print("   Run: python populate_databases.py")

