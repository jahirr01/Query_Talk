import sqlite3
from typing import Dict, List, Any, Optional

class DatabaseManager:
    def __init__(self, db_path):
        self.db_path = db_path
        self.conn = None
        self.cursor = None

    def connect(self):
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()

    def disconnect(self):
        if self.conn:
            self.conn.close()

    def execute_query(self, query, params=None):
        try:
            # ensure connection
            if not self.conn:
                self.connect()

            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)

            rows = self.cursor.fetchall()
            # return results as list of dicts when possible
            cols = [c[0] for c in self.cursor.description] if self.cursor.description else []
            if cols:
                return [dict(zip(cols, r)) for r in rows]
            return rows
        except sqlite3.Error as e:
            print(f"Error executing query: {e}")
            return None

    def get_table_schema(self, table_name: str) -> Dict[str, str]:
        """Get column names and types for a table."""
        try:
            if not self.conn:
                self.connect()
            self.cursor.execute(f"PRAGMA table_info('{table_name}')")
            columns = self.cursor.fetchall()
            return {col[1]: col[2] for col in columns}  # name: type
        except Exception as e:
            print(f"Error getting schema for {table_name}: {e}")
            return {}

    def get_numeric_columns(self, table_name: str) -> List[str]:
        """Get list of numeric columns for a table."""
        schema = self.get_table_schema(table_name)
        numeric_types = ['int', 'float', 'decimal', 'real', 'numeric']
        return [col for col, typ in schema.items() if any(nt in typ.lower() for nt in numeric_types)]

    def get_text_columns(self, table_name: str) -> List[str]:
        """Get list of text columns for a table."""
        schema = self.get_table_schema(table_name)
        text_types = ['varchar', 'text', 'char']
        return [col for col, typ in schema.items() if any(tt in typ.lower() for tt in text_types)]

    def get_general_analytics(self, table_name: str) -> Dict[str, Any]:
        """Generate general analytics for any table."""
        analytics = {}

        try:
            if not self.conn:
                self.connect()

            # Basic counts
            count_result = self.execute_query(f"SELECT COUNT(*) FROM {table_name}")
            analytics['total_records'] = count_result[0]['COUNT(*)'] if count_result else 0

            # Numeric column statistics
            numeric_cols = self.get_numeric_columns(table_name)
            for col in numeric_cols:
                stats = self.execute_query(f"""
                    SELECT
                        AVG({col}) as avg_val,
                        MIN({col}) as min_val,
                        MAX({col}) as max_val,
                        COUNT({col}) as count_val
                    FROM {table_name}
                    WHERE {col} IS NOT NULL
                """)
                if stats:
                    stat = stats[0]
                    analytics[f'{col}_avg'] = round(stat['avg_val'], 2) if stat['avg_val'] else None
                    analytics[f'{col}_min'] = stat['min_val']
                    analytics[f'{col}_max'] = stat['max_val']
                    analytics[f'{col}_count'] = stat['count_val']

            # Text column distinct values
            text_cols = self.get_text_columns(table_name)
            for col in text_cols:
                distinct_vals = self.execute_query(f"""
                    SELECT {col}, COUNT(*) as count
                    FROM {table_name}
                    WHERE {col} IS NOT NULL
                    GROUP BY {col}
                    ORDER BY count DESC
                    LIMIT 10
                """)
                if distinct_vals:
                    analytics[f'{col}_distinct'] = distinct_vals

        except Exception as e:
            print(f"Error generating analytics for {table_name}: {e}")

        return analytics

    def get_department_analytics(self):
        query = """
        SELECT
            d.DEPT_NAME,
            COUNT(DISTINCT s.PRN) as StudentCount,
            COUNT(DISTINCT f.FACULTY_ID) as FacultyCount,
            ROUND(AVG(s.CGPI), 2) as AvgCGPI,
            COUNT(DISTINCT c.COURSE_ID) as CourseCount
        FROM DEPARTMENT d
        LEFT JOIN STUDENT s ON d.DEPT_NAME = s.DEPARTMENT
        LEFT JOIN FACULTY f ON d.DEPT_NAME = f.DEPARTMENT
        LEFT JOIN COURSE c ON d.DEPT_NAME = c.DEPARTMENT
        GROUP BY d.DEPT_NAME
        """
        return self.execute_query(query)

    def create_analytics_views(self):
        views = [
            """
            CREATE VIEW IF NOT EXISTS DepartmentPerformance AS
            SELECT
                d.DEPT_NAME,
                COUNT(s.PRN) as TotalStudents,
                ROUND(AVG(s.CGPI), 2) as AverageCGPI,
                COUNT(f.FACULTY_ID) as TotalFaculty
            FROM DEPARTMENT d
            LEFT JOIN STUDENT s ON d.DEPT_NAME = s.DEPARTMENT
            LEFT JOIN FACULTY f ON d.DEPT_NAME = f.DEPARTMENT
            GROUP BY d.DEPT_NAME
            """,
            """
            CREATE VIEW IF NOT EXISTS StudentPerformance AS
            SELECT
                s.PRN,
                s.NAME,
                s.DEPARTMENT,
                s.CGPI,
                COUNT(e.COURSE_ID) as CoursesEnrolled,
                ROUND(AVG(CASE
                    WHEN e.GRADE = 'A+' THEN 10
                    WHEN e.GRADE = 'A' THEN 9
                    WHEN e.GRADE = 'B+' THEN 8
                    WHEN e.GRADE = 'B' THEN 7
                    WHEN e.GRADE = 'C' THEN 6
                    ELSE 5
                END), 2) as GPA
            FROM STUDENT s
            LEFT JOIN ENROLLMENT e ON s.PRN = e.STUDENT_PRN
            GROUP BY s.PRN
            """
        ]

        for view in views:
            self.execute_query(view)
            self.conn.commit()
