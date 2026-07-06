from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt
from werkzeug.security import generate_password_hash
from models import db, User

admin_bp = Blueprint('admin_api', __name__)

@admin_bp.route('/admin/create-staff', methods=['POST'])
@jwt_required()
def create_staff():
    # 1. Extract Identity & Admin Status Check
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
    if user_role != "admin":
        return jsonify({"message": "Access forbidden: Admin role required"}), 403

    # 2. Extract and Validate Input
    data = request.get_json() or {}
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    phone = data.get('phone')
    experience = data.get('experience')
    specialization = data.get('specialization')

    if not name or not email or not password:
        return jsonify({"message": "Name, email, and password are required"}), 400

    email = email.strip().lower()

    # Check duplicate
    if User.query.filter_by(email=email).first():
        return jsonify({"message": "Email is already registered"}), 409

    # 3. Create Staff User
    hashed_password = generate_password_hash(password)
    new_staff = User(
        name=name,
        email=email,
        password_hash=hashed_password,
        phone=phone,
        role="staff",
        status="Active",
        experience=experience,
        specialization=specialization
    )

    try:
        db.session.add(new_staff)
        db.session.commit()
        return jsonify({"message": "Staff member created successfully"}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": f"Database error: {str(e)}"}), 500


@admin_bp.route('/admin/dashboard', methods=['GET'])
@jwt_required()
def admin_dashboard():
    identity = get_jwt()
    print(identity, type(identity))  # Debugging line to check the identity structure
    if not identity or not isinstance(identity, dict):
        return jsonify({"message": "Invalid token identity"}), 401

    user_email = identity.get("sub")
    user_role = identity.get("role")

    user = User.query.filter_by(email=user_email, is_deleted=False).first()
    if not user:
        return jsonify({"message": "User not found"}), 404
    if user.status != "Active":
        return jsonify({"message": "User account is inactive or deleted"}), 403
    if user_role != "admin":
        return jsonify({"message": "Access forbidden: Admin role required"}), 403

    return jsonify({
        "message": f"Welcome to the Admin Dashboard, {user.name}!",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "phone": user.phone,
            "role": user.role
        }
    }), 200

