from flask import Flask, request, jsonify
from sql_connection import get_sql_connection
import mysql.connector
import json
import os
import base64
from io import BytesIO
import qrcode
from PIL import Image
import products_dao
import orders_dao
import uom_dao
from flask_cors import CORS
import razorpay

app = Flask(__name__)
CORS(app)

razorpay_client = razorpay.Client(auth=(
    os.environ.get('RAZORPAY_KEY', 'rzp_test_XXXXXXXXXXXX'),
    os.environ.get('RAZORPAY_SECRET', 'xxxxxxxxxxxxxxxxxxxx')
))

def get_connection():
    return get_sql_connection()

@app.route('/getUOM', methods=['GET'])
def get_uom():
    response = uom_dao.get_uoms(get_connection())
    return jsonify(response)

@app.route('/getProducts', methods=['GET'])
def get_products():
    response = products_dao.get_all_products(get_connection())
    return jsonify(response)

@app.route('/insertProduct', methods=['POST'])
def insert_product():
    request_payload = json.loads(request.form['data'])
    product_id = products_dao.insert_new_product(get_connection(), request_payload)
    return jsonify({'product_id': product_id})

@app.route('/getAllOrders', methods=['GET'])
def get_all_orders():
    response = orders_dao.get_all_orders(get_connection())
    return jsonify(response)

@app.route('/insertOrder', methods=['POST'])
def insert_order():
    request_payload = json.loads(request.form['data'])
    order_id = orders_dao.insert_order(get_connection(), request_payload)
    return jsonify({'order_id': order_id})

@app.route('/deleteProduct', methods=['POST'])
def delete_product():
    return_id = products_dao.delete_product(get_connection(), request.form['product_id'])
    return jsonify({'product_id': return_id})

@app.route('/update_product', methods=['POST'])
def update_product_route():
    try:
        product_data = request.get_json()
        if not all(k in product_data for k in ('product_id', 'product_name', 'uom_id', 'price_per_unit')):
            return jsonify({'status': 'error', 'message': 'Missing product data fields'}), 400
        updated = products_dao.update_product(get_connection(), product_data)
        if updated:
            return jsonify({'status': 'success', 'message': 'Product updated successfully'})
        else:
            return jsonify({'status': 'error', 'message': 'Product not found'}), 404
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

def generate_qr(order_id, total):
    data = f"Order ID: {order_id}, Total: {total}"
    qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_L, box_size=10, border=4)
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill='black', back_color='white')
    buffered = BytesIO()
    img.save(buffered, format="PNG")
    return base64.b64encode(buffered.getvalue()).decode("utf-8")

@app.route('/getOrderDetails', methods=['GET'])
def get_order_details():
    order_id = request.args.get('order_id')
    if not order_id:
        return jsonify({"error": "Missing order_id parameter"}), 400
    total = orders_dao.get_order_total(order_id)
    if total is not None:
        return jsonify({"order_id": order_id, "total": total, "qr_code_data": generate_qr(order_id, total)})
    return jsonify({"error": "Order not found"}), 404

@app.route('/create_payment_order', methods=['POST'])
def create_payment_order():
    order_id = request.json.get('order_id')
    amount = request.json.get('amount')
    if not order_id or not amount:
        return jsonify({"error": "Order ID and amount are required"}), 400
    try:
        payment_order = razorpay_client.order.create({
            'amount': amount * 100,
            'currency': 'INR',
            'payment_capture': '1'
        })
        return jsonify({'order_id': payment_order['id'], 'amount': amount, 'currency': 'INR'})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    print("Starting Python Flask Server For Grocery Store Management System")
    app.run(port=5000)
