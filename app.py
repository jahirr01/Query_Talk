from dotenv import load_dotenv
load_dotenv()  # load all environment variables

import streamlit as st
import os
import sqlite3
import google.generativeai as genai
import re
from fallback_sql import parse_question_to_sql
from datetime import datetime
import pandas as pd
import numpy as np
import glob
import matplotlib.pyplot as plt
from database_utils import DatabaseManager
from cloud_db_utils import CloudDatabaseManager

# Import authentication modules
from auth_utils import (
    is_authenticated, get_current_user_id, get_current_user_email,
    get_current_user_role, logout, login_user
)
from user_models import User, initialize_auth_database
import time

# Initialize authentication database on startup
initialize_auth_database("users.db")

# ============ ENHANCED FEATURES INITIALIZATION ============
# Dark mode
if 'dark_mode' not in st.session_state:
    st.session_state.dark_mode = False

# Query feedback tracking
if 'query_feedback' not in st.session_state:
    st.session_state.query_feedback = {}

# ============ HELPER FUNCTIONS FOR ENHANCED FEATURES ============

def validate_sql_query(sql: str) -> tuple[bool, str]:
    """
    Validate SQL query for security.
    Returns (is_valid, error_message)
    """
    sql_upper = sql.upper().strip()
    
    # Block dangerous operations
    dangerous_keywords = [
        'DROP', 'DELETE', 'UPDATE', 'INSERT', 'ALTER', 
        'CREATE', 'TRUNCATE', 'EXEC', 'EXECUTE', 'GRANT', 'REVOKE'
    ]
    
    for keyword in dangerous_keywords:
        if sql_upper.startswith(keyword):
            return False, f"⚠️ Security: '{keyword}' operations are not allowed. Only SELECT queries are permitted for safety."
    
    # Check if it's at least a SELECT query
    if not sql_upper.startswith('SELECT'):
        return False, "⚠️ Only SELECT queries are allowed."
    
    return True, ""

def get_query_suggestions(table_name: str, schema: list) -> list:
    """Get AI-powered query suggestions based on table schema."""
    suggestions = []
    
    # Get column names
    columns = [col[0] for col in schema]
    
    # Generate generic suggestions based on columns
    for col in columns[:3]:  # Limit to first 3 columns
        col_lower = col.lower()
        
        if 'name' in col_lower:
            suggestions.append(f"Show all {col} values")
        elif 'id' in col_lower:
            suggestions.append(f"Count total records using {col}")
    
    # Add common suggestions
    if 'cgpi' in [c.lower() for c in columns]:
        suggestions.append("Show students with CGPI above 8")
        suggestions.append("List top 5 students by CGPI")
    if 'department' in [c.lower() for c in columns]:
        suggestions.append("Show all departments")
        suggestions.append("Count students per department")
    if 'age' in [c.lower() for c in columns]:
        suggestions.append("Show students by age group")
    
    return suggestions[:5]  # Return max 5 suggestions

def generate_sql_explanation(sql: str, question: str) -> str:
    """Generate AI explanation of the SQL query."""
    try:
        prompt = f"""
        Explain this SQL query in simple terms:
        
        Question: {question}
        SQL: {sql}
        
        Provide a brief explanation (1-2 sentences) of what this query does.
        """
        
        model = genai.GenerativeModel(
            model_name="models/gemini-pro-latest",
            generation_config={"temperature": 0.3, "max_output_tokens": 100}
        )
        
        response = model.generate_content(prompt)
        return response.text.strip() if hasattr(response, 'text') else ""
    except Exception:
        return "This query retrieves data based on your question."

def test_database_connection(db_path: str) -> tuple[bool, str]:
    """Test if database connection is successful."""
    try:
        conn = sqlite3.connect(db_path, timeout=5)
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        cursor.fetchone()
        conn.close()
        return True, "✅ Connection successful!"
    except Exception as e:
        return False, f"❌ Connection failed: {str(e)}"

def render_schema_viewer(db_path: str):
    """Render database schema viewer in sidebar."""
    st.sidebar.markdown("### 📋 Database Schema")
    
    try:
        schema = get_table_schema(db_path)
        
        if not schema:
            st.sidebar.warning("No tables found")
            return
        
        # Show all tables
        st.sidebar.markdown("**Tables:**")
        for table_name in schema.keys():
            with st.sidebar.expander(f"📄 {table_name}"):
                st.markdown(f"**Columns:**")
                for col_name, col_type in schema[table_name]:
                    st.markdown(f"• `{col_name}` ({col_type})")
    except Exception as e:
        st.sidebar.error(f"Error loading schema: {str(e)}")

# Dark mode CSS
def get_dark_mode_css() -> str:
    """Get CSS for dark mode."""
    return """
    <style>
    /* Dark mode styles */
    .stApp {
        background-color: #1e1e1e;
        color: #ffffff;
    }
    .stTextInput > div > div > input {
        background-color: #2d2d2d;
        color: #ffffff;
    }
    .stTextInput > label {
        color: #ffffff !important;
    }
    .stSidebar {
        background-color: #252525;
    }
    .stSidebar > div > div > div > div > div {
        color: #ffffff;
    }
    h1, h2, h3, h4, h5, h6, p, div {
        color: #ffffff !important;
    }
    .stCodeBlock {
        background-color: #2d2d2d;
    }
    .stDataFrame {
        background-color: #2d2d2d;
    }
    /* Toast notifications */
    .toast {
        background-color: #333333;
        color: #ffffff;
    }
    </style>
    """

def get_light_mode_css() -> str:
    """Get CSS for light mode."""
    return """
    <style>
    /* Light mode - default Streamlit styles */
    .stApp {
        background-color: #ffffff;
        color: #000000;
    }
    </style>
    """

# Load custom CSS
def load_css():
    import os
    css_path = os.path.join(os.path.dirname(__file__), "style.css")
    try:
        with open(css_path) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        # Try alternative path
        try:
            with open("Query_Talk/style.css") as f:
                st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
        except FileNotFoundError:
            st.warning("Custom CSS not found, using default styling")

load_css()

def get_available_databases():
    """Return a list of available SQLite databases in the current directory."""
    db_files = glob.glob("*.db")
    return db_files

def get_table_schema(db_path):
    """Get schema information for all tables in the database."""
    conn = sqlite3.connect(db_path)
    tables = {}
    cursor = conn.cursor()
    
    # Get list of tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    table_names = cursor.fetchall()
    
    # Get schema for each table
    for table in table_names:
        table_name = table[0]
        cursor.execute(f"PRAGMA table_info('{table_name}')")
        columns = cursor.fetchall()
        # Format: [(cid, name, type, notnull, dflt_value, pk), ...]
        tables[table_name] = [(col[1], col[2]) for col in columns]  # Just name and type
        
    conn.close()
    return tables

