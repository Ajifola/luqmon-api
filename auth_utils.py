
from functools import wraps

import jwt
from flask import jsonify, request, g

from config import Config


# JWT AUTHENTICATION DECORATOR
def token_required(f):

    @wraps(f)
    def decorated(*args, **kwargs):

        auth_header = request.headers.get("Authorization")

        if not auth_header or not auth_header.startswith("Bearer "):
            return jsonify({
                "error": "Authentication token is required"
            }), 401

        token = auth_header.split(" ", 1)[1].strip()

        if not token:
            return jsonify({
                "error": "Authentication token is required"
            }), 401

        try:
            payload = jwt.decode(
                token,
                Config.SECRET_KEY,
                algorithms=["HS256"]
            )

            g.current_user_id = int(payload["sub"])

        except (jwt.InvalidTokenError, KeyError, ValueError):
            return jsonify({
                "error": "Invalid or expired token"
            }), 401

        return f(*args, **kwargs)

    return decorated
