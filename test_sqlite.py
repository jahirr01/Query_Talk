import sqlite3
import pandas as pd

# Test SQLite database functionality
print('Testing SQLite database functionality...')

# Connect to student.db
conn = sqlite3.connect('student.db')
cursor = conn.cursor()

# Get table info
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
print(f'Available tables: {[t[0] for t in tables]}')

if tables:
    table_name = tables[0][0]
    print(f'Using table: {table_name}')

    # Get schema
    cursor.execute(f'PRAGMA table_info({table_name})')
    schema = cursor.fetchall()
    print(f'Table schema: {[(col[1], col[2]) for col in schema]}')

    # Get sample data
    cursor.execute(f'SELECT * FROM {table_name} LIMIT 3')
    rows = cursor.fetchall()
    print(f'Sample data (first 3 rows): {rows}')

    # Test count query
    cursor.execute(f'SELECT COUNT(*) FROM {table_name}')
    count = cursor.fetchone()[0]
    print(f'Total records: {count}')

conn.close()
print('SQLite test completed successfully.')
