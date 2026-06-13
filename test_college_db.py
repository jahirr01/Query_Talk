import sqlite3

# Test with college.db which has actual student data
print('Testing college.db database functionality...')

conn = sqlite3.connect('college.db')
cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
print(f'Available tables: {[t[0] for t in tables]}')

if tables:
    table_name = tables[0][0]
    print(f'Using table: {table_name}')

    cursor.execute(f'PRAGMA table_info({table_name})')
    schema = cursor.fetchall()
    print(f'Table schema: {[(col[1], col[2]) for col in schema]}')

    cursor.execute(f'SELECT COUNT(*) FROM {table_name}')
    count = cursor.fetchone()[0]
    print(f'Total records: {count}')

    cursor.execute(f'SELECT * FROM {table_name} LIMIT 2')
    rows = cursor.fetchall()
    print(f'Sample data: {rows}')

conn.close()
print('College.db test completed successfully.')
