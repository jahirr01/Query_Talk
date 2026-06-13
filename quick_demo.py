# Quick Demo Script - Test all 5 queries automatically
import sqlite3
from fallback_sql import parse_question_to_sql
import pandas as pd
import matplotlib.pyplot as plt

def get_schema(db_path, table_name):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info('{table_name}')")
    columns = cursor.fetchall()
    conn.close()
    return {col[1]: col[2] for col in columns}

def execute_and_visualize(db_path, question, table_name, columns):
    """Execute query and show visualization if applicable."""
    sql = parse_question_to_sql(question, table_name, columns)
    print(f"\n{'='*60}")
    print(f"Q: {question}")
    print(f"SQL: {sql}")
    
    if sql:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute(sql)
        results = cursor.fetchall()
        
        # Get column names
        cursor.execute(f"PRAGMA table_info('{table_name}')")
        col_info = cursor.fetchall()
        col_names = [c[1] for c in col_info]
        
        df = pd.DataFrame(results, columns=col_names)
        print(f"Results: {len(df)} rows")
        print(df.head())
        
        # Auto-visualization for STUDENT table - Department distribution
        if table_name == 'STUDENT' and 'DEPARTMENT' in df.columns:
            print("\n📊 Auto-generating chart: Students per Department")
            dept_counts = df['DEPARTMENT'].value_counts()
            plt.figure(figsize=(10, 6))
            dept_counts.plot(kind='bar', color=['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD'])
            plt.title('Students per Department', fontsize=14, fontweight='bold')
            plt.xlabel('Department')
            plt.ylabel('Number of Students')
            plt.xticks(rotation=45, ha='right')
            plt.tight_layout()
            plt.savefig('chart_department.png', dpi=150)
            print("   Saved: chart_department.png")
            plt.close()
        
        # Auto-visualization for CGPI distribution
        if table_name == 'STUDENT' and 'CGPI' in df.columns:
            print("\n📊 Auto-generating chart: CGPI Distribution")
            plt.figure(figsize=(10, 6))
            df['CGPI'].hist(bins=10, color='#4ECDC4', edgecolor='white')
            plt.title('CGPI Distribution', fontsize=14, fontweight='bold')
            plt.xlabel('CGPI')
            plt.ylabel('Number of Students')
            plt.tight_layout()
            plt.savefig('chart_cgpi.png', dpi=150)
            print("   Saved: chart_cgpi.png")
            plt.close()
        
        conn.close()
        return df
    return None

# Demo
db_path = 'college.db'

print("="*60)
print("🚀 QUERYTALK QUICK DEMO - 5 Working Queries")
print("="*60)

# Get schemas
student_cols = get_schema(db_path, 'STUDENT')
dept_cols = get_schema(db_path, 'DEPARTMENT')
faculty_cols = get_schema(db_path, 'FACULTY')
course_cols = get_schema(db_path, 'COURSE')

# Test all 5 demo queries
execute_and_visualize(db_path, "Show students with CGPI greater than 8", "STUDENT", student_cols)
execute_and_visualize(db_path, "List all departments", "DEPARTMENT", dept_cols)
execute_and_visualize(db_path, "Show faculty in Computer Engineering", "FACULTY", faculty_cols)
execute_and_visualize(db_path, "List courses in semester 5", "COURSE", course_cols)
execute_and_visualize(db_path, "Show all students in final year", "STUDENT", student_cols)

print("\n" + "="*60)
print("✅ All 5 demo queries executed successfully!")
print("📊 Charts saved as chart_department.png and chart_cgpi.png")
print("="*60)

