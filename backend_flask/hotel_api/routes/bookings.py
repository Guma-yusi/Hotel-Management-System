from uuid import uuid4

from flask import Blueprint, jsonify, request

from ..db import db_cursor
from ..serializers import serialize_booking


bookings_bp = Blueprint("bookings", __name__)


BOOKING_QUERY = """
SELECT
    b.id,
    b.room_id AS booking_room_id,
    b.guest_id AS booking_guest_id,
    b.check_in,
    b.check_out,
    b.status,
    b.total_amount,
    r.id AS room_join_id,
    r.room_number,
    r.type AS room_type,
    r.price AS room_price,
    r.status AS room_status,
    g.id AS guest_join_id,
    g.name AS guest_name,
    g.id_card AS guest_id_card,
    g.phone AS guest_phone
FROM bookings b
LEFT JOIN rooms r ON b.room_id = r.id
LEFT JOIN guests g ON b.guest_id = g.id
ORDER BY b.id DESC
"""


def resolve_room_id(cursor, payload):
    room_id = payload.get("roomId")
    if room_id:
        return room_id

    room_number = (payload.get("roomNumber") or "").strip()
    if not room_number:
        return None

    cursor.execute(
        "SELECT id FROM rooms WHERE room_number = %s",
        (room_number,),
    )
    room = cursor.fetchone()
    return room["id"] if room else None


def create_placeholder_guest(cursor, guest_name):
    cursor.execute(
        """
        INSERT INTO guests (name, id_card, phone)
        VALUES (%s, %s, %s)
        """,
        (guest_name, f"PENDING_{uuid4().hex[:12]}", ""),
    )
    return cursor.lastrowid


def resolve_guest_id(cursor, payload):
    guest_id = payload.get("guestId")
    if guest_id:
        return guest_id

    guest_name = (payload.get("guestName") or "").strip()
    if not guest_name:
        return None

    cursor.execute(
        "SELECT id FROM guests WHERE name = %s ORDER BY id ASC LIMIT 1",
        (guest_name,),
    )
    guest = cursor.fetchone()
    if guest:
        return guest["id"]

    return create_placeholder_guest(cursor, guest_name)


def sync_room_status(cursor, room_id, booking_status):
    if room_id is None:
        return

    if booking_status == "CONFIRMED":
        next_status = "OCCUPIED"
    elif booking_status in {"COMPLETED", "CANCELLED"}:
        next_status = "AVAILABLE"
    else:
        next_status = "OCCUPIED"

    cursor.execute(
        "UPDATE rooms SET status = %s WHERE id = %s",
        (next_status, room_id),
    )


@bookings_bp.get("")
def get_bookings():
    with db_cursor() as cursor:
        cursor.execute(BOOKING_QUERY)
        bookings = cursor.fetchall()

    return jsonify([serialize_booking(booking) for booking in bookings])


@bookings_bp.post("")
def create_booking():
    payload = request.get_json(silent=True) or {}

    with db_cursor(commit=True) as cursor:
        room_id = resolve_room_id(cursor, payload)
        guest_id = resolve_guest_id(cursor, payload)

        cursor.execute(
            """
            INSERT INTO bookings (room_id, guest_id, check_in, check_out, status, total_amount)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (
                room_id,
                guest_id,
                payload.get("checkIn"),
                payload.get("checkOut"),
                payload.get("status", "PENDING"),
                payload.get("totalAmount", 0),
            ),
        )

        sync_room_status(cursor, room_id, payload.get("status", "PENDING"))

    return jsonify({"success": True})


@bookings_bp.put("/<int:booking_id>")
def update_booking(booking_id):
    payload = request.get_json(silent=True) or {}

    with db_cursor(commit=True) as cursor:
        cursor.execute(
            "SELECT room_id FROM bookings WHERE id = %s",
            (booking_id,),
        )
        existing_booking = cursor.fetchone()
        existing_room_id = existing_booking["room_id"] if existing_booking else None

        room_id = resolve_room_id(cursor, payload) or existing_room_id
        guest_id = resolve_guest_id(cursor, payload) or payload.get("guestId")

        cursor.execute(
            """
            UPDATE bookings
            SET room_id = %s,
                guest_id = %s,
                check_in = %s,
                check_out = %s,
                status = %s,
                total_amount = %s
            WHERE id = %s
            """,
            (
                room_id,
                guest_id,
                payload.get("checkIn"),
                payload.get("checkOut"),
                payload.get("status"),
                payload.get("totalAmount"),
                booking_id,
            ),
        )

        if existing_room_id and existing_room_id != room_id:
            cursor.execute(
                "UPDATE rooms SET status = %s WHERE id = %s",
                ("AVAILABLE", existing_room_id),
            )

        sync_room_status(cursor, room_id, payload.get("status"))

    return jsonify({"success": True})


@bookings_bp.delete("/<int:booking_id>")
def delete_booking(booking_id):
    with db_cursor(commit=True) as cursor:
        cursor.execute(
            "SELECT room_id, status FROM bookings WHERE id = %s",
            (booking_id,),
        )
        booking = cursor.fetchone()
        cursor.execute("DELETE FROM bookings WHERE id = %s", (booking_id,))

        if booking and booking["room_id"] and booking["status"] == "CONFIRMED":
            cursor.execute(
                "UPDATE rooms SET status = %s WHERE id = %s",
                ("AVAILABLE", booking["room_id"]),
            )

    return jsonify({"success": True})