def generate_schema_prompt(table_name, schema):
    """Generate a prompt based on table schema."""
    columns = [f"{col[0]} ({col[1]})" for col in schema]
    return f"""You are an expert in converting English questions to SQL query!
The SQL database table {table_name} has the following columns - {', '.join(columns)}

For example:
1. "How many entries are in the table?" would generate:
   SELECT COUNT(*) FROM {table_name};
2. "Show me all records" would generate:
   SELECT * FROM {table_name};

Generate only the SQL query to answer the question. Do not include code fences or the word 'sql' in the response."""

# ---------- History helpers (stores question, generated_sql, timestamp) ----------
def init_history_table(db_path: str):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS QUERY_HISTORY(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT,
            sql TEXT,
            created_at TEXT,
            model TEXT,
            database_name TEXT,
            table_name TEXT
        );
        """
    )
    conn.commit()
    
    # Check if we need to add the new columns
    cur.execute("PRAGMA table_info('QUERY_HISTORY')")
    cols = {r[1] for r in cur.fetchall()}
    
    # Add new columns if they don't exist
    new_columns = {
        'model': 'TEXT',
        'database_name': 'TEXT',
        'table_name': 'TEXT'
    }
    
    for col_name, col_type in new_columns.items():
        if col_name not in cols:
            try:
                cur.execute(f"ALTER TABLE QUERY_HISTORY ADD COLUMN {col_name} {col_type}")
                conn.commit()
            except Exception:
                # ignore if alter fails (older sqlite versions or concurrent access)
                pass
    
    conn.close()


def save_history(db_path: str, question: str, sql_text: str, model: str | None = None):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO QUERY_HISTORY(
            question, sql, created_at, model, database_name, table_name
        ) VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            question,
            sql_text,
            datetime.utcnow().isoformat(),
            model,
            st.session_state.get('selected_db'),
            st.session_state.get('selected_table')
        )
    )
    conn.commit()
    conn.close()


def get_history(db_path: str):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute(
        """
        SELECT 
            id, question, sql, created_at, 
            model, database_name, table_name 
        FROM QUERY_HISTORY 
        ORDER BY id DESC
        """
    )
    rows = cur.fetchall()
    conn.close()
    return rows


def delete_history(db_path: str, row_id: int):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("DELETE FROM QUERY_HISTORY WHERE id = ?", (row_id,))
    conn.commit()
    conn.close()

# Initialize history table on import for all available databases
for _db in get_available_databases():
    try:
        init_history_table(_db)
    except Exception:
        # ignore initialization errors (concurrency/locks/old sqlite)
        pass

# Configuration of our API key
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("Please set the GOOGLE_API_KEY environment variable")

genai.configure(api_key=api_key)

# (No audio/speech dependencies - text input only)

# function to load google Gemini Model & provide query as response
def get_gemini_response(question, prompt, model_name: str = "models/gemini-pro-latest"):
    try:
        # Configure the model generation parameters
        generation_config = {
            "temperature": 0.3,
            "top_p": 1,
            "top_k": 1,
            "max_output_tokens": 2048,
        }

        safety_settings = [
            {
                "category": "HARM_CATEGORY_HARASSMENT",
                "threshold": "BLOCK_NONE"
            },
            {
                "category": "HARM_CATEGORY_HATE_SPEECH",
                "threshold": "BLOCK_NONE"
            },
            {
                "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
                "threshold": "BLOCK_NONE"
            },
            {
                "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
                "threshold": "BLOCK_NONE"
            },
        ]

        # Use the full model resource name that is returned by list_models()
        # (examples: 'models/gemini-2.5-pro', 'models/gemini-pro-latest')
        model = genai.GenerativeModel(
            model_name=model_name,
            generation_config=generation_config,
            safety_settings=safety_settings,
        )

        # Combine prompt and question into a single string
        full_prompt = f"{prompt[0]}\n\nUser question: {question}\nGenerate only the SQL query to answer this question:"

        response = model.generate_content(full_prompt, stream=False)
        
        if getattr(response, 'prompt_feedback', None) and getattr(response.prompt_feedback, 'block_reason', None):
            st.error("The request was blocked for safety reasons.")
            return None

        # response.text may include code fences like ```sql ... ``` — strip them
        text = response.text if hasattr(response, 'text') else str(response)
        # remove ```sql or ``` and any surrounding whitespace
        cleaned = re.sub(r'```\s*sql', '```', text, flags=re.IGNORECASE)
        cleaned = cleaned.replace('```', '').strip()
        # also remove any leading/trailing occurrences of the word 'sql'
        cleaned = re.sub(r'^sql\s*[:\-\s]*', '', cleaned, flags=re.IGNORECASE).strip()
        return cleaned
    except Exception as e:
        st.error(f"Error with Gemini API: {str(e)}")
        st.info("Make sure your API key is correct and has access to the Gemini Pro model.")
        return None

## Function to retrieve query from the sql database
def read_sql_query(sql, db):
    conn = sqlite3.connect(db)
    cur = conn.cursor()
    cur.execute(sql)
    rows = cur.fetchall()
    conn.commit()
    conn.close()
    return rows

## Function to retrieve query from cloud databases
def read_cloud_query(sql, cloud_db):
    return cloud_db.execute_query(sql)

##Defining our own Prompt for model
prompt = [
    '''
    You are an expert in converting English questions to SQL query!
    The SQL database has the name STUDENT and has the following columns - NAME,CLASS,
    DEPARTMENT,PRN,AGE & CGPI. \n\nFor example 1- How many entries of records are present ?,
    the sql command something like this - SELECT COUNT(*) FROM STUDENT;
    \nExample 2- Tell me all the students studying in Computer Engineering department?,
    the sql command will something like this SELECT * FROM STUDENT where DEPARTMENT="Computer Engineering"; 
    also the sql code should not have ``` in beginning or end and sql word in output
    

You are an expert system that converts English questions into SQL queries.

Your task is to generate syntactically correct SQL queries based on natural language input.

Rules:
1. Return ONLY the SQL query.
2. Do NOT include ``` or the word SQL.
3. Use correct table and column names from the schema.
4. Use JOIN, GROUP BY, ORDER BY, WHERE when required.
5. Prefer SELECT queries for data retrieval.

--------------------------------------------------
DATABASE SCHEMAS

COLLEGE DB
STUDENT(PRN, NAME, CLASS, DEPARTMENT, AGE, CGPI)
DEPARTMENT(DEPT_ID, DEPT_NAME, HOD_NAME, BUILDING, CONTACT_NO)
FACULTY(FACULTY_ID, NAME, DEPARTMENT, DESIGNATION, EMAIL, PHONE)
COURSE(COURSE_ID, COURSE_NAME, DEPARTMENT, CREDITS, SEMESTER)
ENROLLMENT(ENROLL_ID, STUDENT_PRN, COURSE_ID, GRADE)
ATTENDANCE(ATTEND_ID, STUDENT_PRN, COURSE_ID, DATE, STATUS)
LIBRARY(ISSUE_ID, STUDENT_PRN, BOOK_TITLE, ISSUE_DATE, RETURN_DATE, STATUS)
HOSTEL(ROOM_ID, STUDENT_PRN, HOSTEL_NAME, ROOM_NO, WARDEN_NAME, FEES_PAID)

--------------------------------------------------

ECOMMERCE DB
Customers(customer_id, name, email, phone, address)
Products(product_id, name, category, price, stock)
Orders(order_id, customer_id, order_date, total_amount, status)
OrderItems(item_id, order_id, product_id, quantity, subtotal)
Payments(payment_id, order_id, payment_date, method, amount)

--------------------------------------------------

AGRICULTURE DB
Farmers(farmer_id, name, contact, region, farm_size)
Sensors(sensor_id, type, location, threshold_value, farmer_id)
Readings(reading_id, sensor_id, timestamp, value)
Crops(crop_id, name, season, yield_per_acre, farmer_id)
Alerts(alert_id, sensor_id, alert_message, status)

--------------------------------------------------

BANKING DB
Customers(customer_id, name, email, phone, city)
Accounts(account_id, customer_id, account_type, balance, branch_id)
Transactions(transaction_id, account_id, amount, transaction_type, date)
Loans(loan_id, customer_id, loan_type, amount, status)
Branches(branch_id, branch_name, city, manager)
Cards(card_id, customer_id, card_type, expiry_date)

--------------------------------------------------

TRANSPORT DB
Vehicles(vehicle_id, vehicle_number, type, capacity)
Drivers(driver_id, name, license_no, experience)
Routes(route_id, origin, destination, distance)
Shipments(shipment_id, product_name, weight, warehouse_id)
Deliveries(delivery_id, shipment_id, vehicle_id, driver_id, delivery_date)
Warehouses(warehouse_id, location, capacity)

--------------------------------------------------

SOCIAL MEDIA DB
Users(user_id, username, email, followers)
Posts(post_id, user_id, content, post_date)
Comments(comment_id, post_id, user_id, comment)
Likes(like_id, post_id, user_id)
Followers(follower_id, user_id, follower_user)
Messages(message_id, sender_id, receiver_id, message)

--------------------------------------------------

EXAMPLE PATTERNS

Pattern 1: Simple Selection
Question: Show all students
SQL:
SELECT * FROM STUDENT;

Question: List all products
SQL:
SELECT * FROM Products;

--------------------------------------------------

Pattern 2: Filtering Conditions
Question: Show students with CGPI greater than 8
SQL:
SELECT NAME, CGPI FROM STUDENT WHERE CGPI > 8;

Question: Show products with price greater than 5000
SQL:
SELECT name, price FROM Products WHERE price > 5000;

--------------------------------------------------

Pattern 3: Sorting Results
Question: Show top 5 students with highest CGPI
SQL:
SELECT NAME, CGPI FROM STUDENT
ORDER BY CGPI DESC
LIMIT 5;

--------------------------------------------------

Pattern 4: Aggregation
Question: Count number of students per department
SQL:
SELECT DEPARTMENT, COUNT(*)
FROM STUDENT
GROUP BY DEPARTMENT;

Question: Calculate total revenue for each product
SQL:
SELECT product_id, SUM(subtotal)
FROM OrderItems
GROUP BY product_id;

--------------------------------------------------

Pattern 5: Two Table Join
Question: Show students and the courses they enrolled in
SQL:
SELECT STUDENT.NAME, COURSE.COURSE_NAME
FROM STUDENT
JOIN ENROLLMENT
ON STUDENT.PRN = ENROLLMENT.STUDENT_PRN
JOIN COURSE
ON ENROLLMENT.COURSE_ID = COURSE.COURSE_ID;

--------------------------------------------------

Pattern 6: Three Table Join
Question: Show customer names with ordered products
SQL:
SELECT Customers.name, Products.name
FROM Customers
JOIN Orders
ON Customers.customer_id = Orders.customer_id
JOIN OrderItems
ON Orders.order_id = OrderItems.order_id
JOIN Products
ON OrderItems.product_id = Products.product_id;

--------------------------------------------------

Pattern 7: Banking Queries
Question: Show customers and their account balances
SQL:
SELECT Customers.name, Accounts.balance
FROM Customers
JOIN Accounts
ON Customers.customer_id = Accounts.customer_id;

--------------------------------------------------

Pattern 8: Transport Queries
Question: Show deliveries with driver names
SQL:
SELECT Drivers.name, Deliveries.delivery_date
FROM Drivers
JOIN Deliveries
ON Drivers.driver_id = Deliveries.driver_id;

--------------------------------------------------

Pattern 9: Social Media Queries
Question: Show posts with usernames
SQL:
SELECT Users.username, Posts.content
FROM Users
JOIN Posts
ON Users.user_id = Posts.user_id;

--------------------------------------------------

Pattern 10: Agriculture Queries
Question: Show farmers and crops they grow
SQL:
SELECT Farmers.name, Crops.name
FROM Farmers
JOIN Crops
ON Farmers.farmer_id = Crops.farmer_id;

--------------------------------------------------

Now generate SQL for the following question:



    '''
]


# Initialize conversation history and context memory
if 'conversation_history' not in st.session_state:
    st.session_state.conversation_history = []

# Store last query context for conversational follow-ups
if 'last_sql_query' not in st.session_state:
    st.session_state.last_sql_query = None
if 'last_table' not in st.session_state:
    st.session_state.last_table = None
if 'last_where_clause' not in st.session_state:
    st.session_state.last_where_clause = None
if 'last_columns' not in st.session_state:
    st.session_state.last_columns = None

# ============ CONVERSATIONAL QUERY ENGINE ============
def detect_follow_up(question: str) -> bool:
    """Detect if the question is a follow-up to a previous query."""
    follow_up_keywords = [
        'only', 'also', 'but', 'add', 'filter', 'where', 'with', 
        'from', 'in', 'having', 'except', 'and', 'more', 'less',
        'higher', 'lower', 'above', 'below', 'younger', 'older',
        'additionally', 'furthermore', 'add on'
    ]
    question_lower = question.lower().strip()
    
    # If there's a previous query, check if this is a follow-up
    if st.session_state.last_sql_query:
        # If question is short (likely a follow-up) or contains follow-up keywords
        if len(question.split()) <= 5 or any(keyword in question_lower for keyword in follow_up_keywords):
            return True
    return False

def extract_filter_from_followup(question: str, last_sql: str) -> str:
    """Extract filter conditions from follow-up questions and combine with last query."""
    question_lower = question.lower().strip()
    
    if not last_sql:
        return question
    
    if not detect_follow_up(question):
        return question
    
    # Parse last SQL components
    from_match = re.search(r'FROM\s+(\w+)', last_sql, re.IGNORECASE)
    where_match = re.search(r'WHERE\s+(.+?)(?:\s+GROUP|\s+ORDER|\s+LIMIT|$)', last_sql, re.IGNORECASE | re.DOTALL)
    order_match = re.search(r'ORDER BY\s+(.+?)(?:\s+LIMIT|$)', last_sql, re.IGNORECASE)
    limit_match = re.search(r'LIMIT\s+(\d+)', last_sql, re.IGNORECASE)
    
    from_part = from_match.group(1).strip() if from_match else None
    where_part = where_match.group(1).strip() if where_match else ""
    order_part = order_match.group(1).strip() if order_match else ""
    limit_part = limit_match.group(1).strip() if limit_match else ""
    
    new_where_conditions = []
    if where_part:
        new_where_conditions.append(f"({where_part})")
    
    # Process follow-up patterns
    if 'only' in question_lower:
        if 'csbs' in question_lower or 'computer science' in question_lower:
            new_where_conditions.append("DEPARTMENT='CSBS'")
        elif 'it' in question_lower or 'information technology' in question_lower:
            new_where_conditions.append("DEPARTMENT='IT'")
        elif 'mechanical' in question_lower or 'mech' in question_lower:
            new_where_conditions.append("DEPARTMENT='Mechanical Engineering'")
        elif 'electrical' in question_lower or 'eee' in question_lower:
            new_where_conditions.append("DEPARTMENT='Electrical Engineering'")
        elif 'civil' in question_lower:
            new_where_conditions.append("DEPARTMENT='Civil Engineering'")
        elif 'electronics' in question_lower or 'e&tc' in question_lower:
            new_where_conditions.append("DEPARTMENT='E&TC'")
        
        if 'above' in question_lower or 'higher' in question_lower:
            cgpi_match = re.search(r'(\d+\.?\d*)', question)
            if cgpi_match:
                new_where_conditions.append(f"CGPI > {cgpi_match.group(1)}")
        elif 'below' in question_lower or 'lower' in question_lower:
            cgpi_match = re.search(r'(\d+\.?\d*)', question)
            if cgpi_match:
                new_where_conditions.append(f"CGPI < {cgpi_match.group(1)}")
        
        if 'younger' in question_lower:
            age_match = re.search(r'(\d+)', question)
            if age_match:
                new_where_conditions.append(f"AGE < {age_match.group(1)}")
        elif 'older' in question_lower:
            age_match = re.search(r'(\d+)', question)
            if age_match:
                new_where_conditions.append(f"AGE > {age_match.group(1)}")
    
    if from_part and new_where_conditions:
        base = f"Show * from {from_part} where {' AND '.join(new_where_conditions)}"
        if order_part:
            base += f" order by {order_part}"
        if limit_part:
            base += f" limit {limit_part}"
        return base
    
    return question

# Function to generate data summary using Gemini
def generate_data_summary(df, question, sql_query):
    """Generate a natural language summary of query results."""
    if df.empty:
        return "No data was returned from this query."

    try:
        # Prepare data sample for context
        sample_data = df.head(5).to_string()
        data_shape = df.shape

        summary_prompt = f"""
        Based on the following SQL query and results, provide a concise natural language summary:

        Question: {question}
        SQL Query: {sql_query}
        Data Shape: {data_shape[0]} rows, {data_shape[1]} columns
        Sample Data:
        {sample_data}

        Provide a brief summary (2-3 sentences) explaining what the data shows.
        """

        model = genai.GenerativeModel(
            model_name="models/gemini-pro-latest",
            generation_config={"temperature": 0.3, "max_output_tokens": 150}
        )

        response = model.generate_content(summary_prompt)
        return response.text.strip() if hasattr(response, 'text') else "Summary generation failed."

    except Exception as e:
        return f"Could not generate summary: {str(e)}"

# Function to generate auto charts for numeric data
def generate_auto_charts(df):
    """Generate simple charts for numeric columns in the DataFrame."""
    charts = []
    numeric_cols = df.select_dtypes(include=[np.number]).columns

    if len(numeric_cols) == 0:
        return charts

    # Bar chart for single numeric column
    if len(numeric_cols) == 1:
        col = numeric_cols[0]
        if len(df) <= 20:  # Only for small datasets
            fig = df.plot.bar(x=df.index, y=col).get_figure()
            charts.append(("Bar Chart", fig))

    # Line chart for time-series like data (assuming index can be used)
    elif len(numeric_cols) >= 2 and len(df) > 5:
        fig = df[numeric_cols[:2]].plot.line().get_figure()
        charts.append(("Line Chart", fig))

    return charts

# ============ ENHANCED AI DATA INSIGHTS ============
def generate_ai_insights(df: pd.DataFrame, question: str, sql_query: str) -> dict:
    """Generate comprehensive AI-powered insights from query results."""
    insights = {}
    
    if df.empty:
        insights['summary'] = "No data returned"
        return insights
    
    # Basic statistics
    insights['total_records'] = len(df)
    insights['total_columns'] = len(df.columns)
    insights['columns'] = list(df.columns)
    
    # Numeric column insights
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    if len(numeric_cols) > 0:
        insights['numeric_stats'] = {}
        for col in numeric_cols:
            insights['numeric_stats'][col] = {
                'min': float(df[col].min()),
                'max': float(df[col].max()),
                'mean': float(df[col].mean()),
                'median': float(df[col].median())
            }
    
    # Categorical column insights
    cat_cols = df.select_dtypes(include=['object', 'category']).columns
    if len(cat_cols) > 0:
        insights['categorical_stats'] = {}
        for col in cat_cols:
            value_counts = df[col].value_counts()
            insights['categorical_stats'][col] = {
                'unique_count': int(df[col].nunique()),
                'most_common': str(value_counts.index[0]) if len(value_counts) > 0 else None
            }
    
    # Generate AI-powered summary
    try:
        insight_prompt = f"""
        Analyze this database query result and provide 3-5 key insights:
        
        Question asked: {question}
        SQL: {sql_query}
        
        Data summary:
        - Total records: {len(df)}
        - Columns: {list(df.columns)}
        
        Provide insights as bullet points. Focus on patterns, trends, and notable findings.
        """
        
        model = genai.GenerativeModel(
            model_name="models/gemini-pro-latest",
            generation_config={"temperature": 0.3, "max_output_tokens": 200}
        )
        
        response = model.generate_content(insight_prompt)
        insights['ai_insights'] = response.text.strip() if hasattr(response, 'text') else ""
    except Exception:
        insights['ai_insights'] = ""
    
    return insights

def display_ai_insights_panel(insights: dict):
    """Display the AI insights in an attractive panel."""
    if not insights:
        return
    
    with st.expander("🤖 AI Data Insights", expanded=True):
        # Overview metrics
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("📊 Total Records", insights.get('total_records', 0))
        with col2:
            st.metric("📋 Total Columns", insights.get('total_columns', 0))
        with col3:
            if 'numeric_stats' in insights:
                st.metric("🔢 Numeric Fields", len(insights['numeric_stats']))
        
        # Numeric statistics
        if 'numeric_stats' in insights:
            st.markdown("### 📈 Numeric Column Statistics")
            for col, stats in insights['numeric_stats'].items():
                c1, c2, c3, c4 = st.columns(4)
                with c1:
                    st.metric(f"Min ({col})", f"{stats['min']:.2f}")
                with c2:
                    st.metric(f"Max ({col})", f"{stats['max']:.2f}")
                with c3:
                    st.metric(f"Avg ({col})", f"{stats['mean']:.2f}")
                with c4:
                    st.metric(f"Median ({col})", f"{stats['median']:.2f}")
        
        # Categorical statistics
        if 'categorical_stats' in insights:
            st.markdown("### 📝 Categorical Column Insights")
            for col, stats in insights['categorical_stats'].items():
                st.markdown(f"**{col}:** {stats['unique_count']} unique values")
                if stats['most_common']:
                    st.markdown(f"   Most common: `{stats['most_common']}`")
        
        # AI-powered insights
        if 'ai_insights' in insights and insights['ai_insights']:
            st.markdown("### 💡 AI-Powered Insights")
            st.markdown(insights['ai_insights'])

# Function to add to conversation history
def add_to_conversation(question, sql, summary, df_shape=None):
    """Add an interaction to the conversation history."""
    interaction = {
        'timestamp': datetime.now().isoformat(),
        'question': question,
        'sql': sql,
        'summary': summary,
        'data_shape': df_shape
    }
    st.session_state.conversation_history.append(interaction)
    # Keep only last 10 interactions
    if len(st.session_state.conversation_history) > 10:
        st.session_state.conversation_history = st.session_state.conversation_history[-10:]

# Function to get conversation context for prompts
def get_conversation_context():
    """Get recent conversation context for better query generation."""
    if not st.session_state.conversation_history:
        return ""

    recent = st.session_state.conversation_history[-3:]  # Last 3 interactions
    context = "\nRecent conversation:\n"
    for i, interaction in enumerate(recent):
        context += f"{i+1}. Q: {interaction['question']}\n   A: {interaction['summary']}\n"
    return context

# Streamlit App
st.set_page_config(page_title="QueryTalk", page_icon="🤖")

# AI Gradient Header
st.markdown("""
<div class="ai-header">
  <h1>QueryTalk <span>Excellant DB Manager..!!</span></h1>
