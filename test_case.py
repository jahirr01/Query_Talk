import sqlite3
conn = sqlite3.connect('college.db')
cursor = conn.cursor()

# Test case sensitivity
cursor.execute("SELECT * FROM FACULTY WHERE DEPARTMENT = 'Computer Engineering'")
print("Exact match:", cursor.fetchall())

cursor.execute("SELECT * FROM FACULTY WHERE DEPARTMENT = 'computer engineering'")
print("Lowercase:", cursor.fetchall())

cursor.execute("SELECT * FROM FACULTY WHERE DEPARTMENT LIKE '%computer%'")
print("LIKE:", cursor.fetchall())

conn.close()

