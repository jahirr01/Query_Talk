import sqlite3

# Connect to College database
college_conn = sqlite3.connect("college.db")
college_cursor = college_conn.cursor()

# Create tables for College database
college_cursor.execute("""
CREATE TABLE IF NOT EXISTS QUERY_HISTORY(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    question TEXT,
    sql TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    model TEXT,
    database_name TEXT,
    table_name TEXT
);""")

college_cursor.execute("""
CREATE TABLE IF NOT EXISTS STUDENT(
    PRN INT PRIMARY KEY,
    NAME VARCHAR(50),
    CLASS VARCHAR(25),
    DEPARTMENT VARCHAR(50),
    AGE INT,
    CGPI FLOAT
);""")

college_cursor.execute("""
CREATE TABLE IF NOT EXISTS DEPARTMENT(
    DEPT_ID INTEGER PRIMARY KEY AUTOINCREMENT,
    DEPT_NAME VARCHAR(60),
    HOD_NAME VARCHAR(50),
    BUILDING VARCHAR(40),
    CONTACT_NO VARCHAR(15)
);""")

college_cursor.execute("""
CREATE TABLE IF NOT EXISTS FACULTY(
    FACULTY_ID INTEGER PRIMARY KEY AUTOINCREMENT,
    NAME VARCHAR(50),
    DEPARTMENT VARCHAR(50),
    DESIGNATION VARCHAR(50),
    EMAIL VARCHAR(80),
    PHONE VARCHAR(15)
);""")

college_cursor.execute("""
CREATE TABLE IF NOT EXISTS COURSE(
    COURSE_ID INTEGER PRIMARY KEY AUTOINCREMENT,
    COURSE_NAME VARCHAR(80),
    DEPARTMENT VARCHAR(50),
    CREDITS INT,
    SEMESTER INT
);""")

college_cursor.execute("""
CREATE TABLE IF NOT EXISTS ENROLLMENT(
    ENROLL_ID INTEGER PRIMARY KEY AUTOINCREMENT,
    STUDENT_PRN INT,
    COURSE_ID INT,
    GRADE CHAR(2),
    FOREIGN KEY (STUDENT_PRN) REFERENCES STUDENT(PRN),
    FOREIGN KEY (COURSE_ID) REFERENCES COURSE(COURSE_ID)
);""")

college_cursor.execute("""
CREATE TABLE IF NOT EXISTS ATTENDANCE(
    ATTEND_ID INTEGER PRIMARY KEY AUTOINCREMENT,
    STUDENT_PRN INT,
    COURSE_ID INT,
    DATE DATE,
    STATUS VARCHAR(10),
    FOREIGN KEY (STUDENT_PRN) REFERENCES STUDENT(PRN),
    FOREIGN KEY (COURSE_ID) REFERENCES COURSE(COURSE_ID)
);""")

college_cursor.execute("""
CREATE TABLE IF NOT EXISTS LIBRARY(
    ISSUE_ID INTEGER PRIMARY KEY AUTOINCREMENT,
    STUDENT_PRN INT,
    BOOK_TITLE VARCHAR(100),
    ISSUE_DATE DATE,
    RETURN_DATE DATE,
    STATUS VARCHAR(20),
    FOREIGN KEY (STUDENT_PRN) REFERENCES STUDENT(PRN)
);""")

college_cursor.execute("""
CREATE TABLE IF NOT EXISTS HOSTEL(
    ROOM_ID INTEGER PRIMARY KEY AUTOINCREMENT,
    STUDENT_PRN INT,
    HOSTEL_NAME VARCHAR(50),
    ROOM_NO VARCHAR(10),
    WARDEN_NAME VARCHAR(50),
    FEES_PAID BOOLEAN,
    FOREIGN KEY (STUDENT_PRN) REFERENCES STUDENT(PRN)
);""")

# Insert College database data
student_records = [
    (2223000877, 'Vishal Khodave', 'Final Year', 'CSBS', 22, 7.0),
    (2223000878, 'Aarav Patil', 'Final Year', 'Computer Engineering', 22, 9.5),
    (2223000879, 'Sneha Sharma', 'Third Year', 'Information Technology', 21, 8.7),
    (2223000880, 'Rohan Deshmukh', 'Second Year', 'Mechanical Engineering', 20, 8.0),
    (2223000881, 'Priya Nair', 'Final Year', 'Electronics and Telecommunication', 22, 9.2),
    (2223000882, 'Karan Singh', 'First Year', 'Civil Engineering', 19, 5.7),
    (2223000883, 'Neha Gupta', 'Third Year', 'Artificial Intelligence and Data Science', 21, 7.6),
    (2223000884, 'Aditya Joshi', 'Second Year', 'CSBS', 20, 8.5),
    (2223000885, 'Pooja Iyer', 'Final Year', 'Electrical Engineering', 22, 7.8),
    (2223000886, 'Rahul Mehta', 'Third Year', 'Electronics and Telecommunication', 21, 6.9),
    (2223000887, 'Ishita Reddy', 'First Year', 'Biomedical Engineering', 19, 9.8)
]

