import mysql.connector
import os

cn = mysql.connector.connect(
    host=os.environ.get('DB_HOST', 'localhost'),
    port=int(os.environ.get('DB_PORT', 3306)),
    user=os.environ.get('DB_USER', 'root'),
    password=os.environ.get('DB_PASSWORD', ''),
    database=os.environ.get('DB_NAME', 'defaultdb'),
    ssl_disabled=False
)

cur = cn.cursor()

cur.execute('''CREATE TABLE IF NOT EXISTS uom (
    uom_id INT AUTO_INCREMENT PRIMARY KEY,
    uom_name VARCHAR(50) NOT NULL
)''')

cur.execute('''CREATE TABLE IF NOT EXISTS products (
    product_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    uom_id INT,
    price_per_unit DOUBLE,
    FOREIGN KEY (uom_id) REFERENCES uom(uom_id)
)''')

cur.execute('''CREATE TABLE IF NOT EXISTS orders (
    order_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_name VARCHAR(100) NOT NULL,
    total DOUBLE,
    datetime DATETIME
)''')

cur.execute('''CREATE TABLE IF NOT EXISTS order_details (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT,
    product_id INT,
    quantity DOUBLE,
    total_price DOUBLE,
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
)''')

cur.execute("INSERT INTO uom (uom_name) VALUES ('kg'), ('litre'), ('piece')")

cn.commit()
cur.close()
cn.close()
print("Tables created successfully!")
