from flask import Flask, request, jsonify
from sql_connection import get_sql_connection
import mysql.connector
import json
import os
import qrcode
import products_dao
import orders_dao
import uom_dao
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

connection = get_sql_connection()

@app.route('/getUOM', methods=['GET'])
def get_uom():
    response = uom_dao.get_uoms(connection)
    response = jsonify(response)
    response.headers.add('Access-Control-Allow-Origin', '*')
    return response

@app.route('/getProducts', methods=['GET'])
def get_products():
    response = products_dao.get_all_products(connection)
    response = jsonify(response)
    response.headers.add('Access-Control-Allow-Origin', '*')
    return response

@app.route('/insertProduct', methods=['POST'])
def insert_product():
    request_payload = json.loads(request.form['data'])
    product_id = products_dao.insert_new_product(connection, request_payload)
    response = jsonify({
        'product_id': product_id
    })
    response.headers.add('Access-Control-Allow-Origin', '*')
    return response

@app.route('/getAllOrders', methods=['GET'])
def get_all_orders():
    response = orders_dao.get_all_orders(connection)
    response = jsonify(response)
    response.headers.add('Access-Control-Allow-Origin', '*')
    return response

@app.route('/insertOrder', methods=['POST'])
def insert_order():
    request_payload = json.loads(request.form['data'])
    order_id = orders_dao.insert_order(connection, request_payload)
    response = jsonify({
        'order_id': order_id
    })
    response.headers.add('Access-Control-Allow-Origin', '*')
    return response

@app.route('/deleteProduct', methods=['POST'])
def delete_product():
    return_id = products_dao.delete_product(connection, request.form['product_id'])
    response = jsonify({
        'product_id': return_id
    })
    response.headers.add('Access-Control-Allow-Origin', '*')
    return response
# Function to generate QR code for payment
import os

import base64
from io import BytesIO
import qrcode
from flask import Flask, jsonify, send_file
from PIL import Image



def generate_qr(order_id, total):
    # Generate QR code based on the order_id and total
    data = f"Order ID: {order_id}, Total: ₹{total}"
    qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_L, box_size=10, border=4)
    qr.add_data(data)
    qr.make(fit=True)

    # Create a QR code image
    img = qr.make_image(fill='black', back_color='white')

    # Save image to a BytesIO object to encode as Base64
    buffered = BytesIO()
    img.save(buffered, format="PNG")
    qr_base64 = base64.b64encode(buffered.getvalue()).decode("utf-8")

    return qr_base64  # Return the Base64 string

@app.route('/getOrderDetails', methods=['GET'])
def get_order_details():
    order_id = request.args.get('order_id')

    if not order_id:
        return jsonify({"error": "Missing order_id parameter"}), 400

    total = orders_dao.get_order_total(order_id)

    if total is not None:
        qr_base64 = generate_qr(order_id, total)

        response = {
            "order_id": order_id,
            "total": total,
            "qr_code_data": qr_base64  # Send Base64-encoded QR code
        }
        return jsonify(response)
    else:
        return jsonify({"error": "Order not found"}), 404

# Allow static file serving for QR codes
@app.route('/static/<path:filename>')
def serve_static(filename):
    return app.send_static_file(filename)

import razorpay
from flask import Flask, jsonify, request

# Initialize Flask app and Razorpay client with your API keys

razorpay_client = razorpay.Client(auth=("rzp_test_XXXXXXXXXXXX", "xxxxxxxxxxxxxxxxxxxx"))  # Replace with your Razorpay credentials

@app.route('/create_payment_order', methods=['POST'])
def create_payment_order():
    order_id = request.json.get('order_id')  # Get order ID from request
    amount = request.json.get('amount')  # Get amount from request

    # Check if the order ID and amount are present
    if not order_id or not amount:
        return jsonify({"error": "Order ID and amount are required"}), 400

    # Example: Check if order ID corresponds to a special customer or offer
    if order_id == "special_order_id":  # Replace with actual condition
        amount = 100  # Set a custom amount for special conditions

    try:
        # Create a Razorpay order
        payment_order = razorpay_client.order.create({
            'amount': amount * 100,  # Amount in paise (1 INR = 100 paise)
            'currency': 'INR',
            'payment_capture': '1'  # Auto-capture payment
        })

        return jsonify({
            'order_id': payment_order['id'],  # Order ID from Razorpay
            'amount': amount,  # The amount to be paid
            'currency': 'INR'
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/update_product', methods=['POST'])
def update_product_route():
    try:
        product_data = request.get_json()

        if not all(k in product_data for k in ('product_id', 'product_name', 'uom_id', 'price_per_unit')):
            return jsonify({'status': 'error', 'message': 'Missing product data fields'}), 400

        updated = products_dao.update_product(connection, product_data)

        if updated:
            return jsonify({'status': 'success', 'message': 'Product updated successfully'})
        else:
            return jsonify({'status': 'error', 'message': 'Product not found or no changes made'}), 404

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

if __name__ == "__main__":
    print("Starting Python Flask Server For Grocery Store Management System")
    app.run(port=5000)

