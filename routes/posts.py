
from flask import Blueprint, g, jsonify, request
from psycopg.errors import ForeignKeyViolation

from auth_utils import token_required
from db import get_db_connection


# POSTS BLUEPRINT
posts_bp = Blueprint("posts", __name__)


# CREATE A POST
@posts_bp.route("/posts", methods=["POST"])
@token_required
def create_post():

    # Read and validate JSON request body
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "A valid JSON object is required"
        }), 400

    title = data.get("title")
    content = data.get("content")

    # Validate title
    if not isinstance(title, str) or not title.strip():
        return jsonify({
            "error": "A valid title is required"
        }), 400

    title = title.strip()

    if len(title) > 150:
        return jsonify({
            "error": "Title cannot exceed 150 characters"
        }), 400

    # Validate optional content
    if content is not None and not isinstance(content, str):
        return jsonify({
            "error": "Content must be a string or null"
        }), 400

    # Use authenticated user's ID
    user_id = g.current_user_id

    try:
        with get_db_connection() as conn:
            post = conn.execute(
                """
                INSERT INTO posts (user_id, title, content)
                VALUES (%s, %s, %s)
                RETURNING id, user_id, title, content, created_at;
                """,
                (user_id, title, content)
            ).fetchone()

        return jsonify({
            "message": "Post created successfully",
            "post": {
                "id": post[0],
                "user_id": post[1],
                "title": post[2],
                "content": post[3],
                "created_at": post[4]
            }
        }), 201

    except ForeignKeyViolation:
        return jsonify({
            "error": "The authenticated user does not exist"
        }), 400


# GET ALL POSTS
@posts_bp.route("/posts", methods=["GET"])
def get_posts():

    with get_db_connection() as conn:
        posts = conn.execute(
            """
            SELECT
                posts.id,
                posts.user_id,
                users.name,
                users.email,
                posts.title,
                posts.content,
                posts.created_at
            FROM posts
            INNER JOIN users
                ON posts.user_id = users.id
            ORDER BY posts.id;
            """
        ).fetchall()

    results = []

    for post in posts:
        results.append({
            "id": post[0],
            "user_id": post[1],
            "author": post[2],
            "email": post[3],
            "title": post[4],
            "content": post[5],
            "created_at": post[6]
        })

    return jsonify({
        "count": len(results),
        "posts": results
    }), 200


# GET A SINGLE POST
@posts_bp.route("/posts/<int:post_id>", methods=["GET"])
def get_post(post_id):

    with get_db_connection() as conn:
        post = conn.execute(
            """
            SELECT
                posts.id,
                posts.user_id,
                users.name,
                users.email,
                posts.title,
                posts.content,
                posts.created_at
            FROM posts
            INNER JOIN users
                ON posts.user_id = users.id
            WHERE posts.id = %s;
            """,
            (post_id,)
        ).fetchone()

    if post is None:
        return jsonify({
            "error": "Post not found"
        }), 404

    return jsonify({
        "post": {
            "id": post[0],
            "user_id": post[1],
            "author": post[2],
            "email": post[3],
            "title": post[4],
            "content": post[5],
            "created_at": post[6]
        }
    }), 200


# GET ALL POSTS BY A USER
@posts_bp.route("/users/<int:user_id>/posts", methods=["GET"])
def get_user_posts(user_id):

    with get_db_connection() as conn:
        posts = conn.execute(
            """
            SELECT
                posts.id,
                posts.user_id,
                users.name,
                posts.title,
                posts.content,
                posts.created_at
            FROM posts
            INNER JOIN users
                ON posts.user_id = users.id
            WHERE users.id = %s
            ORDER BY posts.id;
            """,
            (user_id,)
        ).fetchall()

    results = []

    for post in posts:
        results.append({
            "id": post[0],
            "user_id": post[1],
            "author": post[2],
            "title": post[3],
            "content": post[4],
            "created_at": post[5]
        })

    return jsonify({
        "user_id": user_id,
        "count": len(results),
        "posts": results
    }), 200


# UPDATE A POST (PUT)
@posts_bp.route("/posts/<int:post_id>", methods=["PUT"])
@token_required
def update_post(post_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "A valid JSON object is required"
        }), 400

    title = data.get("title")
    content = data.get("content")

    if not isinstance(title, str) or not title.strip():
        return jsonify({
            "error": "A valid title is required"
        }), 400

    title = title.strip()

    if len(title) > 150:
        return jsonify({
            "error": "Title cannot exceed 150 characters"
        }), 400

    if content is not None and not isinstance(content, str):
        return jsonify({
            "error": "Content must be a string or null"
        }), 400

    with get_db_connection() as conn:
        post = conn.execute(
            """
            UPDATE posts
            SET title = %s, content = %s
            WHERE id = %s AND user_id = %s
            RETURNING id, user_id, title, content, created_at;
            """,
            (title, content, post_id, g.current_user_id)
        ).fetchone()

    if post is None:
        return jsonify({
            "error": "Post not found or you are not authorized to modify it"
        }), 404

    return jsonify({
        "message": "Post updated successfully",
        "post": {
            "id": post[0],
            "user_id": post[1],
            "title": post[2],
            "content": post[3],
            "created_at": post[4]
        }
    }), 200


# PARTIALLY UPDATE A POST (PATCH)
@posts_bp.route("/posts/<int:post_id>", methods=["PATCH"])
@token_required
def patch_post(post_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return jsonify({
            "error": "A non-empty JSON object is required"
        }), 400

    allowed_fields = {"title", "content"}

    if not set(data).issubset(allowed_fields):
        return jsonify({
            "error": "Only title and content can be updated"
        }), 400

    title = data.get("title")
    content = data.get("content")

    if "title" in data:
        if not isinstance(title, str) or not title.strip():
            return jsonify({
                "error": "Title must be a non-empty string"
            }), 400

        title = title.strip()

        if len(title) > 150:
            return jsonify({
                "error": "Title cannot exceed 150 characters"
            }), 400

    if "content" in data:
        if content is not None and not isinstance(content, str):
            return jsonify({
                "error": "Content must be a string or null"
            }), 400

    with get_db_connection() as conn:
        post = conn.execute(
            """
            UPDATE posts
            SET
                title = CASE WHEN %s THEN %s ELSE title END,
                content = CASE WHEN %s THEN %s ELSE content END
            WHERE id = %s AND user_id = %s
            RETURNING id, user_id, title, content, created_at;
            """,
            (
                "title" in data,
                title,
                "content" in data,
                content,
                post_id,
                g.current_user_id
            )
        ).fetchone()

    if post is None:
        return jsonify({
            "error": "Post not found or you are not authorized to modify it"
        }), 404

    return jsonify({
        "message": "Post partially updated successfully",
        "post": {
            "id": post[0],
            "user_id": post[1],
            "title": post[2],
            "content": post[3],
            "created_at": post[4]
        }
    }), 200


# DELETE A POST
@posts_bp.route("/posts/<int:post_id>", methods=["DELETE"])
@token_required
def delete_post(post_id):

    with get_db_connection() as conn:
        post = conn.execute(
            """
            DELETE FROM posts
            WHERE id = %s AND user_id = %s
            RETURNING id, title;
            """,
            (post_id, g.current_user_id)
        ).fetchone()

    if post is None:
        return jsonify({
            "error": "Post not found or you are not authorized to delete it"
        }), 404

    return jsonify({
        "message": "Post deleted successfully",
        "deleted_post": {
            "id": post[0],
            "title": post[1]
        }
    }), 200
