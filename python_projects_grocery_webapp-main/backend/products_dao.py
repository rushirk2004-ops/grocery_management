from sql_connection import get_sql_connection

def get_all_products(connection):
    cursor = connection.cursor()
    query = ("select products.product_id, products.name, products.uom_id, products.price_per_unit, uom.uom_name from products inner join uom on products.uom_id=uom.uom_id")
    cursor.execute(query)
    response = []
    for (product_id, name, uom_id, price_per_unit, uom_name) in cursor:
        response.append({
            'product_id': product_id,
            'name': name,
            'uom_id': uom_id,
            'price_per_unit': price_per_unit,
            'uom_name': uom_name
        })
    return response

def insert_new_product(connection, product):
    cursor = connection.cursor()
    query = ("INSERT INTO products "
             "(name, uom_id, price_per_unit)"
             "VALUES (%s, %s, %s)")
    data = (product['product_name'], product['uom_id'], product['price_per_unit'])

    cursor.execute(query, data)
    connection.commit()

    return cursor.lastrowid
def update_product(connection, product):
    cursor = connection.cursor()
    
    # Define the SQL query for updating product details
    query = ("UPDATE products "
             "SET name = %s, uom_id = %s, price_per_unit = %s "
             "WHERE product_id = %s")
    
    # Extract the product details from the provided dictionary
    data = (product['product_name'], product['uom_id'], product['price_per_unit'], product['product_id'])
    
    # Execute the query
    cursor.execute(query, data)
    
    # Commit the changes
    connection.commit()
    
    # Check if any rows were affected (updated)
    if cursor.rowcount > 0:
        return True  # Indicating the product was updated
    else:
        return False  # No product found with the given ID


# Example usage

    
    # Example of updating product with ID 1 to a new name and price
    


if __name__ == '__main__':
    connection = get_sql_connection()
    # print(get_all_products(connection))
    # print(insert_new_product(connection, {
    #     'product_name': 'potatoes',
    #     'uom_id': '1',
    #     'price_per_unit': 10
    # }))
    product_to_update = {
    'product_id': 6,            # The ID of the product to update
    'product_name': 'batata',
    'uom_id': 2,                # Updated UOM ID
    'price_per_unit': 15.50     # Updated price
    }

    updated = update_product(connection, product_to_update)
    if updated:
        print("Product updated successfully!")
    else:
        print("Product not found or no changes made.")

   
    