from flask import Flask
from config import Config
from db.db import db
from flask_cors import CORS
from orders.controllers.order_controller import order_controller

app = Flask(__name__)
app.config.from_object(Config)

CORS(app, supports_credentials=True)

db.init_app(app)

app.register_blueprint(order_controller)
