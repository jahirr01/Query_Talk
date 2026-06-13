import sqlite3
from fallback_sql import parse_question_to_sql

# Get the schema for COURSE table
def get_schema(db_path, table_name):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info('{table_name}')")
    columns = cursor.fetchall()
    conn.close()
    return {col[1]: col[2] for col in columns}

db_path = 'college.db'
course_cols = get_schema(db_path, 'COURSE')

print("=== COURSE columns:", course_cols)

# Test semester query
test_queries = [
    "List courses in semester 5",
    "Show courses in semester 6",
    "Courses for semester 7",
]

print("\n=== TESTING SEMESTER QUERIES ===")
for question in test_queries:
    sql = parse_question_to_sql(question, "COURSE", course_cols)
    print(f"\nQ: {question}")
    print(f"   SQL: {sql}")
    
    if sql:
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute(sql)
            results = cursor.fetchall()
            print(f"   Results: {len(results)} rows")
            for r in results[:3]:
                print(f"     {r}")
            conn.close()
        except Exception as e:
            print(f"   ERROR: {e}")

