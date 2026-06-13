import sqlite3
from fallback_sql import parse_question_to_sql

# Get the schema for each table
def get_schema(db_path, table_name):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info('{table_name}')")
    columns = cursor.fetchall()
    conn.close()
    # Format: {col_name: type}
    return {col[1]: col[2] for col in columns}

db_path = 'college.db'

# Test with different tables
student_cols = get_schema(db_path, 'STUDENT')
dept_cols = get_schema(db_path, 'DEPARTMENT')
faculty_cols = get_schema(db_path, 'FACULTY')
course_cols = get_schema(db_path, 'COURSE')

print("=== STUDENT columns:", student_cols)
print("\n=== DEPARTMENT columns:", dept_cols)
print("\n=== FACULTY columns:", faculty_cols)
print("\n=== COURSE columns:", course_cols)

# Test queries based on the 5 demo queries from instructions
test_queries = [
    # Query 1: Show students with CGPI greater than 8
    ("Show students with CGPI greater than 8", "STUDENT", student_cols),
    
    # Query 2: List all departments
    ("List all departments", "DEPARTMENT", dept_cols),
    
    # Query 3: Show faculty in Computer Engineering department
    ("Show faculty in Computer Engineering", "FACULTY", faculty_cols),
    
    # Query 4: List all courses
    ("List all courses", "COURSE", course_cols),
    
    # Query 5: Show all students in final year (BE)
    ("Show all students in final year", "STUDENT", student_cols),
    
    # Additional tests
    ("Show students with CGPI above 8", "STUDENT", student_cols),
    ("List all departments", "DEPARTMENT", dept_cols),
    ("Show faculty in CSBS department", "FACULTY", faculty_cols),
]

print("\n=== TESTING FALLBACK SQL PARSER ===")
for question, table_name, columns in test_queries:
    sql = parse_question_to_sql(question, table_name, columns)
    print(f"\nQ: {question}")
    print(f"   Table: {table_name}")
    print(f"   SQL: {sql}")
    
    # Execute the SQL to verify it works
    if sql:
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute(sql)
            results = cursor.fetchall()
            print(f"   Results: {len(results)} rows")
            conn.close()
        except Exception as e:
            print(f"   ERROR: {e}")

