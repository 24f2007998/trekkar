from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, unset_jwt_cookies
from werkzeug.security import check_password_hash
from models import User

# Main API Blueprint
api_bp = Blueprint('api', __name__)

# Import role-specific blueprints
from trekker_api import trekker_bp
from staff_api import staff_bp
from admin_api import admin_bp

# Register child blueprints (routes inside them will be nested under /api)
api_bp.register_blueprint(trekker_bp)
api_bp.register_blueprint(staff_bp)
api_bp.register_blueprint(admin_bp)

@api_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({"message": "Email and password are required"}), 400

    email = email.strip().lower()
    user = User.query.filter_by(email=email).first()

    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({"message": "Invalid email or password"}), 401

    # Check status and deleted flag
    if user.is_deleted:
        return jsonify({"message": "This account has been deleted"}), 403
        
    if user.status != "Active":
        return jsonify({"message": f"This account is not active (Status: {user.status})"}), 403

    # Generate token (identity includes both user id and role)
    access_token = create_access_token(identity= user.email, additional_claims={"role": user.role})

    # Determine redirect dashboard URL based on user role
    redirect_to = f"/{user.role}/dashboard"

    return jsonify({
        "access_token": access_token,
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role
        },
        "redirect_to": redirect_to
    }), 200


@api_bp.route('/logout', methods=['POST'])
def logout():
    response = jsonify({"message": "Logout successful"})
    unset_jwt_cookies(response)
    return response, 200