</div>
""", unsafe_allow_html=True)

# ============ AUTHENTICATION GATE ============
# If user is not authenticated, show login/registration page
if not is_authenticated():
    # Show authentication page
    from auth_pages import login_page, signup_page, show_toast
    
    # Initialize session state for auth
    if 'show_signup' not in st.session_state:
        st.session_state.show_signup = False
    if 'show_forgot_password' not in st.session_state:
        st.session_state.show_forgot_password = False
    
    if st.session_state.show_signup:
        signup_page()
    else:
        login_page()
    
    # Stop execution here - don't show main app
    st.stop()

# User is authenticated - show main app with user info in sidebar
# ============ SETUP DATABASE TYPE ============
db_type = "SQLite"  # Default for authenticated users
available_dbs = get_available_databases()

# ============ USER INFO IN SIDEBAR ============
st.sidebar.markdown("---")
st.sidebar.markdown("### 👤 User Account")

user_email = get_current_user_email()
user_role = get_current_user_role()
user_id = get_current_user_id()

# Get user details
user = User.get_by_id(user_id) if user_id else None

st.sidebar.markdown(f"**Email:** {user_email}")
st.sidebar.markdown(f"**Role:** {user_role.title() if user_role else 'User'}")

if user and user.name:
    st.sidebar.markdown(f"**Name:** {user.name}")

# ============ ENHANCED FEATURES ============

# 🌙 Dark Mode Toggle
st.sidebar.markdown("### 🌓 Appearance")
dark_mode = st.sidebar.toggle("Dark Mode", value=st.session_state.dark_mode)
if dark_mode != st.session_state.dark_mode:
    st.session_state.dark_mode = dark_mode
    if dark_mode:
        st.markdown(get_dark_mode_css(), unsafe_allow_html=True)
    else:
        st.markdown(get_light_mode_css(), unsafe_allow_html=True)

# 🔌 Connection Tester
st.sidebar.markdown("### 🔌 Database Status")
if db_type == "SQLite" and 'selected_db' in st.session_state:
    conn_success, conn_msg = test_database_connection(st.session_state.selected_db)
    if conn_success:
        st.sidebar.success(conn_msg)
    else:
        st.sidebar.error(conn_msg)

# 📋 Database Schema Viewer
if db_type == "SQLite" and 'selected_db' in st.session_state:
    render_schema_viewer(st.session_state.selected_db)

# 📊 User Profile Stats
st.sidebar.markdown("### 📊 Your Stats")
if user:
    # Get user query count
    user_history = []
    try:
        from user_models import UserQueryHistory
        user_history = UserQueryHistory.get_user_history(user_id, limit=1000)
    except:
        pass
    
    st.sidebar.metric("Queries Executed", len(user_history))
    if user.last_login:
        st.sidebar.markdown(f"**Last Login:** {user.last_login.split('T')[0]}")

# Logout button
if st.sidebar.button("🚪 Logout", use_container_width=True):
    logout()
    show_toast("Logged out successfully!", "info")
    st.rerun()

st.sidebar.markdown("---")

# Display conversation history
if st.session_state.conversation_history:
    st.subheader("💬 Conversation History")
    for i, interaction in enumerate(reversed(st.session_state.conversation_history[-5:])):  # Show last 5
        with st.expander(f"Q{i+1}: {interaction['question'][:50]}...", expanded=False):
            st.write(f"**Question:** {interaction['question']}")
            st.code(interaction['sql'], language="sql")
            st.write(f"**Summary:** {interaction['summary']}")
            if interaction['data_shape']:
                st.write(f"**Data:** {interaction['data_shape'][0]} rows × {interaction['data_shape'][1]} columns")

    st.markdown("---")

# Database type selection
st.sidebar.header("Database Configuration")
db_type = st.sidebar.selectbox(
    "Database Type",
    ["SQLite", "PostgreSQL", "MySQL"],
    key="db_type_selector"
)

# SQLite databases
available_dbs = get_available_databases()

# Cloud database configuration
if db_type != "SQLite":
    st.sidebar.subheader(f"{db_type} Connection")
    host = st.sidebar.text_input("Host", value="localhost")
    port = st.sidebar.number_input("Port", value=5432 if db_type == "PostgreSQL" else 3306, min_value=1, max_value=65535)
    database = st.sidebar.text_input("Database Name")
    user = st.sidebar.text_input("Username")
    password = st.sidebar.text_input("Password", type="password")

    # Test connection
    if st.sidebar.button("Test Connection"):
        try:
            cloud_db = CloudDatabaseManager(db_type.lower(), host, port, database, user, password)
            if cloud_db.test_connection():
                st.sidebar.success("✅ Connection successful!")
                # Store connection in session state
                st.session_state.cloud_db = cloud_db
                st.session_state.db_type = db_type
                # Get tables
                tables = cloud_db.get_tables()
                st.session_state.cloud_tables = tables
                st.sidebar.info(f"Found {len(tables)} tables: {', '.join(tables[:5])}{'...' if len(tables) > 5 else ''}")
            else:
                st.sidebar.error("❌ Connection failed!")
        except Exception as e:
            st.sidebar.error(f"❌ Connection error: {str(e)}")

# SQLite database selection
if db_type == "SQLite":
    if not available_dbs:
        st.error("No SQLite databases found in the current directory.")
        st.stop()

    # Session state for database selection
    if 'selected_db' not in st.session_state:
        st.session_state.selected_db = available_dbs[0]
        # Initialize table schema for the first database
        st.session_state.table_schema = get_table_schema(available_dbs[0])
        st.session_state.selected_table = list(st.session_state.table_schema.keys())[0] if st.session_state.table_schema else None
    elif 'table_schema' not in st.session_state:
        st.session_state.table_schema = get_table_schema(st.session_state.selected_db)
        st.session_state.selected_table = list(st.session_state.table_schema.keys())[0] if st.session_state.table_schema else None

    # Sidebar: database and table selection
    st.sidebar.header("Database Selection")
    selected_db = st.sidebar.selectbox(
        "Select Database",
        available_dbs,
        key="db_selector"
    )

    # Update selected database and get available tables
    if selected_db != st.session_state.selected_db:
        st.session_state.selected_db = selected_db
        st.session_state.table_schema = get_table_schema(selected_db)
        if st.session_state.table_schema:
            st.session_state.selected_table = list(st.session_state.table_schema.keys())[0]
        else:
            st.session_state.selected_table = None

    # Table selection if database has tables
    if st.session_state.table_schema:
        selected_table = st.sidebar.selectbox(
            "Select Table",
            list(st.session_state.table_schema.keys()),
            key="table_selector"
        )
        if selected_table != st.session_state.selected_table:
            st.session_state.selected_table = selected_table

# Cloud database table selection
elif 'cloud_db' in st.session_state and 'cloud_tables' in st.session_state:
    cloud_tables = st.session_state.cloud_tables
    if cloud_tables:
        selected_table = st.sidebar.selectbox(
            "Select Table",
            cloud_tables,
            key="cloud_table_selector"
        )
        st.session_state.selected_table = selected_table
        # Get schema for selected table
        schema = st.session_state.cloud_db.get_table_schema(selected_table)
        st.session_state.table_schema = {selected_table: list(schema.items())}
    else:
        st.sidebar.warning("No tables found in the database.")
        st.session_state.selected_table = None

# Model selection
st.sidebar.header("Model Options")
model_choice = st.sidebar.selectbox(
    "Model/Mode",
    ("Auto (Gemini if available, else fallback)", "Gemini: models/gemini-pro-latest", "Gemini: models/gemini-2.5-pro", "Fallback only"),
)
fallback_only = model_choice == "Fallback only" or st.sidebar.checkbox("Use offline fallback only", value=True)

# Force fallback mode to avoid API limits
fallback_only = True

# Show API key status
if not api_key and not fallback_only:
    st.sidebar.error("⚠️ GOOGLE_API_KEY is not set in the .env file (required for Gemini)")
    st.sidebar.info("Switch to 'Fallback only' to use the offline parser")
    # we don't stop here; the UI will handle selecting fallback-only mode

question = st.text_input("Input your question:", key="question_input")

# ============ QUERY SUGGESTIONS ============
if st.session_state.selected_table and st.session_state.table_schema:
    suggestions = get_query_suggestions(
        st.session_state.selected_table,
        st.session_state.table_schema.get(st.session_state.selected_table, [])
    )
    
    if suggestions:
        st.markdown("**💡 Try asking:**")
        cols = st.columns(len(suggestions))
        for idx, suggestion in enumerate(suggestions):
            if cols[idx].button(f"💬 {suggestion}", key=f"suggestion_{idx}"):
                # 1. Store the suggestion in a temporary state variable
                st.session_state.pending_question = suggestion
                # 2. Trigger a rerun to refresh the app
                st.rerun()

# 3. Define the text_input widget with the 'value' coming from our temp state
# We use st.session_state.get() to check if a pending question exists
st.text_input(
    "Ask a question", 
    key="question_input", 
    value=st.session_state.pop("pending_question", "") 
)

submit = st.button("Submit to get expected Data")

st.markdown("---")


# If submit is clicked (text input only)
if submit and question:
    if not st.session_state.selected_table:
        st.error("Please select a table first.")
        st.stop()

    # Generate prompt based on selected table schema
    table_prompt = [generate_schema_prompt(
        st.session_state.selected_table,
        st.session_state.table_schema[st.session_state.selected_table]
    )]

    # Add conversation context to the prompt for better follow-ups
    context = get_conversation_context()
    if context:
        table_prompt[0] += context

    final_question = question
    
    # ============ CONVERSATIONAL QUERY HANDLING ============
    # Check if this is a follow-up question and enhance it with context
    if detect_follow_up(question) and st.session_state.last_sql_query:
        with st.expander("💬 Conversational Mode: Follow-up Detected", expanded=True):
            st.info(f"🔍 Original question: {question}")
            st.info(f"📋 Previous query context detected")
            
            # Enhance the question with previous context
            enhanced_question = extract_filter_from_followup(question, st.session_state.last_sql_query)
            if enhanced_question != question:
                st.success(f"✨ Enhanced question: {enhanced_question}")
                final_question = enhanced_question
    
    with st.spinner("Generating SQL query..."):
        # determine model behavior
        model_used = None
        response = None
        if fallback_only:
            response = None
            model_used = 'fallback'
        else:
            if model_choice.startswith('Gemini:'):
                model_name = model_choice.split(':', 1)[1].strip()
                response = get_gemini_response(final_question, table_prompt, model_name=model_name)
                model_used = model_name if response else None
            else:
                # Auto: try default Gemini model
                response = get_gemini_response(final_question, table_prompt)
                model_used = 'models/gemini-pro-latest' if response else None

        if response:
            st.subheader("Generated SQL Query:")
            st.code(response, language="sql")
            # save history (question + generated sql) - only for SQLite
            if db_type == "SQLite":
                try:
                    save_history(st.session_state.selected_db, final_question, response, model=model_used)
                except Exception:
                    # non-fatal if history save fails
                    pass

            try:
                with st.spinner("Executing query..."):
                    if db_type == "SQLite":
                        data = read_sql_query(response, st.session_state.selected_db)
                    else:
                        data = read_cloud_query(response, st.session_state.cloud_db)
                    st.subheader("Query Results:")
                    if data:
                        # Create DataFrame for display and export
                        df = pd.DataFrame(data)
                        # If we can get column names from the table schema, use them
                        if st.session_state.table_schema and st.session_state.selected_table:
                            columns = [col[0] for col in st.session_state.table_schema[st.session_state.selected_table]]
                            if len(columns) == len(df.columns):
                                df.columns = columns

                        # Display data as a table
                        st.dataframe(df)

                        # Generate and display data summary
                        summary = generate_data_summary(df, final_question, response)
                        if summary:
                            st.subheader("📝 Data Summary:")
                            st.write(summary)

                        # Generate and display auto charts
                        charts = generate_auto_charts(df)
                        if charts:
                            st.subheader("📊 Auto-Generated Charts:")
                            for chart_title, fig in charts:
                                st.markdown(f"**{chart_title}:**")
                                st.pyplot(fig)
                                plt.close(fig)  # Clean up memory

                        # Add to conversation history
                        add_to_conversation(final_question, response, summary, df.shape)
                        
                        # Store last SQL query for conversational follow-ups
                        st.session_state.last_sql_query = response

                        # Generate and display AI Insights
                        insights = generate_ai_insights(df, final_question, response)
                        if insights:
                            display_ai_insights_panel(insights)

                        # Export buttons
                        col1, col2 = st.columns(2)
                        csv = df.to_csv(index=False).encode('utf-8')
                        col1.download_button(
                            "Download CSV",
                            csv,
                            "query_results.csv",
                            "text/csv",
                            key='download-csv'
                        )

                        excel = df.to_excel(index=False, engine='openpyxl')
                        col2.download_button(
                            "Download Excel",
                            excel,
                            "query_results.xlsx",
                            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            key='download-xlsx'
                        )
                    else:
                        st.info("No results found for this query.")
            except Exception as e:
                st.error(f"Error executing query: {str(e)}")
        else:
            # Try deterministic fallback (no external API) — always free
            columns_dict = {col[0]: col[1] for col in st.session_state.table_schema[st.session_state.selected_table]}
            fallback_sql = parse_question_to_sql(final_question, st.session_state.selected_table, columns_dict)
            if fallback_sql:
                st.info("Using deterministic fallback SQL (no external API)")
                st.code(fallback_sql, language="sql")
                try:
                    if db_type == "SQLite":
                        rows = read_sql_query(fallback_sql, st.session_state.selected_db)
                    else:
                        rows = read_cloud_query(fallback_sql, st.session_state.cloud_db)
                    st.subheader("Query Results:")
                    if rows:
                        # Create DataFrame for display and export
                        df = pd.DataFrame(rows)
                        # Try to use column names if available
                        if st.session_state.table_schema and st.session_state.selected_table:
                            columns = [col[0] for col in st.session_state.table_schema[st.session_state.selected_table]]
                            if len(columns) == len(df.columns):
                                df.columns = columns

                        # Display data as a table
                        st.dataframe(df)

                        # Generate and display data summary
                        summary = generate_data_summary(df, final_question, fallback_sql)
                        if summary:
                            st.subheader("📝 Data Summary:")
                            st.write(summary)

                        # Generate and display auto charts
                        charts = generate_auto_charts(df)
                        if charts:
                            st.subheader("📊 Auto-Generated Charts:")
                            for chart_title, fig in charts:
                                st.markdown(f"**{chart_title}:**")
                                st.pyplot(fig)
                                plt.close(fig)  # Clean up memory

                        # Add to conversation history
                        add_to_conversation(final_question, fallback_sql, summary, df.shape)

                        # Export buttons
                        col1, col2 = st.columns(2)
                        csv = df.to_csv(index=False).encode('utf-8')
                        col1.download_button(
                            "Download CSV",
                            csv,
                            "query_results.csv",
                            "text/csv",
                            key='download-csv-fallback'
                        )

                        excel = df.to_excel(index=False, engine='openpyxl')
                        col2.download_button(
                            "Download Excel",
                            excel,
                            "query_results.xlsx",
                            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            key='download-xlsx-fallback'
                        )
                    else:
                        st.info("No results found for this query.")
                except Exception as e:
                    st.error(f"Error executing fallback query: {str(e)}")
            # save fallback to history if used - only for SQLite
            if fallback_sql and db_type == "SQLite":
                try:
                    save_history(st.session_state.selected_db, final_question, fallback_sql, model='fallback')
                except Exception:
                    pass
            else:
                st.error(
                    "Could not generate a SQL query from your question and the Gemini API failed."
                )
elif submit:
    st.warning("Please enter a question first.")


# ----------------- History UI (sidebar) -----------------
if db_type == "SQLite":
    st.sidebar.header("Query history")
    history = get_history(st.session_state.selected_db)
    if not history:
        st.sidebar.info("No history yet")
    else:
        for row in history:
            row_id, q, s, created_at, model, db_name, table_name = row

            # Format title with all available information
            title_parts = [
                created_at,
                q[:50] + "..." if len(q) > 50 else q
            ]
            
            subtitle_parts = []
            if model:
                subtitle_parts.append(f"Model: {model}")
            if db_name:
                subtitle_parts.append(f"DB: {db_name}")
            if table_name:
                subtitle_parts.append(f"Table: {table_name}")

            with st.sidebar.expander(title_parts[0], expanded=False):
                st.write(title_parts[1])
                if subtitle_parts:
                    st.write(" | ".join(subtitle_parts))
                st.code(s, language="sql")
                col1, col2 = st.sidebar.columns([1, 1])
                # Delete button must have unique key
                if col1.button("Delete", key=f"del_{row_id}"):
                    delete_history(st.session_state.selected_db, row_id)
                    st.rerun()
                # Reuse query button
                if col2.button("Reuse", key=f"reuse_{row_id}"):
                    st.session_state.question_input = q
                    st.experimental_rerun()




# ----------------- Data Analytics view only -----------------
st.markdown("---")
st.subheader("📊 Data Analytics")

# Analytics for different database types
if db_type == "SQLite" and 'selected_db' in st.session_state:
    db_path = st.session_state.selected_db
    dbm = DatabaseManager(db_path)

    # General analytics for selected table
    if st.session_state.selected_table:
        st.markdown(f"### Analytics for table: `{st.session_state.selected_table}`")

        if st.button("Generate General Analytics", key="general_analytics"):
            with st.spinner("Generating analytics..."):
                analytics = dbm.get_general_analytics(st.session_state.selected_table)
                if analytics:
                    # Display total records
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Total Records", analytics.get('total_records', 0))

                    # Display numeric statistics
                    st.markdown("#### 📈 Numeric Column Statistics")
                    numeric_stats = {k: v for k, v in analytics.items() if k.endswith('_avg') or k.endswith('_min') or k.endswith('_max')}
                    if numeric_stats:
                        stats_df = pd.DataFrame.from_dict(numeric_stats, orient='index', columns=['Value'])
                        stats_df.index = [idx.replace('_', ' ').title() for idx in stats_df.index]
                        st.dataframe(stats_df)
                    else:
                        st.info("No numeric columns found.")

                    # Display text column distributions
                    st.markdown("#### 📝 Text Column Distributions")
                    text_distributions = {k: v for k, v in analytics.items() if k.endswith('_distinct')}
                    if text_distributions:
                        for col, data in text_distributions.items():
                            col_name = col.replace('_distinct', '')
                            st.markdown(f"**Top values in `{col_name}`:**")
                            dist_df = pd.DataFrame(data)
                            st.dataframe(dist_df.head(10))
                    else:
                        st.info("No text columns found.")

                    # Generate and display charts
                    st.markdown("#### 📊 Visual Analytics")

                    # Get data for charts
                    try:
                        # Get sample data from the table for visualization
                        dbm = DatabaseManager(db_path)
                        sample_data = dbm.get_sample_data(st.session_state.selected_table, limit=1000)  # Get up to 1000 rows for charts
                        if sample_data:
                            df_sample = pd.DataFrame(sample_data)

                            # Set column names if available
                            if st.session_state.table_schema and st.session_state.selected_table:
                                columns = [col[0] for col in st.session_state.table_schema[st.session_state.selected_table]]
                                if len(columns) == len(df_sample.columns):
                                    df_sample.columns = columns

                            # Bar charts for numeric columns
                            numeric_cols = df_sample.select_dtypes(include=[np.number]).columns
                            if len(numeric_cols) > 0:
                                st.markdown("**Bar Charts for Numeric Columns:**")
                                for col in numeric_cols[:3]:  # Limit to first 3 numeric columns
                                    if len(df_sample) <= 50:  # Only for reasonable dataset sizes
                                        fig, ax = plt.subplots(figsize=(8, 4))
                                        df_sample[col].value_counts().head(10).plot(kind='bar', ax=ax)
                                        ax.set_title(f'Distribution of {col}')
                                        ax.set_xlabel(col)
                                        ax.set_ylabel('Count')
                                        plt.xticks(rotation=45)
                                        st.pyplot(fig)
                                        plt.close(fig)

                            # Pie charts for categorical columns
                            categorical_cols = df_sample.select_dtypes(include=['object', 'category']).columns
                            if len(categorical_cols) > 0:
                                st.markdown("**Pie Charts for Categorical Columns:**")
                                for col in categorical_cols[:3]:  # Limit to first 3 categorical columns
                                    value_counts = df_sample[col].value_counts().head(10)  # Top 10 values
                                    if len(value_counts) > 1:  # Need at least 2 categories for pie chart
                                        fig, ax = plt.subplots(figsize=(6, 6))
                                        ax.pie(value_counts.values, labels=value_counts.index, autopct='%1.1f%%', startangle=90)
                                        ax.set_title(f'Distribution of {col}')
                                        ax.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle
                                        st.pyplot(fig)
                                        plt.close(fig)
                    except Exception as e:
                        st.warning(f"Could not generate charts: {str(e)}")

                else:
                    st.error("Failed to generate analytics.")

elif db_type != "SQLite" and 'cloud_db' in st.session_state and st.session_state.selected_table:
    cloud_db = st.session_state.cloud_db

    st.markdown(f"### Analytics for table: `{st.session_state.selected_table}`")

    if st.button("Generate General Analytics", key="cloud_general_analytics"):
        with st.spinner("Generating analytics..."):
            analytics = cloud_db.get_general_analytics(st.session_state.selected_table)
            if analytics:
                # Display total records
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Records", analytics.get('total_records', 0))

                # Display numeric statistics
                st.markdown("#### 📈 Numeric Column Statistics")
                numeric_stats = {k: v for k, v in analytics.items() if k.endswith('_avg') or k.endswith('_min') or k.endswith('_max')}
                if numeric_stats:
                    stats_df = pd.DataFrame.from_dict(numeric_stats, orient='index', columns=['Value'])
                    stats_df.index = [idx.replace('_', ' ').title() for idx in stats_df.index]
                    st.dataframe(stats_df)
                else:
                    st.info("No numeric columns found.")

                # Display text column distributions
                st.markdown("#### 📝 Text Column Distributions")
                text_distributions = {k: v for k, v in analytics.items() if k.endswith('_distinct')}
                if text_distributions:
                    for col, data in text_distributions.items():
                        col_name = col.replace('_distinct', '')
                        st.markdown(f"**Top values in `{col_name}`:**")
                        dist_df = pd.DataFrame(data)
                        st.dataframe(dist_df.head(10))
                else:
                    st.info("No text columns found.")
            else:
                st.error("Failed to generate analytics.")

else:
    st.info("Select a database and table to enable data analytics.")
