import sqlite3
import random
from datetime import datetime, timedelta

def populate_agriculture_db():
    conn = sqlite3.connect('agriculture.db')
    cursor = conn.cursor()

    # Populate Sensors
    sensors_data = [
        (1, 'Temperature', 'Field A', 25.0, 1),
        (2, 'Humidity', 'Field A', 60.0, 1),
        (3, 'Soil Moisture', 'Field B', 30.0, 2),
        (4, 'Temperature', 'Field B', 22.0, 2),
        (5, 'Humidity', 'Field C', 65.0, 3),
        (6, 'Soil Moisture', 'Field C', 35.0, 3),
        (7, 'Temperature', 'Field D', 28.0, 4),
        (8, 'Humidity', 'Field D', 55.0, 4),
        (9, 'Soil Moisture', 'Field E', 40.0, 5),
        (10, 'Temperature', 'Field E', 26.0, 5)
    ]
    cursor.executemany('INSERT OR IGNORE INTO Sensors VALUES (?, ?, ?, ?, ?)', sensors_data)

    # Populate Readings
    readings_data = []
    for i in range(1, 51):  # 50 readings
        sensor_id = random.randint(1, 10)
        timestamp = datetime.now() - timedelta(days=random.randint(0, 30))
        value = round(random.uniform(15, 45), 2)  # Random sensor values
        readings_data.append((i, sensor_id, timestamp.strftime('%Y-%m-%d %H:%M:%S'), value))
    cursor.executemany('INSERT OR IGNORE INTO Readings VALUES (?, ?, ?, ?)', readings_data)

    # Populate Crops
    crops_data = [
        (1, 'Wheat', 'Winter', 45.5, 1),
        (2, 'Rice', 'Summer', 60.0, 1),
        (3, 'Corn', 'Spring', 80.0, 2),
        (4, 'Soybean', 'Summer', 35.0, 2),
        (5, 'Cotton', 'Spring', 25.0, 3),
        (6, 'Sugarcane', 'Year-round', 120.0, 3),
        (7, 'Potatoes', 'Spring', 200.0, 4),
        (8, 'Tomatoes', 'Summer', 150.0, 4),
        (9, 'Barley', 'Winter', 40.0, 5),
        (10, 'Oats', 'Spring', 38.0, 5)
    ]
    cursor.executemany('INSERT OR IGNORE INTO Crops VALUES (?, ?, ?, ?, ?)', crops_data)

    # Populate Alerts
    alerts_data = [
        (1, 1, 'Temperature above threshold', 'Active'),
        (2, 3, 'Soil moisture below threshold', 'Resolved'),
        (3, 5, 'Humidity above threshold', 'Active'),
        (4, 7, 'Temperature spike detected', 'Resolved'),
        (5, 9, 'Soil moisture critical', 'Active')
    ]
    cursor.executemany('INSERT OR IGNORE INTO Alerts VALUES (?, ?, ?, ?)', alerts_data)

    conn.commit()
    conn.close()
    print("Agriculture database populated successfully!")

def populate_ecommerce_db():
    conn = sqlite3.connect('ecommerce.db')
    cursor = conn.cursor()

    # Populate Orders
    orders_data = [
        (1, 1, '2024-01-15', 150.00, 'Completed'),
        (2, 2, '2024-01-16', 200.50, 'Processing'),
        (3, 3, '2024-01-17', 75.25, 'Shipped'),
        (4, 1, '2024-01-18', 300.00, 'Completed'),
        (5, 4, '2024-01-19', 125.75, 'Processing'),
        (6, 5, '2024-01-20', 450.00, 'Shipped'),
        (7, 2, '2024-01-21', 89.99, 'Completed'),
        (8, 3, '2024-01-22', 275.50, 'Processing')
    ]
    cursor.executemany('INSERT OR IGNORE INTO Orders VALUES (?, ?, ?, ?, ?)', orders_data)

    # Populate OrderItems
    order_items_data = [
        (1, 1, 1, 2, 100.00),
        (2, 1, 3, 1, 50.00),
        (3, 2, 2, 3, 150.00),
        (4, 2, 4, 1, 50.50),
        (5, 3, 5, 1, 75.25),
        (6, 4, 1, 1, 50.00),
        (7, 4, 2, 2, 100.00),
        (8, 4, 3, 1, 50.00),
        (9, 4, 4, 2, 100.00),
        (10, 5, 5, 1, 75.00),
        (11, 5, 1, 1, 50.75),
        (12, 6, 2, 5, 250.00),
        (13, 6, 3, 2, 100.00),
        (14, 6, 4, 2, 100.00),
        (15, 7, 1, 1, 50.00),
        (16, 7, 5, 1, 39.99),
        (17, 8, 3, 3, 150.00),
        (18, 8, 2, 1, 50.00),
        (19, 8, 4, 1, 75.50)
    ]
    cursor.executemany('INSERT OR IGNORE INTO OrderItems VALUES (?, ?, ?, ?, ?)', order_items_data)

    # Populate Payments
    payments_data = [
        (1, 1, '2024-01-15', 'Credit Card', 150.00),
        (2, 2, '2024-01-16', 'PayPal', 200.50),
        (3, 3, '2024-01-17', 'Debit Card', 75.25),
        (4, 4, '2024-01-18', 'Credit Card', 300.00),
        (5, 5, '2024-01-19', 'Bank Transfer', 125.75),
        (6, 6, '2024-01-20', 'Credit Card', 450.00),
        (7, 7, '2024-01-21', 'PayPal', 89.99),
        (8, 8, '2024-01-22', 'Debit Card', 275.50)
    ]
    cursor.executemany('INSERT OR IGNORE INTO Payments VALUES (?, ?, ?, ?, ?)', payments_data)

    conn.commit()
    conn.close()
    print("Ecommerce database populated successfully!")

if __name__ == "__main__":
    populate_agriculture_db()
    populate_ecommerce_db()
