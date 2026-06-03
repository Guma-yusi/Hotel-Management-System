from flask import Blueprint, jsonify, request, session

from ..db import db_cursor
from ..serializers import serialize_user


auth_bp = Blueprint("auth", __name__)


def get_current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None

    with db_cursor() as cursor:
        cursor.execute(
            "SELECT id, username, real_name, role FROM users WHERE id = %s",
            (user_id,),
        )
        return cursor.fetchone()


@auth_bp.post("/login")
def login():
    payload = request.get_json(silent=True) or {}
    username = payload.get("username", "").strip()
    password = payload.get("password", "")

    with db_cursor() as cursor:
        cursor.execute(
            """
            SELECT id, username, real_name, role
            FROM users
            WHERE username = %s AND password = %s
            """,
            (username, password),
        )
        user = cursor.fetchone()

    if not user:
        return jsonify({"success": False, "message": "用户名或密码错误"})

    session["user_id"] = user["id"]
    return jsonify({"success": True, "user": serialize_user(user)})


@auth_bp.post("/register")
def register():
    payload = request.get_json(silent=True) or {}
    username = payload.get("username", "").strip()
    password = payload.get("password", "")
    real_name = payload.get("realName", "").strip()
    role = payload.get("role", "STAFF").strip() or "STAFF"

    if not username or not password:
        return jsonify({"success": False, "message": "用户名和密码不能为空"}), 400

    with db_cursor(commit=True) as cursor:
        cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
        if cursor.fetchone():
            return jsonify({"success": False, "message": "用户名已存在"}), 400

        cursor.execute(
            """
            INSERT INTO users (username, password, real_name, role)
            VALUES (%s, %s, %s, %s)
            """,
            (username, password, real_name, role),
        )

    return jsonify({"success": True})


@auth_bp.post("/logout")
def logout():
    session.clear()
    return jsonify({"success": True})


@auth_bp.get("/me")
def me():
    user = get_current_user()
    if not user:
        return jsonify({"authenticated": False})
    return jsonify({"authenticated": True, "user": serialize_user(user)})


@auth_bp.post("/verify-password")
def verify_password():
    payload = request.get_json(silent=True) or {}
    password = payload.get("password", "")
    user_id = session.get("user_id")

    if not user_id:
        return jsonify({"success": False, "message": "会话已过期，请重新登录"}), 401

    with db_cursor() as cursor:
        cursor.execute(
            "SELECT id FROM users WHERE id = %s AND password = %s",
            (user_id, password),
        )
        matched_user = cursor.fetchone()

    if not matched_user:
        return jsonify({"success": False, "message": "密码错误，请重新输入"})

    return jsonify({"success": True})
