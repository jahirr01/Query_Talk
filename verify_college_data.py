import sqlite3

conn = sqlite3.connect('college.db')
cursor = conn.cursor()

# Get all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
print("Tables:", tables)

# Get STUDENT schema and sample data
print("\n=== STUDENT table ===")
cursor.execute('PRAGMA table_info(STUDENT)')
print("Columns:", cursor.fetchall())
cursor.execute('SELECT * FROM STUDENT LIMIT 5')
print("Sample data:", cursor.fetchall())

# Get DEPARTMENT schema and sample data
print("\n=== DEPARTMENT table ===")
cursor.execute('PRAGMA table_info(DEPARTMENT)')
print("Columns:", cursor.fetchall())
cursor.execute('SELECT * FROM DEPARTMENT')
print("All data:", cursor.fetchall())

# Get FACULTY schema and sample data
print("\n=== FACULTY table ===")
cursor.execute('PRAGMA table_info(FACULTY)')
print("Columns:", cursor.fetchall())
cursor.execute('SELECT * FROM FACULTY')
print("All data:", cursor.fetchall())

# Get COURSE schema and sample data
print("\n=== COURSE table ===")
cursor.execute('PRAGMA table_info(COURSE)')
print("Columns:", cursor.fetchall())
cursor.execute('SELECT * FROM COURSE')
print("All data:", cursor.fetchall())

conn.close()

