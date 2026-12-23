
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from flask import Blueprint, g, jsonify, request
from psycopg.errors import UniqueViolation
from email_validator import validate_email, EmailNotValidError

from auth_utils import token_required
from config import Config
from db import get_db_connection
from extensions import limiter


# AUTHENTICATION BLUEPRINT
auth_bp = Blueprint("auth", __name__)


# USER REGISTRATION
@auth_bp.route("/register", methods=["POST"])
def register():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "A valid JSON object is required"
        }), 400

    name = data.get("name")
    email = data.get("email")
    password = data.get("password")

    # Validate required fields
    if not all([name, email, password]):
        return jsonify({
            "error": "Name, email and password are required"
        }), 400

    if not isinstance(name, str) or not name.strip():
        return jsonify({
            "error": "A valid name is required"
        }), 400

    if not isinstance(email, str) or not email.strip():
        return jsonify({
            "error": "A valid email is required"
        }), 400

    if not isinstance(password, str) or len(password) < 8:
        return jsonify({
            "error": "Password must contain at least 8 characters"
        }), 400

    name = name.strip()
    email = email.strip().lower()

    # Validate email format
    try:
        email = validate_email(
            email,
            check_deliverability=False
        ).normalized

    except EmailNotValidError:
        return jsonify({
            "error": "Please provide a valid email address"
        }), 400

    if len(name) > 100 or len(email) > 255:
        return jsonify({
            "error": "Name or email exceeds the allowed length"
        }), 400

    # bcrypt supports passwords up to 72 bytes
    if len(password.encode("utf-8")) > 72:
        return jsonify({
            "error": "Password cannot exceed 72 bytes"
        }), 400

    # Hash the password
    password_hash = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

    # Save the new user
    try:
        with get_db_connection() as conn:
            user = conn.execute(
                """
                INSERT INTO users (name, email, password_hash)
                VALUES (%s, %s, %s)
                RETURNING id, name, email, created_at;
                """,
                (name, email, password_hash)
            ).fetchone()

        return jsonify({
            "message": "User registered successfully",
            "user": {
                "id": user[0],
                "name": user[1],
                "email": user[2],
                "created_at": user[3]
            }
        }), 201

    except UniqueViolation:
        return jsonify({
            "error": "Email address is already registered"
        }), 409


# USER LOGIN
@auth_bp.route("/login", methods=["POST"])
@limiter.limit("5 per minute")
def login():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "A valid JSON object is required"
        }), 400

    email = data.get("email")
    password = data.get("password")

    if not isinstance(email, str) or not email.strip():
        return jsonify({
            "error": "A valid email is required"
        }), 400

    if not isinstance(password, str) or not password:
        return jsonify({
            "error": "A password is required"
        }), 400

    if len(password.encode("utf-8")) > 72:
        return jsonify({
            "error": "Invalid email or password"
        }), 401

    email = email.strip().lower()

    # Validate email format
    try:
        email = validate_email(
            email,
            check_deliverability=False
        ).normalized

    except EmailNotValidError:
        return jsonify({
            "error": "Invalid email or password"
        }), 401

    with get_db_connection() as conn:
        user = conn.execute(
            """
            SELECT id, name, email, password_hash
            FROM users
            WHERE email = %s;
            """,
            (email,)
        ).fetchone()

    # Verify user credentials
    if user is None or user[3] is None:
        return jsonify({
            "error": "Invalid email or password"
        }), 401

    password_matches = bcrypt.checkpw(
        password.encode("utf-8"),
        user[3].encode("utf-8")
    )

    if not password_matches:
        return jsonify({
            "error": "Invalid email or password"
        }), 401

    # Generate JWT access token
    payload = {
        "sub": str(user[0]),
        "exp": datetime.now(timezone.utc) + timedelta(minutes=30)
    }

    access_token = jwt.encode(
        payload,
        Config.SECRET_KEY,
        algorithm="HS256"
    )

    # Return successful login response
    return jsonify({
        "message": "Login successful",
        "access_token": access_token,
        "token_type": "Bearer",
        "user": {
            "id": user[0],
            "name": user[1],
            "email": user[2]
        }
    }), 200


# PROTECTED USER PROFILE
@auth_bp.route("/me", methods=["GET"])
@token_required
def get_profile():

    return jsonify({
        "message": "You accessed a protected endpoint",
        "user_id": g.current_user_id
    }), 200