department_records = [
    ('Computer Engineering', 'Dr. Meena Deshmukh', 'Block A', '9876543210'),
    ('Information Technology', 'Dr. Rajesh Patil', 'Block B', '9888776655'),
    ('Mechanical Engineering', 'Dr. Arvind Rao', 'Block C', '9777700000'),
    ('Civil Engineering', 'Dr. Leena Sharma', 'Block D', '9666600000'),
    ('Electrical Engineering', 'Dr. Suresh Iyer', 'Block E', '9555500000'),
    ('Electronics and Telecommunication', 'Dr. Kavita Jain', 'Block F', '9444400000'),
    ('Artificial Intelligence and Data Science', 'Dr. Anjali Nair', 'Block G', '9333300000'),
    ('Biomedical Engineering', 'Dr. Rohit Reddy', 'Block H', '9222200000'),
    ('CSBS', 'Dr. Pooja Mehta', 'Block I', '9111100000')
]

faculty_records = [
    ('Dr. Meena Deshmukh', 'Computer Engineering', 'Professor', 'meena@college.edu', '9876500001'),
    ('Prof. Rakesh Patil', 'Information Technology', 'Assistant Professor', 'rakesh@college.edu', '9876500002'),
    ('Dr. Arvind Rao', 'Mechanical Engineering', 'Professor', 'arvind@college.edu', '9876500003'),
    ('Prof. Leena Sharma', 'Civil Engineering', 'Associate Professor', 'leena@college.edu', '9876500004'),
    ('Dr. Suresh Iyer', 'Electrical Engineering', 'Professor', 'suresh@college.edu', '9876500005'),
    ('Prof. Kavita Jain', 'Electronics and Telecommunication', 'Assistant Professor', 'kavita@college.edu', '9876500006'),
    ('Dr. Anjali Nair', 'AI and Data Science', 'Professor', 'anjali@college.edu', '9876500007'),
    ('Prof. Rohit Reddy', 'Biomedical Engineering', 'Assistant Professor', 'rohit@college.edu', '9876500008'),
    ('Dr. Pooja Mehta', 'CSBS', 'Professor', 'pooja@college.edu', '9876500009')
]

course_records = [
    ('Data Structures', 'Computer Engineering', 4, 3),
    ('Database Management Systems', 'Information Technology', 4, 4),
    ('Thermodynamics', 'Mechanical Engineering', 3, 3),
    ('Surveying', 'Civil Engineering', 3, 4),
    ('Circuit Analysis', 'Electrical Engineering', 4, 3),
    ('Digital Communication', 'Electronics and Telecommunication', 3, 4),
    ('Machine Learning', 'AI and Data Science', 4, 5),
    ('Biomedical Instrumentation', 'Biomedical Engineering', 4, 6),
    ('Business Analytics', 'CSBS', 4, 6),
    ('Operating Systems', 'Computer Engineering', 4, 5)
]

college_cursor.executemany('INSERT INTO STUDENT VALUES (?,?,?,?,?,?)', student_records)
college_cursor.executemany('INSERT INTO DEPARTMENT (DEPT_NAME, HOD_NAME, BUILDING, CONTACT_NO) VALUES (?,?,?,?)', department_records)
college_cursor.executemany('INSERT INTO FACULTY (NAME, DEPARTMENT, DESIGNATION, EMAIL, PHONE) VALUES (?,?,?,?,?)', faculty_records)
college_cursor.executemany('INSERT INTO COURSE (COURSE_NAME, DEPARTMENT, CREDITS, SEMESTER) VALUES (?,?,?,?)', course_records)

college_conn.commit()
college_conn.close()

# Connect to E-commerce database
ecommerce_conn = sqlite3.connect("ecommerce.db")
ecommerce_cursor = ecommerce_conn.cursor()

# Create E-commerce tables
ecommerce_cursor.execute("""
CREATE TABLE IF NOT EXISTS QUERY_HISTORY(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    question TEXT,
    sql TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    model TEXT,
    database_name TEXT,
    table_name TEXT
);""")

ecommerce_cursor.execute("""
CREATE TABLE IF NOT EXISTS Customers (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100),
    email VARCHAR(100) UNIQUE,
    phone VARCHAR(15),
    address VARCHAR(255)
);""")

ecommerce_cursor.execute("""
CREATE TABLE IF NOT EXISTS Products (
    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100),
    category VARCHAR(50),
    price DECIMAL(10,2),
    stock INT
);""")

