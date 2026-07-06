from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt
from models import User

staff_bp = Blueprint('staff_api', __name__)

@staff_bp.route('/staff/dashboard', methods=['GET'])
@jwt_required()
def staff_dashboard():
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
    if user_role != "staff":
        return jsonify({"message": "Access forbidden: Staff role required"}), 403

    return jsonify({
        "message": f"Welcome to the Staff Dashboard, {user.name}!",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "phone": user.phone,
            "role": user.role,
            "experience": user.experience,
            "specialization": user.specialization
        }
    }), 200

