from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from werkzeug.security import generate_password_hash

from config import Config
from models import db, User
from api import api_bp

app = Flask(__name__)
app.config.from_object(Config)

CORS(app)

db.init_app(app)
jwt = JWTManager(app)

# Register API Blueprint
app.register_blueprint(api_bp, url_prefix="/api")


# Create tables and seed default admin user
with app.app_context():
    db.create_all()
    # Check if the admin user exists
    admin_user = User.query.filter_by(role="admin").first()
    if not admin_user:
        hashed_password = generate_password_hash("admin123")
        admin = User(
            name="Admin",
            email="admin123@gmail.com",
            password_hash=hashed_password,
            phone="999999999",
            role="admin",
            status="Active"
        )
        db.session.add(admin)
        db.session.commit()
        print("Default admin user created.")

@app.route("/get_data")
def get_data():
    data = {
        "name": "John Doe", 
        "age": 30,
        "city": "New York"
    }
    return jsonify(data)

if __name__ == "__main__":
    app.run(debug=True)