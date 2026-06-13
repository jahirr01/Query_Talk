import sqlite3

def create_college_database():
    conn = sqlite3.connect('college.db')
    cursor = conn.cursor()
    
    # Create DEPARTMENT table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS DEPARTMENT (
            DEPT_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            DEPT_NAME VARCHAR(100) NOT NULL,
            HOD_NAME VARCHAR(100),
            BUILDING VARCHAR(50)
        )
    ''')
    
    # Create STUDENT table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS STUDENT (
            PRN INTEGER PRIMARY KEY,
            NAME VARCHAR(100) NOT NULL,
            CLASS VARCHAR(50),
            DEPARTMENT VARCHAR(100),
            AGE INTEGER,
            CGPI FLOAT
        )
    ''')
    
    # Create FACULTY table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS FACULTY (
            FACULTY_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            NAME VARCHAR(100) NOT NULL,
            DEPARTMENT VARCHAR(100),
            DESIGNATION VARCHAR(50)
        )
    ''')
    
    # Create COURSE table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS COURSE (
            COURSE_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            COURSE_NAME VARCHAR(100) NOT NULL,
            DEPARTMENT VARCHAR(100),
            CREDITS INTEGER
        )
    ''')
    
    # Populate DEPARTMENT
    dept_data = [
        (1, 'Computer Engineering', 'Dr. Smith', 'Building A'),
        (2, 'Information Technology', 'Dr. Johnson', 'Building A'),
        (3, 'Computer Science & Business Systems', 'Dr. Williams', 'Building B'),
        (4, 'Electronics & Telecommunication', 'Dr. Brown', 'Building C'),
        (5, 'Mechanical Engineering', 'Dr. Davis', 'Building D'),
        (6, 'Civil Engineering', 'Dr. Miller', 'Building E'),
    ]
    cursor.executemany('INSERT OR IGNORE INTO DEPARTMENT VALUES (?, ?, ?, ?)', dept_data)
    
    # Populate STUDENT
    student_data = [
        (2223000101, 'Alice Johnson', 'TE', 'Computer Engineering', 20, 8.5),
        (2223000102, 'Bob Smith', 'TE', 'Computer Engineering', 21, 7.8),
        (2223000103, 'Charlie Brown', 'TE', 'Computer Engineering', 20, 9.1),
        (2223000104, 'Diana Prince', 'TE', 'Computer Engineering', 19, 8.9),
        (2223000105, 'Ethan Hunt', 'TE', 'Information Technology', 20, 7.5),
        (2223000106, 'Fiona Green', 'TE', 'Information Technology', 21, 8.2),
        (2223000107, 'George Miller', 'TE', 'Information Technology', 20, 6.9),
        (2223000108, 'Hannah White', 'TE', 'Computer Science & Business Systems', 19, 8.7),
        (2223000109, 'Ian Clark', 'TE', 'Computer Science & Business Systems', 20, 7.4),
        (2223000110, 'Julia Roberts', 'TE', 'Computer Science & Business Systems', 21, 9.3),
        (2223000111, 'Kevin Hart', 'SE', 'Computer Engineering', 19, 8.0),
        (2223000112, 'Laura Palmer', 'SE', 'Computer Engineering', 18, 7.6),
        (2223000113, 'Mike Ross', 'SE', 'Information Technology', 19, 8.1),
        (2223000114, 'Nancy Drew', 'SE', 'Information Technology', 18, 9.0),
        (2223000115, 'Oliver Queen', 'SE', 'Computer Science & Business Systems', 19, 7.8),
        (2223000116, 'Patricia Adams', 'BE', 'Computer Engineering', 22, 8.8),
        (2223000117, 'Quincy Adams', 'BE', 'Computer Engineering', 23, 7.9),
        (2223000118, 'Rachel Green', 'BE', 'Information Technology', 22, 8.4),
        (2223000119, 'Samuel Jackson', 'BE', 'Information Technology', 21, 6.5),
        (2223000120, 'Tina Turner', 'BE', 'Computer Science & Business Systems', 22, 9.5),
    ]
    cursor.executemany('INSERT OR IGNORE INTO STUDENT VALUES (?, ?, ?, ?, ?, ?)', student_data)
    
    # Populate FACULTY
    faculty_data = [
        (1, 'Dr. Smith', 'Computer Engineering', 'Professor & HOD'),
        (2, 'Dr. John Davis', 'Computer Engineering', 'Associate Professor'),
        (3, 'Dr. Sarah Connor', 'Computer Engineering', 'Assistant Professor'),
        (4, 'Dr. Johnson', 'Information Technology', 'Professor & HOD'),
        (5, 'Dr. Emily Chen', 'Information Technology', 'Associate Professor'),
        (6, 'Dr. Michael Lee', 'Information Technology', 'Assistant Professor'),
        (7, 'Dr. Williams', 'Computer Science & Business Systems', 'Professor & HOD'),
        (8, 'Dr. Lisa Park', 'Computer Science & Business Systems', 'Associate Professor'),
        (9, 'Dr. Robert Taylor', 'Computer Science & Business Systems', 'Assistant Professor'),
        (10, 'Dr. Brown', 'Electronics & Telecommunication', 'Professor & HOD'),
        (11, 'Dr. David Wilson', 'Electronics & Telecommunication', 'Associate Professor'),
        (12, 'Dr. Jennifer Moore', 'Mechanical Engineering', 'Professor & HOD'),
    ]
    cursor.executemany('INSERT OR IGNORE INTO FACULTY VALUES (?, ?, ?, ?)', faculty_data)
    
    # Populate COURSE - for semester 5, we have courses across departments
    course_data = [
        (1, 'Data Structures', 'Computer Engineering', 4),
        (2, 'Database Management Systems', 'Computer Engineering', 3),
        (3, 'Operating Systems', 'Computer Engineering', 4),
        (4, 'Computer Networks', 'Information Technology', 3),
        (5, 'Web Technology', 'Information Technology', 3),
        (6, 'Software Engineering', 'Information Technology', 4),
        (7, 'Machine Learning', 'Computer Science & Business Systems', 4),
        (8, 'Business Analytics', 'Computer Science & Business Systems', 3),
        (9, 'Microprocessors', 'Electronics & Telecommunication', 4),
        (10, 'Signals & Systems', 'Electronics & Telecommunication', 4),
        (11, 'Thermodynamics', 'Mechanical Engineering', 4),
        (12, 'Fluid Mechanics', 'Mechanical Engineering', 3),
    ]
    cursor.executemany('INSERT OR IGNORE INTO COURSE VALUES (?, ?, ?, ?)', course_data)
    
    conn.commit()
    conn.close()
    print("College database created and populated successfully!")

if __name__ == "__main__":
    create_college_database()

