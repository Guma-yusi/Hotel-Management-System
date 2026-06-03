from flask import Blueprint, jsonify, request

from ..db import db_cursor
from ..serializers import serialize_guest


guests_bp = Blueprint("guests", __name__)


@guests_bp.get("")
def get_guests():
    with db_cursor() as cursor:
        cursor.execute(
            """
            SELECT id, name, id_card, phone
            FROM guests
            ORDER BY id DESC
            """
        )
        guests = cursor.fetchall()

    return jsonify([serialize_guest(guest) for guest in guests])


@guests_bp.post("")
def add_guest():
    payload = request.get_json(silent=True) or {}

    with db_cursor(commit=True) as cursor:
        cursor.execute(
            """
            INSERT INTO guests (name, id_card, phone)
            VALUES (%s, %s, %s)
            """,
            (
                payload.get("name"),
                payload.get("idCard"),
                payload.get("phone"),
            ),
        )

    return jsonify({"success": True})


@guests_bp.put("/<int:guest_id>")
def update_guest(guest_id):
    payload = request.get_json(silent=True) or {}

    with db_cursor(commit=True) as cursor:
        cursor.execute(
            """
            UPDATE guests
            SET name = %s, id_card = %s, phone = %s
            WHERE id = %s
            """,
            (
                payload.get("name"),
                payload.get("idCard"),
                payload.get("phone"),
                guest_id,
            ),
        )

    return jsonify({"success": True})


@guests_bp.delete("/<int:guest_id>")
def delete_guest(guest_id):
    with db_cursor(commit=True) as cursor:
        cursor.execute("DELETE FROM guests WHERE id = %s", (guest_id,))

    return jsonify({"success": True})
