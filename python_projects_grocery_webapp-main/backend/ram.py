import mysql.connector
from flask import Flask, request, jsonify, session, send_from_directory
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
import json
import qrcode
import os
from sql_connection import get_sql_connection

import products_dao
import orders_dao
import uom_dao

app = Flask(__name__)
CORS(app)  # Allows frontend to call API
app.secret_key = "your_secret_key"  # Change this for security

# ✅ Database Connection
def get_db_connection():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="rrK2004@",  # Change this to your MySQL password
            database="user_auth"
        )
        return conn
    except mysql.connector.Error as err:
        print(f"❌ Database Connection Error: {err}")
        return None

# ✅ Ensure 'users' table exists
def create_users_table():
    db = get_db_connection()
    if not db:
        print("❌ Failed to connect to MySQL. Table creation skipped.")
        return
    cursor = db.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL,
            email VARCHAR(100) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL
        )
    """)
    db.commit()
    db.close()

create_users_table()  # Ensure table exists

# ✅ Signup API
@app.route("/signup", methods=["POST"])
def signup():
    data = request.json
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")

    if not (username and email and password):
        return jsonify({"error": "All fields are required"}), 400

    db = get_db_connection()
    cursor = db.cursor()
    
    cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
    if cursor.fetchone():
        return jsonify({"error": "User already exists"}), 400
    
    password_hash = generate_password_hash(password)
    cursor.execute("INSERT INTO users (username, email, password_hash) VALUES (%s, %s, %s)", 
                   (username, email, password_hash))
    db.commit()
    db.close()

    return jsonify({"message": "User registered successfully"}), 201

# ✅ Login API
@app.route("/login", methods=["POST"])
def login():
    data = request.json
    email = data.get("email")
    password = data.get("password")

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
    user = cursor.fetchone()
    db.close()

    if not user or not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "Invalid email or password"}), 401

    session["user_id"] = user["id"]
    return jsonify({"message": "Login successful", "user": user["username"]}), 200

# ✅ Logout API
@app.route("/logout", methods=["POST"])
def logout():
    session.pop("user_id", None)
    return jsonify({"message": "Logged out successfully"}), 200

# ✅ Grocery Store Management APIs


if __name__ == "__main__":
    print("Starting Flask Server For Integrated System")
    app.run(port=5001, debug=True)
