from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt, create_access_token
from werkzeug.security import generate_password_hash
from models import db, User

trekker_bp = Blueprint('trekker_api', __name__)

@trekker_bp.route('/register', methods=['POST'])
def register_trekker():
    data = request.get_json() or {}
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    phone = data.get('phone')

    if not name or not email or not password:
        return jsonify({"message": "Name, email, and password are required"}), 400

    email = email.strip().lower()

    # Check if the email already exists
    if User.query.filter_by(email=email).first():
        return jsonify({"message": "Email is already registered"}), 409

    hashed_password = generate_password_hash(password)
    
    new_trekker = User(
        name=name,
        email=email,
        password_hash=hashed_password,
        phone=phone,
        role="trekker",
        status="Active"
    )

    try:
        db.session.add(new_trekker)
        db.session.commit()

        # Generate token on successful registration
        access_token = create_access_token(identity=new_trekker.email, additional_claims={"role": new_trekker.role})

        return jsonify({
            "message": "Registration successful",
            "access_token": access_token,
            "user": {
                "id": new_trekker.id,
                "name": new_trekker.name,
                "email": new_trekker.email,
                "role": new_trekker.role
            },
            "redirect_to": f"/{new_trekker.role}/dashboard"
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": f"Database error: {str(e)}"}), 500


@trekker_bp.route('/trekker/dashboard', methods=['GET'])
@jwt_required()
def trekker_dashboard():
    identity = get_jwt()
    if not identity or not isinstance(identity, dict):
        return jsonify({"message": "Invalid token identity"}), 401

    user_email = identity.get("sub")
    user_role = identity.get("role")

    user = User.query.filter_by(email=user_email, is_deleted=False).first()
    if not user:
        return jsonify({"message": "User not found"}), 404
    if user.status != "Active":
        return jsonify({"message": "User account is inactive or deleted"}), 403
    if user_role != "trekker":
        return jsonify({"message": "Access forbidden: Trekker role required"}), 403

    return jsonify({
        "message": f"Welcome to the Trekker Dashboard, {user.name}!",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "phone": user.phone,
            "role": user.role
        }
    }), 200

