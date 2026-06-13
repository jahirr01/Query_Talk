import sqlite3

conn = sqlite3.connect('college.db')
cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
print('Tables:', cursor.fetchall())

cursor.execute('PRAGMA table_info(STUDENT)')
print('\nSTUDENT columns:', cursor.fetchall())

cursor.execute('PRAGMA table_info(DEPARTMENT)')
print('DEPARTMENT columns:', cursor.fetchall())

cursor.execute('PRAGMA table_info(FACULTY)')
print('FACULTY columns:', cursor.fetchall())

cursor.execute('PRAGMA table_info(COURSE)')
print('COURSE columns:', cursor.fetchall())

# Check some sample data
cursor.execute('SELECT * FROM STUDENT LIMIT 3')
print('\nSample STUDENT data:', cursor.fetchall())

cursor.execute('SELECT * FROM DEPARTMENT LIMIT 3')
print('Sample DEPARTMENT data:', cursor.fetchall())

conn.close()

