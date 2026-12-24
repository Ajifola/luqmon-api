from flask_cors import CORS
from flask import Flask, jsonify
import psycopg

from db import get_db_connection
from routes.users import users_bp
from routes.posts import posts_bp
from routes.auth import auth_bp
from extensions import limiter


# APPLICATION SETUP
app = Flask(__name__)

CCORS(app, resources={
    r"/*": {
        "origins": [
            "http://localhost:5500",
            "https://ajifola.github.io"
        ]
    }
})

@app.after_request
def add_security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Permissions-Policy"] = (
        "camera=(), microphone=(), geolocation=()"
    )

    return response


# INITIALIZE RATE LIMITER
limiter.init_app(app)

# REGISTER BLUEPRINTS
app.register_blueprint(users_bp)
app.register_blueprint(posts_bp)
app.register_blueprint(auth_bp)


# HOME
@app.route("/")
def home():
    return jsonify({
        "message": "Welcome to my world",
        "description": "I built this locally and I enjoyed it",
        "version": "1.0.0"
    })


# HEALTH CHECK
@app.route("/health")
def health():
    try:
        with get_db_connection() as conn:
            conn.execute("SELECT 1")

        return jsonify({
            "status": "healthy",
            "application": "Luqmon API",
            "database": "connected"
        }), 200

    except psycopg.Error:
        return jsonify({
            "status": "degraded",
            "application": "Luqmon API",
            "database": "disconnected"
        }), 503


# APPLICATION INFORMATION
@app.route("/info")
def info():
    return jsonify({
        "application": "Luqmon API",
        "version": "1.0.0",
        "language": "Python",
        "framework": "Flask",
        "database": "PostgreSQL",
        "environment": "local development",
        "developer": "Luqmon",
        "message": "Built from scratch with Python and Flask"
    })


# VERSION
@app.route("/version")
def version():
    return jsonify({
        "application": "Luqmon API",
        "version": "1.0.0",
        "status": "stable"
    })


# CENTRAL ERROR HANDLING

# 404 - RESOURCE NOT FOUND
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "error": "Resource not found",
        "status": 404
    }), 404


# 405 - METHOD NOT ALLOWED
@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({
        "error": "HTTP method not allowed",
        "status": 405
    }), 405


# 500 - INTERNAL SERVER ERROR
@app.errorhandler(500)
def internal_server_error(error):
    return jsonify({
        "error": "Internal server error",
        "status": 500
    }), 500


# START APPLICATION
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3003, debug=False)
