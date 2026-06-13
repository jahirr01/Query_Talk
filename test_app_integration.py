import sys
import os
sys.path.append('.')

from app import get_available_databases, get_table_schema, generate_schema_prompt, parse_question_to_sql
from database_utils import DatabaseManager
import sqlite3

print('Testing app integration components...')

# Test database discovery
dbs = get_available_databases()
print(f'Available databases: {dbs}')

if dbs:
    db_path = dbs[0]
    print(f'Testing with database: {db_path}')

    # Test schema retrieval
    schema = get_table_schema(db_path)
    print(f'Schema keys: {list(schema.keys())}')

    if schema:
        table_name = list(schema.keys())[0]
        print(f'Testing with table: {table_name}')
        table_schema = schema[table_name]
        print(f'Table schema: {table_schema}')

        # Test prompt generation
        prompt = generate_schema_prompt(table_name, table_schema)
        print(f'Generated prompt length: {len(prompt)}')

        # Test fallback SQL parsing
        test_question = "How many students are there?"
        sql = parse_question_to_sql(test_question, table_name, dict(table_schema))
        print(f'Fallback SQL for "{test_question}": {sql}')

        # Test database manager
        dbm = DatabaseManager(db_path)
        dbm.connect()

        # Test analytics
        analytics = dbm.get_general_analytics(table_name)
        print(f'Analytics keys: {list(analytics.keys()) if analytics else None}')

        dbm.disconnect()

print('App integration test completed successfully.')