ecommerce_cursor.execute("""
CREATE TABLE IF NOT EXISTS Orders (
    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INT,
    order_date DATE,
    total_amount DECIMAL(10,2),
    status VARCHAR(20),
    FOREIGN KEY (customer_id) REFERENCES Customers(customer_id)
);""")

ecommerce_cursor.execute("""
CREATE TABLE IF NOT EXISTS OrderItems (
    item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INT,
    product_id INT,
    quantity INT,
    subtotal DECIMAL(10,2),
    FOREIGN KEY (order_id) REFERENCES Orders(order_id),
    FOREIGN KEY (product_id) REFERENCES Products(product_id)
);""")

ecommerce_cursor.execute("""
CREATE TABLE IF NOT EXISTS Payments (
    payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INT,
    payment_date DATE,
    method VARCHAR(30),
    amount DECIMAL(10,2),
    FOREIGN KEY (order_id) REFERENCES Orders(order_id)
);""")

# Insert E-commerce data
customers = [
    ('Amit Sharma', 'amit@gmail.com', '9876543210', 'Delhi'),
    ('Priya Patel', 'priya@gmail.com', '9988776655', 'Ahmedabad'),
    ('Vikram Singh', 'vikram@gmail.com', '9090909090', 'Jaipur'),
    ('Riya Mehta', 'riya@gmail.com', '9911223344', 'Mumbai'),
    ('Karan Verma', 'karan@gmail.com', '9822001188', 'Pune')
]

products = [
    ('Laptop HP 15s', 'Electronics', 58999, 12),
    ('iPhone 14', 'Mobiles', 79999, 8),
    ('Bluetooth Speaker', 'Electronics', 2999, 40),
    ('Nike Shoes', 'Footwear', 4999, 25),
    ('Levi Jeans', 'Clothing', 2499, 50)
]

ecommerce_cursor.executemany('INSERT INTO Customers (name, email, phone, address) VALUES (?,?,?,?)', customers)
ecommerce_cursor.executemany('INSERT INTO Products (name, category, price, stock) VALUES (?,?,?,?)', products)

ecommerce_conn.commit()
ecommerce_conn.close()

# Connect to Agriculture database
agriculture_conn = sqlite3.connect("agriculture.db")
agriculture_cursor = agriculture_conn.cursor()

# Create Agriculture tables
agriculture_cursor.execute("""
CREATE TABLE IF NOT EXISTS QUERY_HISTORY(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    question TEXT,
    sql TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    model TEXT,
    database_name TEXT,
    table_name TEXT
);""")

agriculture_cursor.execute("""
CREATE TABLE IF NOT EXISTS Farmers (
    farmer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100),
    contact VARCHAR(15),
    region VARCHAR(50),
    farm_size DECIMAL(5,2)
);""")

agriculture_cursor.execute("""
CREATE TABLE IF NOT EXISTS Sensors (
    sensor_id INTEGER PRIMARY KEY AUTOINCREMENT,
    type VARCHAR(50),
    location VARCHAR(50),
    threshold_value DECIMAL(5,2),
    farmer_id INT,
    FOREIGN KEY (farmer_id) REFERENCES Farmers(farmer_id)
);""")

agriculture_cursor.execute("""
CREATE TABLE IF NOT EXISTS Readings (
    reading_id INTEGER PRIMARY KEY AUTOINCREMENT,
    sensor_id INT,
    timestamp DATETIME,
    value DECIMAL(5,2),
    FOREIGN KEY (sensor_id) REFERENCES Sensors(sensor_id)
);""")

agriculture_cursor.execute("""
CREATE TABLE IF NOT EXISTS Crops (
    crop_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(50),
    season VARCHAR(20),
    yield_per_acre DECIMAL(6,2),
    farmer_id INT,
    FOREIGN KEY (farmer_id) REFERENCES Farmers(farmer_id)
);""")

agriculture_cursor.execute("""
CREATE TABLE IF NOT EXISTS Alerts (
    alert_id INTEGER PRIMARY KEY AUTOINCREMENT,
    sensor_id INT,
    alert_message VARCHAR(255),
    status VARCHAR(20),
    FOREIGN KEY (sensor_id) REFERENCES Sensors(sensor_id)
);""")

# Insert Agriculture sample data
farmers = [
    ('Ramesh Kumar', '9876543210', 'Maharashtra', 5.5),
    ('Suresh Patel', '9988776655', 'Gujarat', 3.2),
    ('Mahesh Singh', '9090909090', 'Punjab', 7.8),
    ('Rajesh Yadav', '9911223344', 'Uttar Pradesh', 4.2),
    ('Dinesh Sharma', '9822001188', 'Haryana', 6.1)
]

agriculture_cursor.executemany('INSERT INTO Farmers (name, contact, region, farm_size) VALUES (?,?,?,?)', farmers)

agriculture_conn.commit()
agriculture_conn.close()

print("Database setup completed successfully!")
