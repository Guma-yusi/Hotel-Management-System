from flask import Blueprint, jsonify, request

from ..db import db_cursor
from ..serializers import serialize_room


rooms_bp = Blueprint("rooms", __name__)


@rooms_bp.get("")
def get_rooms():
    with db_cursor() as cursor:
        cursor.execute(
            """
            SELECT id, room_number, type, price, status
            FROM rooms
            ORDER BY room_number + 0, room_number
            """
        )
        rooms = cursor.fetchall()

    return jsonify([serialize_room(room) for room in rooms])


@rooms_bp.post("")
def add_room():
    payload = request.get_json(silent=True) or {}

    with db_cursor(commit=True) as cursor:
        cursor.execute(
            """
            INSERT INTO rooms (room_number, type, price, status)
            VALUES (%s, %s, %s, %s)
            """,
            (
                payload.get("roomNumber"),
                payload.get("type"),
                payload.get("price"),
                payload.get("status", "AVAILABLE"),
            ),
        )

    return jsonify({"success": True})


@rooms_bp.put("/<int:room_id>")
def update_room(room_id):
    payload = request.get_json(silent=True) or {}

    with db_cursor(commit=True) as cursor:
        cursor.execute(
            """
            UPDATE rooms
            SET room_number = %s, type = %s, price = %s, status = %s
            WHERE id = %s
            """,
            (
                payload.get("roomNumber"),
                payload.get("type"),
                payload.get("price"),
                payload.get("status"),
                room_id,
            ),
        )

    return jsonify({"success": True})


@rooms_bp.put("/<int:room_id>/status")
def update_room_status(room_id):
    status = request.args.get("status")

    with db_cursor(commit=True) as cursor:
        cursor.execute(
            "UPDATE rooms SET status = %s WHERE id = %s",
            (status, room_id),
        )

    return jsonify({"success": True})


@rooms_bp.delete("/<int:room_id>")
def delete_room(room_id):
    with db_cursor(commit=True) as cursor:
        cursor.execute("DELETE FROM rooms WHERE id = %s", (room_id,))

    return jsonify({"success": True})
