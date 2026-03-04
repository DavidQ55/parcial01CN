from flask import Blueprint, request, jsonify, session
from db.db import db
from orders.models.order_model import Order, OrderItem
import requests

order_controller = Blueprint('order_controller', __name__)

# =========================
# GET ALL ORDERS
# =========================
@order_controller.route('/api/orders', methods=['GET'])
def get_all_orders():
    orders = Order.query.order_by(Order.date.desc()).all()
    result = []

    for order in orders:
        items = OrderItem.query.filter_by(order_id=order.id).all()
        products = []

        for item in items:
            # Consultar microProducts para obtener el nombre
            response = requests.get(f"http://localhost:5003/api/products/{item.product_id}")
            if response.status_code == 200:
                product_info = response.json()
                product_name = product_info['name']
            else:
                product_name = f"Producto {item.product_id}"


            products.append({
                'product_id': item.product_id,
                'product_name': product_name,
                'quantity': item.quantity,
                'price': item.price
            })

        result.append({
            'id': order.id,
            'user_name': order.user_name,
            'user_email': order.user_email,
            'date': order.date,
            'total': order.total,
            'products': products
        })
    return jsonify(result), 200

# =========================
# CREATE ORDER
# =========================
@order_controller.route('/api/orders', methods=['POST'])
def create_order():
    try:
        # Obtener datos enviados desde el frontend
        data = request.get_json(force=True)

        # Tomar usuario desde el JSON, no de la sesión
        user_data = data.get('user')
        if not user_data or not user_data.get('name') or not user_data.get('email'):
            return jsonify({'message': 'Información de usuario inválida'}), 400

        user_name = user_data['name']
        user_email = user_data['email']

        # Tomar productos enviados desde el frontend
        products = data.get('products')
        if not products or not isinstance(products, list):
            return jsonify({'message': 'Falta o es inválida la información de los productos'}), 400

        total = 0
        order_items_data = []

        for item in products:
            product_id = item.get('product_id')
            quantity_requested = int(item.get('quantity'))

            # Consultar microProducts
            response = requests.get(f"http://localhost:5003/api/products/{product_id}")
            if response.status_code == 404:
                return jsonify({'message': f'Producto {product_id} no existe'}), 404

            product_data = response.json()
            available_quantity = product_data['quantity']
            price = product_data['price']

            if available_quantity < quantity_requested:
                return jsonify({'message': f'Inventario insuficiente para producto {product_id}'}), 409

            total += price * quantity_requested
            new_quantity = available_quantity - quantity_requested

            # Actualizar inventario en microProducts
            requests.put(
                f"http://localhost:5003/api/products/{product_id}",
                json={
                    "name": product_data['name'],
                    "price": price,
                    "quantity": new_quantity
                }
            )

            order_items_data.append({
                "product_id": product_id,
                "quantity": quantity_requested,
                "price": price
            })

        # Crear orden en microOrders
        new_order = Order(
            user_name=user_name,
            user_email=user_email,
            total=total
        )
        db.session.add(new_order)
        db.session.commit()

        # Crear items de la orden
        for item in order_items_data:
            order_item = OrderItem(
                order_id=new_order.id,
                product_id=item['product_id'],
                quantity=item['quantity'],
                price=item['price']
            )
            db.session.add(order_item)

        db.session.commit()

        return jsonify({'message': 'Orden creada exitosamente'}), 201

    except Exception as e:
        return jsonify({'message': 'Error interno', 'error': str(e)}), 500
