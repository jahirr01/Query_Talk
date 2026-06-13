import re
from typing import List, Optional, Dict, Tuple


def _parse_atomic_condition(token: str, columns: Dict[str, str]) -> Optional[str]:
    """Parse atomic conditions based on available columns and their types."""
    token = token.strip()

    # Find numeric columns for comparisons
    numeric_cols = [col for col, typ in columns.items() if typ.lower() in ('int', 'float', 'decimal', 'real', 'numeric')]

    # Generic numeric comparisons (e.g., "cgpi > 8", "age < 21")
    for col in numeric_cols:
        col_lower = col.lower()
        # Match patterns like "column_name operator value"
        m = re.search(rf"{col_lower}\s*(>=|<=|>|<|=|greater than|less than|above|below|equal to)\s*(\d+(?:\.\d+)?)", token)
        if m:
            op = m.group(1)
            val = m.group(2)
            if op in ("greater than", "above"):
                op_sql = ">"
            elif op in ("less than", "below"):
                op_sql = "<"
            elif op == "equal to":
                op_sql = "="
            else:
                op_sql = op
            return f"{col} {op_sql} {val}"

    # Text columns for equality
    text_cols = [col for col, typ in columns.items() if typ.lower() in ('varchar', 'text', 'char')]

    for col in text_cols:
        col_lower = col.lower()
        # Match patterns like "column_name is value" or "value in column_name"
        m = re.search(rf"{col_lower}\s*(?:is|=)\s*\"?([^\"]+)\"?", token)
        if m:
            value = m.group(1).strip()
            return f"{col} = \"{value}\""

        # Reverse: "value in column_name"
        m = re.search(rf"\"?([^\"]+)\"?\s+in\s+{col_lower}", token)
        if m:
            value = m.group(1).strip()
            return f"{col} = \"{value}\""

    # Generic ID lookups (assuming columns ending with _id or containing 'id' are IDs)
    id_cols = [col for col in columns.keys() if 'id' in col.lower() or col.lower().endswith('_id')]

    for col in id_cols:
        col_lower = col.lower()
        m = re.search(rf"{col_lower}[^0-9]*(\d+)", token)
        if m:
            return f"{col} = {m.group(1)}"

    return None


