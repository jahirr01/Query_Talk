import sqlite3

# Check student.db
print("=== student.db ===")
try:
    conn = sqlite3.connect('student.db')
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    print('Tables:', cursor.fetchall())
    conn.close()
except Exception as e:
    print(f"Error: {e}")

# Check agriculture.db
print("\n=== agriculture.db ===")
try:
    conn = sqlite3.connect('agriculture.db')
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    print('Tables:', cursor.fetchall())
    conn.close()
except Exception as e:
    print(f"Error: {e}")

# Check ecommerce.db
print("\n=== ecommerce.db ===")
try:
    conn = sqlite3.connect('ecommerce.db')
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    print('Tables:', cursor.fetchall())
    conn.close()
except Exception as e:
    print(f"Error: {e}")

# Check college.db
print("\n=== college.db ===")
try:
    conn = sqlite3.connect('college.db')
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    print('Tables:', cursor.fetchall())
    
    # Get all table schemas
    tables = cursor.fetchall()
    for t in tables:
        table_name = t[0]
        cursor.execute(f'PRAGMA table_info({table_name})')
        print(f'{table_name} columns:', cursor.fetchall())
    
    conn.close()
except Exception as e:
    print(f"Error: {e}")

