import sqlite3

conn = sqlite3.connect('college.db')
cursor = conn.cursor()

# Add SEMESTER column if not exists
try:
    cursor.execute('ALTER TABLE COURSE ADD COLUMN SEMESTER INTEGER')
    print("Added SEMESTER column")
except:
    print("SEMESTER column already exists or error adding")

# Update courses with semester data (mapping based on department and typical course progression)
semester_updates = [
    (5, 1),   # Data Structures -> Semester 5 (TE)
    (5, 2),   # Database Management Systems -> Semester 5
    (5, 3),   # Operating Systems -> Semester 5
    (5, 4),   # Computer Networks -> Semester 5
    (6, 5),   # Web Technology -> Semester 6
    (6, 6),   # Software Engineering -> Semester 6
    (7, 7),   # Machine Learning -> Semester 7
    (7, 8),   # Business Analytics -> Semester 7
    (5, 9),   # Microprocessors -> Semester 5
    (6, 10),  # Signals & Systems -> Semester 6
    (5, 11),  # Thermodynamics -> Semester 5
    (6, 12),  # Fluid Mechanics -> Semester 6
]

for sem, course_id in semester_updates:
    cursor.execute('UPDATE COURSE SET SEMESTER = ? WHERE COURSE_ID = ?', (sem, course_id))

conn.commit()

# Verify
cursor.execute('SELECT COURSE_NAME, SEMESTER FROM COURSE')
print("\nCourses with semester:")
for row in cursor.fetchall():
    print(f"  {row[0]} - Semester {row[1]}")

conn.close()

