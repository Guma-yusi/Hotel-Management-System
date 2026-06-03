from datetime import date, datetime
from decimal import Decimal


def serialize_datetime(value):
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, date):
        return value.isoformat()
    return value


def serialize_decimal(value):
    if isinstance(value, Decimal):
        return float(value)
    return value


def serialize_room(row):
    return {
        "id": row["id"],
        "roomNumber": row["room_number"],
        "type": row["type"],
        "price": serialize_decimal(row["price"]),
        "status": row["status"],
    }


def serialize_guest(row):
    return {
        "id": row["id"],
        "name": row["name"],
        "idCard": row["id_card"],
        "phone": row["phone"],
    }


def serialize_user(row):
    return {
        "id": row["id"],
        "username": row["username"],
        "realName": row["real_name"],
        "role": row["role"],
    }


def serialize_booking(row):
    booking = {
        "id": row["id"],
        "roomId": row["booking_room_id"],
        "guestId": row["booking_guest_id"],
        "checkIn": serialize_datetime(row["check_in"]),
        "checkOut": serialize_datetime(row["check_out"]),
        "status": row["status"],
        "totalAmount": serialize_decimal(row["total_amount"]),
        "roomNumber": row["room_number"],
        "guestName": row["guest_name"],
    }

    if row["room_join_id"] is not None:
        booking["room"] = {
            "id": row["room_join_id"],
            "roomNumber": row["room_number"],
            "type": row["room_type"],
            "price": serialize_decimal(row["room_price"]),
            "status": row["room_status"],
        }

    if row["guest_join_id"] is not None:
        booking["guest"] = {
            "id": row["guest_join_id"],
            "name": row["guest_name"],
            "idCard": row["guest_id_card"],
            "phone": row["guest_phone"],
        }

    return booking
