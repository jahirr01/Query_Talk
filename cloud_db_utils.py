import psycopg2
import pymysql
from typing import Dict, List, Any, Optional, Tuple
import pandas as pd

class CloudDatabaseManager:
    """Unified interface for cloud database connections (PostgreSQL, MySQL)."""

    def __init__(self, db_type: str, host: str, port: int, database: str,
                 user: str, password: str):
        self.db_type = db_type.lower()
        self.host = host
        self.port = port
        self.database = database
        self.user = user
        self.password = password
        self.connection = None
        self.cursor = None

    def connect(self):
        """Establish database connection."""
        try:
            if self.db_type == 'postgresql':
                self.connection = psycopg2.connect(
                    host=self.host,
                    port=self.port,
                    database=self.database,
                    user=self.user,
                    password=self.password
                )
            elif self.db_type == 'mysql':
                self.connection = pymysql.connect(
                    host=self.host,
                    port=self.port,
                    database=self.database,
                    user=self.user,
                    password=self.password
                )
            else:
                raise ValueError(f"Unsupported database type: {self.db_type}")

            self.cursor = self.connection.cursor()
            return True
        except Exception as e:
            print(f"Connection failed: {e}")
            return False

    def disconnect(self):
        """Close database connection."""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()

    def execute_query(self, query: str, params=None) -> Optional[List[Dict[str, Any]]]:
        """Execute SQL query and return results as list of dictionaries."""
        try:
            if not self.connection:
                if not self.connect():
                    return None

            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)

            if self.cursor.description:
                columns = [desc[0] for desc in self.cursor.description]
                rows = self.cursor.fetchall()
                return [dict(zip(columns, row)) for row in rows]
            else:
                self.connection.commit()
                return []

        except Exception as e:
            print(f"Query execution failed: {e}")
            return None

    def get_table_schema(self, table_name: str) -> Dict[str, str]:
        """Get column information for a table."""
        try:
            if self.db_type == 'postgresql':
                query = """
                SELECT column_name, data_type
                FROM information_schema.columns
                WHERE table_name = %s AND table_schema = 'public'
                ORDER BY ordinal_position
                """
            elif self.db_type == 'mysql':
                query = """
                SELECT COLUMN_NAME, DATA_TYPE
                FROM INFORMATION_SCHEMA.COLUMNS
                WHERE TABLE_NAME = %s AND TABLE_SCHEMA = %s
                ORDER BY ORDINAL_POSITION
                """
                params = (table_name, self.database)
            else:
                return {}

            if self.db_type == 'postgresql':
                params = (table_name,)

            result = self.execute_query(query, params)
            if result:
                return {row['column_name' if self.db_type == 'postgresql' else 'COLUMN_NAME']:
                       row['data_type' if self.db_type == 'postgresql' else 'DATA_TYPE']
                       for row in result}
            return {}

        except Exception as e:
            print(f"Schema retrieval failed: {e}")
            return {}

    def get_tables(self) -> List[str]:
        """Get list of tables in the database."""
        try:
            if self.db_type == 'postgresql':
                query = """
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
                """
            elif self.db_type == 'mysql':
                query = """
                SELECT TABLE_NAME
                FROM INFORMATION_SCHEMA.TABLES
                WHERE TABLE_SCHEMA = %s AND TABLE_TYPE = 'BASE TABLE'
                """
                params = (self.database,)
            else:
                return []

            result = self.execute_query(query, params if self.db_type == 'mysql' else None)
            if result:
                key = 'table_name' if self.db_type == 'postgresql' else 'TABLE_NAME'
                return [row[key] for row in result]
            return []

        except Exception as e:
            print(f"Table listing failed: {e}")
            return []

    def get_numeric_columns(self, table_name: str) -> List[str]:
        """Get list of numeric columns for a table."""
        schema = self.get_table_schema(table_name)
        numeric_types = []
        if self.db_type == 'postgresql':
            numeric_types = ['integer', 'bigint', 'smallint', 'decimal', 'numeric', 'real', 'double precision']
        elif self.db_type == 'mysql':
            numeric_types = ['int', 'bigint', 'smallint', 'decimal', 'float', 'double']

        return [col for col, typ in schema.items() if any(nt in typ.lower() for nt in numeric_types)]

    def get_text_columns(self, table_name: str) -> List[str]:
        """Get list of text columns for a table."""
        schema = self.get_table_schema(table_name)
        text_types = []
        if self.db_type == 'postgresql':
            text_types = ['character varying', 'varchar', 'text', 'char']
        elif self.db_type == 'mysql':
            text_types = ['varchar', 'text', 'char', 'tinytext', 'mediumtext', 'longtext']

        return [col for col, typ in schema.items() if any(tt in typ.lower() for tt in text_types)]

    def get_general_analytics(self, table_name: str) -> Dict[str, Any]:
        """Generate general analytics for any table."""
        analytics = {}

        try:
            # Basic counts
            count_result = self.execute_query(f"SELECT COUNT(*) FROM {table_name}")
            analytics['total_records'] = count_result[0]['count'] if count_result else 0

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
                    analytics[f'{col}_avg'] = round(float(stat['avg_val']), 2) if stat['avg_val'] else None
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

    def test_connection(self) -> bool:
        """Test database connection."""
        try:
            if self.connect():
                self.disconnect()
                return True
            return False
        except Exception:
            return False
