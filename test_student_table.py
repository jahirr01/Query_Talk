import sqlite3

# Test STUDENT table specifically
print('Testing STUDENT table in college.db...')

conn = sqlite3.connect('college.db')
cursor = conn.cursor()

# Get STUDENT table schema
cursor.execute('PRAGMA table_info(STUDENT)')
schema = cursor.fetchall()
print(f'STUDENT table schema: {[(col[1], col[2]) for col in schema]}')

# Get sample data
cursor.execute('SELECT * FROM STUDENT LIMIT 3')
rows = cursor.fetchall()
print(f'Sample STUDENT data: {rows}')

# Test count
cursor.execute('SELECT COUNT(*) FROM STUDENT')
count = cursor.fetchone()[0]
print(f'Total STUDENT records: {count}')

conn.close()
print('STUDENT table test completed successfully.')
