
from flask import Blueprint, jsonify, request, render_template_string
import psycopg
from db import get_db_connection

users_bp = Blueprint("users", __name__)


# FORMAT DATABASE USER
def format_user(row):
    return {
        "id": row[0],
        "name": row[1],
        "email": row[2],
        "created_at": row[3].isoformat() if row[3] else None
    }


# USER REGISTRATION PAGE
@users_bp.route("/register")
def register():
    return render_template_string("""
        <h1>Luqmon API - User Registration</h1>

        <form action="/users" method="POST">
            <label>Full Name:</label>
            <input type="text" name="name" required>

            <br><br>

            <label>Email Address:</label>
            <input type="email" name="email" required>

            <br><br>

            <button type="submit">Register User</button>
        </form>
    """)


# CREATE USER - POST
@users_bp.route("/users", methods=["POST"])
def create_user():
    if request.is_json:
        data = request.get_json(silent=True) or {}
    else:
        data = request.form

    if not isinstance(data, dict) and not request.is_json:
        return jsonify({"error": "Invalid request data"}), 400

    name = data.get("name")
    email = data.get("email")

    if not isinstance(name, str) or not isinstance(email, str):
        return jsonify({
            "error": "Name and email are required"
        }), 400

    name = name.strip()
    email = email.strip()

    if not name or not email:
        return jsonify({
            "error": "Name and email cannot be empty"
        }), 400

    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO users (name, email)
                    VALUES (%s, %s)
                    RETURNING id, name, email, created_at
                    """,
                    (name, email)
                )

                new_user = format_user(cur.fetchone())

    except psycopg.errors.UniqueViolation:
        return jsonify({
            "error": "Email address already exists"
        }), 409

    if request.is_json:
        return jsonify({
            "message": "User created successfully",
            "user": new_user
        }), 201

    return render_template_string("""
        <h1>User created successfully!</h1>
        <p>Name: {{ user.name }}</p>
        <p>Email: {{ user.email }}</p>
        <p>User ID: {{ user.id }}</p>
        <a href="/register">Register another user</a>
        <br><br>
        <a href="/users">View all users</a>
    """, user=new_user), 201


# READ USERS - GET
@users_bp.route("/users", methods=["GET"])
def get_users():
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, name, email, created_at
                FROM users
                ORDER BY id
                """
            )

            rows = cur.fetchall()

    users = [format_user(row) for row in rows]

    return jsonify({
        "total_users": len(users),
        "users": users
    })


# GET SINGLE USER
@users_bp.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, name, email, created_at
                FROM users
                WHERE id = %s
                """,
                (user_id,)
            )

            row = cur.fetchone()

    if row is None:
        return jsonify({
            "error": "User not found"
        }), 404

    return jsonify({
        "user": format_user(row)
    }), 200


# UPDATE USER - PUT
@users_bp.route("/users/<int:user_id>", methods=["PUT"])
def update_user(user_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "A valid JSON request body is required"
        }), 400

    if "name" not in data or "email" not in data:
        return jsonify({
            "error": "Both name and email are required for PUT"
        }), 400

    name = data["name"]
    email = data["email"]

    if not isinstance(name, str) or not isinstance(email, str):
        return jsonify({
            "error": "Name and email must be text"
        }), 400

    name = name.strip()
    email = email.strip()

    if not name or not email:
        return jsonify({
            "error": "Name and email cannot be empty"
        }), 400

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id
                FROM users
                WHERE id = %s
                """,
                (user_id,)
            )

            if cur.fetchone() is None:
                return jsonify({
                    "error": "User not found"
                }), 404

            try:
                cur.execute(
                    """
                    UPDATE users
                    SET name = %s, email = %s
                    WHERE id = %s
                    RETURNING id, name, email, created_at
                    """,
                    (name, email, user_id)
                )

                updated_user = format_user(cur.fetchone())

            except psycopg.errors.UniqueViolation:
                return jsonify({
                    "error": "Email address already exists"
                }), 409

    return jsonify({
        "message": "User replaced successfully",
        "user": updated_user
    }), 200


# PATCH USER
@users_bp.route("/users/<int:user_id>", methods=["PATCH"])
def patch_user(user_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "A valid JSON object is required"
        }), 400

    allowed_fields = {"name", "email"}

    if not data or not set(data).issubset(allowed_fields):
        return jsonify({
            "error": "Provide at least one valid field: name or email"
        }), 400

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, name, email, created_at
                FROM users
                WHERE id = %s
                """,
                (user_id,)
            )

            current_user = cur.fetchone()

            if current_user is None:
                return jsonify({
                    "error": "User not found"
                }), 404

            name = data.get("name", current_user[1])
            email = data.get("email", current_user[2])

            if not isinstance(name, str) or not name.strip():
                return jsonify({
                    "error": "Name cannot be empty"
                }), 400

            if not isinstance(email, str) or not email.strip():
                return jsonify({
                    "error": "Email cannot be empty"
                }), 400

            try:
                cur.execute(
                    """
                    UPDATE users
                    SET name = %s, email = %s
                    WHERE id = %s
                    RETURNING id, name, email, created_at
                    """,
                    (name.strip(), email.strip(), user_id)
                )

                updated_user = cur.fetchone()

            except psycopg.errors.UniqueViolation:
                return jsonify({
                    "error": "Email already exists"
                }), 409

    return jsonify({
        "message": "User updated successfully",
        "user": format_user(updated_user)
    }), 200


# BROWSER UPDATE PAGE
@users_bp.route("/update-user")
def update_user_page():
    return render_template_string("""
        <h1>Luqmon API - Update User</h1>

        <form id="updateForm">
            <label>User ID:</label>
            <input type="number" id="user_id" value="2" min="1" required>

            <br><br>

            <label>New Name:</label>
            <input type="text" id="name" value="Ayotunji">

            <br><br>

            <label>New Email:</label>
            <input type="email" id="email" value="ayotunji@gmail.com">

            <br><br>

            <button type="submit">Update User</button>
        </form>

        <pre id="result"></pre>

        <script>
            document.getElementById("updateForm").onsubmit = async function(e) {
                e.preventDefault();

                const id = document.getElementById("user_id").value;

                const response = await fetch("/users/" + id, {
                    method: "PUT",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        name: document.getElementById("name").value,
                        email: document.getElementById("email").value
                    })
                });

                const result = await response.json();

                document.getElementById("result").textContent =
                    JSON.stringify(result, null, 2);
            };
        </script>
    """)


# DELETE USER - DELETE
@users_bp.route("/users/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                DELETE FROM users
                WHERE id = %s
                RETURNING id, name, email, created_at
                """,
                (user_id,)
            )

            row = cur.fetchone()

            if row is None:
                return jsonify({
                    "error": "User not found"
                }), 404

            deleted_user = format_user(row)

    return jsonify({
        "message": "User deleted successfully",
        "deleted_user": deleted_user
    })


# BROWSER DELETE PAGE
@users_bp.route("/delete-user")
def delete_user_page():
    return render_template_string("""
        <h1>Luqmon API - Delete User</h1>

        <form id="deleteForm">
            <label>User ID:</label>
            <input type="number" id="user_id" value="1" min="1" required>

            <br><br>

            <button type="submit">Delete User</button>
        </form>

        <pre id="result"></pre>

        <script>
            document.getElementById("deleteForm").onsubmit = async function(e) {
                e.preventDefault();

                const id = document.getElementById("user_id").value;

                const response = await fetch("/users/" + id, {
                    method: "DELETE"
                });

                const result = await response.json();

                document.getElementById("result").textContent =
                    JSON.stringify(result, null, 2);
            };
        </script>
    """)
