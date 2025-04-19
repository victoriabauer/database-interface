from flask import Flask, request, jsonify, render_template
import mysql.connector

app = Flask(__name__, template_folder='templates')  # Define the templates folder

# MySQL Database Configuration (XAMPP)
DB_CONFIG = {
    'host': '127.0.0.1',
    'user': 'root',
    'password': '', # XAMPP default password is empty
    'database': 'arlingtonorganicmarket',
    'port': 3306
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

@app.route('/customers')
def customer():
    return render_template('customer.html')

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
def get_products(store_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT item.iId, Iname, Sprice, Scount FROM item JOIN store_item ON item.iId = store_item.iId WHERE sId = %s",
                   (store_id,))

    products = cursor.fetchall()
    conn.close()

    product_list = [
        {'id':row[0],'name': row[1], 'price': row[2], 'quantity': row[3]}
        for row in products
    ]

    return jsonify(product_list)

# Update Product
@app.route('/products/<int:id>', methods=['PUT'])
def update_product(id):
    data = request.json
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE products SET name=%s, price=%s, quantity=%s WHERE id=%s",
                   (data['name'], data['price'], data['quantity'], id))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Product updated successfully'})

# Delete Product
@app.route('/products/<int:id>', methods=['DELETE'])
def delete_product(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM vendor_item WHERE iId=%s", (id,))
    cursor.execute("DELETE FROM order_item WHERE iId=%s", (id,))
    cursor.execute("DELETE FROM store_item WHERE iId=%s", (id,))
    cursor.execute("DELETE FROM oldprice WHERE iId=%s", (id,))
    cursor.execute("DELETE FROM item WHERE iId=%s", (id,))
    #Looks for the vendor, Deletes it only if no rows exist in vendor_item that reference its vId
    cursor.execute("DELETE FROM vendor WHERE vId=%s AND NOT EXISTS (SELECT 1 FROM vendor_item WHERE vendor_item.vId = vendor.vId)", (id,))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Product deleted successfully'})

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
@app.route('/customers', methods=['POST'])
def filter_customers():
    mn = request.json.get("min")
    mx = request.json.get("max")

    if mn not in (None, ""):
        mn = int(mn)
    else:
        mn = None

    if mx not in (None, ""):
            mx = int(mx)
    else:
        mx = None

    conn = get_db_connection()
    cursor = conn.cursor()

    if mn is not None and mx is not None:
        cursor.execute("SELECT Cname, LoyaltyScore FROM toployalcustomers WHERE LoyaltyScore BETWEEN %s and %s",(mn,mx))
    else:
        cursor.execute("SELECT Cname, LoyaltyScore FROM toployalcustomers")


    rows = cursor.fetchall()
    customers = [{'name': row[0], 'loyaltyscore': row[1]} for row in rows]
    conn.close()
    return jsonify(customers)


if __name__ == '__main__':
    app.run(debug=True)