def parse_question_to_sql(question: str, table_name: str, columns: Dict[str, str]) -> Optional[str]:
    """Map a natural-language question to a SQL query for any table.

    Supports combined conditions with 'and' / 'or', simple top-N with filters,
    basic comparisons for numeric columns, text equality, ID lookups, aggregates.
    """
    if not question or not columns:
        return None

    q = question.strip().lower()

    # === FIRST: Handle special department, class, and semester filters ===
    text_cols = [col for col, typ in columns.items() if typ.lower() in ('varchar', 'text', 'char')]
    
    # Special handling for CLASS column (year mapping) - BEFORE "show all"
    if 'CLASS' in columns:
        year_mapping = {
            'first year': 'FE',
            'second year': 'SE', 
            'third year': 'TE',
            'final year': 'BE',
        }
        for year_name, class_code in year_mapping.items():
            if year_name in q:
                return f"SELECT * FROM {table_name} WHERE CLASS = '{class_code}';"
        
        # Direct class queries like "show me TE class students"
        m = re.search(r'\b(fe|se|te|be)\b', q)
        if m:
            class_code = m.group(1).upper()
            return f"SELECT * FROM {table_name} WHERE CLASS = '{class_code}';"

    # Special handling for DEPARTMENT column
    if 'DEPARTMENT' in columns:
        # Handle CSBS shorthand - convert to proper case
        q_modified = q.replace('csbs', 'computer science & business systems')
        
        # Patterns like "faculty in Computer Engineering"
        m = re.search(r"(?:in|from|of)\s+([a-zA-Z\s&]+?)(?:\s+department|\s+dept|\s+table|$)", q_modified)
        if m:
            value = m.group(1).strip()
            value = re.sub(r'\s+', ' ', value).strip()
            if value and len(value) > 2:
                # Convert to title case for proper case matching
                value_title = value.title().replace('&', '&')
                return f"SELECT * FROM {table_name} WHERE DEPARTMENT = '{value_title}';"
        
        # Pattern: "department Computer Engineering"  
        m = re.search(r"department\s+([a-zA-Z\s&]+)", q_modified)
        if m:
            value = m.group(1).strip()
            value = re.sub(r'\s+', ' ', value).strip()
            if value and len(value) > 2:
                value_title = value.title()
                return f"SELECT * FROM {table_name} WHERE DEPARTMENT = '{value_title}';"

    # Special handling for SEMESTER column
    if 'SEMESTER' in columns:
        # Pattern: "semester 5", "in semester 5", "semester 5 courses"
        m = re.search(r"semester\s+(\d+)", q)
        if m:
            semester = m.group(1)
            return f"SELECT * FROM {table_name} WHERE SEMESTER = {semester};"

    # Quick exact patterns
    if re.search(r"how many|count( of)? (entries|records)|number of", q):
        return f"SELECT COUNT(*) FROM {table_name};"

    if re.search(r"list all|show all|give me all|select all", q):
        return f"SELECT * FROM {table_name};"

    # Find numeric columns for aggregates
    numeric_cols = [col for col, typ in columns.items() if typ.lower() in ('int', 'float', 'decimal', 'real', 'numeric')]

    # Average queries
    for col in numeric_cols:
        col_lower = col.lower()
        if re.search(rf"average {col_lower}|mean {col_lower}|avg {col_lower}", q):
            return f"SELECT AVG({col}) FROM {table_name};"

    # Min/Max queries
    for col in numeric_cols:
        col_lower = col.lower()
        if re.search(rf"(highest|max|maximum|top) {col_lower}", q):
            return f"SELECT * FROM {table_name} ORDER BY {col} DESC LIMIT 1;"
        if re.search(rf"(lowest|min|minimum) {col_lower}", q):
            return f"SELECT * FROM {table_name} ORDER BY {col} ASC LIMIT 1;"

    # Top N with optional filters
    m_top = re.search(r"top\s+(\d+)\s+(?:records?|entries?)(?:\s+with\s+(.+))?", q)
    if m_top:
        n = int(m_top.group(1))
        tail = m_top.group(2)
        where_parts: List[str] = []
        if tail:
            # Parse conditions from tail
            connector = ' or ' if ' or ' in tail else ' and '
            tokens = [t.strip() for t in re.split(r'\band\b|\bor\b', tail)]
            for tk in tokens:
                part = _parse_atomic_condition(tk, columns)
                if part:
                    where_parts.append(part)
        where_clause = ''
        if where_parts:
            where_clause = ' WHERE ' + ' AND '.join(where_parts)
        # Order by first numeric column if available, else just limit
        order_by = f" ORDER BY {numeric_cols[0]} DESC" if numeric_cols else ""
        return f"SELECT * FROM {table_name}{where_clause}{order_by} LIMIT {n};"

    # Combined conditions (and/or)
    if ' and ' in q or ' or ' in q:
        connector = ' OR ' if ' or ' in q and ' and ' not in q else ' AND '
        tokens = [t.strip() for t in re.split(r'\band\b|\bor\b', q)]
        parts: List[str] = []
        for tk in tokens:
            p = _parse_atomic_condition(tk, columns)
            if p:
                parts.append(p)
        if parts:
            where = (' ' + connector + ' ').join(parts) if connector.strip() else ' AND '.join(parts)
            return f"SELECT * FROM {table_name} WHERE {where};"

    # Fallback single-phrase parsing
    single = _parse_atomic_condition(q, columns)
    if single:
        return f"SELECT * FROM {table_name} WHERE {single};"

    # Enhanced parsing for common patterns
    # Department or category filters
    text_cols = [col for col, typ in columns.items() if typ.lower() in ('varchar', 'text', 'char')]
    for col in text_cols:
        col_lower = col.lower()
        
        # Special handling for department column
        if 'department' in col_lower:
            # Handle CSBS shorthand
            q_modified = q.replace('csbs', 'Computer Science & Business Systems')
            
            # Patterns like "faculty in Computer Engineering" or "from Computer Engineering department"
            m = re.search(rf"(?:in|from|of)\s+([a-zA-Z\s&]+?)(?:\s+department|\s+dept|$)", q_modified)
            if m:
                value = m.group(1).strip()
                # Clean up the value
                value = re.sub(r'\s+', ' ', value).strip()
                if value and len(value) > 1:
                    return f"SELECT * FROM {table_name} WHERE {col} = '{value}';"
            
            # Pattern: "department Computer Engineering"
            m = re.search(rf"department\s+([a-zA-Z\s&]+)", q_modified)
            if m:
                value = m.group(1).strip()
                value = re.sub(r'\s+', ' ', value).strip()
                if value and len(value) > 1:
                    return f"SELECT * FROM {table_name} WHERE {col} = '{value}';"

        # Special handling for CLASS column (year mapping)
        if 'class' in col_lower:
            # Map year names to class codes
            year_mapping = {
                'first year': 'FE',
                'second year': 'SE', 
                'third year': 'TE',
                'final year': 'BE',
                'be': 'BE',
                'te': 'TE',
                'se': 'SE',
                'fe': 'FE'
            }
            for year_name, class_code in year_mapping.items():
                if year_name in q:
                    return f"SELECT * FROM {table_name} WHERE {col} = '{class_code}';"
            
            # Direct class queries like "show me TE class students"
            m = re.search(r'\b(fe|se|te|be)\b', q)
            if m:
                class_code = m.group(1).upper()
                return f"SELECT * FROM {table_name} WHERE {col} = '{class_code}';"

        # Patterns like "students from computer engineering" or "department computer engineering"
        m = re.search(rf"(?:from|in|with)\s+{col_lower}\s+(.+)", q)
        if m:
            value = m.group(1).strip()
            return f"SELECT * FROM {table_name} WHERE {col} = '{value}';"

        # "computer engineering students"
        m = re.search(rf"(.+)\s+{col_lower}", q)
        if m:
            value = m.group(1).strip()
            return f"SELECT * FROM {table_name} WHERE {col} = '{value}';"

    # Numeric comparisons with words
    for col in numeric_cols:
        col_lower = col.lower()
        # "cgpi above 8" or "age less than 21"
        m = re.search(rf"{col_lower}\s+(above|below|greater|less|higher|lower)\s+(\d+(?:\.\d+)?)", q)
        if m:
            op_word = m.group(1)
            val = m.group(2)
            if op_word in ('above', 'greater', 'higher'):
                op = '>'
            elif op_word in ('below', 'less', 'lower'):
                op = '<'
            else:
                op = '>'
            return f"SELECT * FROM {table_name} WHERE {col} {op} {val};"

    # Generic text search
    for col in text_cols:
        col_lower = col.lower()
        # "name john" or "department engineering"
        m = re.search(rf"{col_lower}\s+(.+)", q)
        if m:
            value = m.group(1).strip()
            return f"SELECT * FROM {table_name} WHERE {col} LIKE '%{value}%';"

    # If no specific pattern matches, return all records as fallback
    return f"SELECT * FROM {table_name};"


if __name__ == "__main__":
    # Test with sample STUDENT table schema
    student_columns = {
        'PRN': 'INT',
        'NAME': 'VARCHAR(50)',
        'CLASS': 'VARCHAR(25)',
        'DEPARTMENT': 'VARCHAR(50)',
        'AGE': 'INT',
        'CGPI': 'FLOAT'
    }

    samples = [
        "How many students are there?",
        "List all students",
        "Show students in Computer Engineering department",
        "Top 3 students by CGPI",
        "Top 5 students in Computer Engineering with CGPI > 8",
        "Students with CGPI greater than 8 and age < 21",
        "PRN 2223000877",
        "Average CGPI",
    ]
    for s in samples:
        print(s)
        print(parse_question_to_sql(s, "STUDENT", student_columns))
        print()

