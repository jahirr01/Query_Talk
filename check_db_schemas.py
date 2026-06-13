import sqlite3

# Check agriculture.db tables and schemas
print('=== AGRICULTURE.DB ===')
conn = sqlite3.connect('agriculture.db')
cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
print(f'Tables: {[t[0] for t in tables]}')

for table in tables:
    table_name = table[0]
    if table_name.startswith('sqlite_'):
        continue
    print(f'\n--- {table_name} ---')
    cursor.execute(f'PRAGMA table_info({table_name})')
    schema = cursor.fetchall()
    print(f'Schema: {[(col[1], col[2]) for col in schema]}')

    cursor.execute(f'SELECT COUNT(*) FROM {table_name}')
    count = cursor.fetchone()[0]
    print(f'Records: {count}')

conn.close()

print('\n=== ECOMMERCE.DB ===')
conn = sqlite3.connect('ecommerce.db')
cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
print(f'Tables: {[t[0] for t in tables]}')

for table in tables:
    table_name = table[0]
    if table_name.startswith('sqlite_'):
        continue
    print(f'\n--- {table_name} ---')
    cursor.execute(f'PRAGMA table_info({table_name})')
    schema = cursor.fetchall()
    print(f'Schema: {[(col[1], col[2]) for col in schema]}')

    cursor.execute(f'SELECT COUNT(*) FROM {table_name}')
    count = cursor.fetchone()[0]
    print(f'Records: {count}')

conn.close()
