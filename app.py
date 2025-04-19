from flask import Flask, request, jsonify, render_template
import mysql.connector

app = Flask(__name__, template_folder='templates')  # Define the templates folder

# MySQL Database Configuration (XAMPP)
DB_CONFIG = {
    'host': '127.0.0.1',
    'user': 'root',
    'password': '', # XAMPP default password is empty
    'database': 'arlingtonorganicmarket'
}

def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)

# Home Route
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/vendors')
def vendor():
    return render_template('vendor.html')

@app.route('/stores/<int:store_id>/products')
def product_management(store_id):
    return render_template('product.html', store_id=store_id)

@app.route('/stores')
def show_stores():
    stores = get_all_stores()
    return render_template('store.html', stores=stores)

# Create Product
@app.route('/products', methods=['POST'])
def add_product():
    data = request.json
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO item (iId, Iname, Sprice, Category) VALUES (%s, %s, %s, %s)",
                   (data['id'], data['name'], data['price'], data['category']))
    cursor.execute("INSERT INTO store_item (sId, iId, Scount) VALUES (%s, %s, %s)",
                   (data['sid'], data['id'], data['quantity']))
    cursor.execute("INSERT INTO vendor_item (vId, iId) VALUES (%s, %s)",
                   (data['vid'], data['id']))
    conn.commit()
    conn.close()

    return jsonify({'message': 'Product added successfully'}), 201

# Read Products
@app.route('/stores/<int:store_id>/products/view')
def get_all_products(store_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT item.iId, Iname, Sprice, Scount, Category FROM item JOIN store_item ON item.iId = store_item.iId WHERE sId = %s",
                   (store_id,))

    products = cursor.fetchall()
    conn.close()

    product_list = [
        {'id': row[0], 'name': row[1], 'price': row[2], 'quantity': row[3], 'category': row[4]}
        for row in products
    ]

    return jsonify(product_list)

@app.route('/stores/<int:store_id>/products/view/<int:id>')
def get_product(store_id, id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT Iname, Sprice, Scount, Category FROM item JOIN store_item ON item.iId = store_item.iId WHERE sId = %s AND item.iId = %s",
                   (store_id, id,))

    product = cursor.fetchall()
    conn.close()

    return jsonify(product)

# Update Product
@app.route('/stores/<int:store_id>/products/view/<int:id>', methods=['PUT'])
def update_product(store_id, id):
    data = request.json
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM store_item WHERE sId = %s AND iId = %s", (store_id, id))
    result = cursor.fetchone()
    if not result:
        conn.close()
        return jsonify({'error': 'This product does not belong to the selected store'}), 403

    cursor.execute("UPDATE item SET Iname=%s, Sprice=%s, Category=%s WHERE iId=%s",
                   (data['name'], data['price'], data['category'], id))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Product updated successfully'})

@app.route('/vendors', methods=['POST'])
def add_vendor():
    data = request.json
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO vendor (vId, Vname, Street, City, StateAb, Zipcode) VALUES (%s, %s, %s, %s, %s, %s)",
                   (data['vid'], data['vname'], data['street'], data['city'],data['stateAB'],data['zipcode']))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Vendor added successfully'}), 201

def get_all_stores():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT Sid, Sname FROM store")
    rows = cursor.fetchall()

    stores = [{'id': row[0], 'name': row[1]} for row in rows]

    conn.close()
    return stores

if __name__ == '__main__':
    app.run(debug=True)