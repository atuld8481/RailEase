
import secrets
import string
import requests
from datetime import date
from database import get_connection

TRAIN_API = "https://lokox.devh.in/api/v1/search/route"
DEMO_FARE_PER_SEAT = 500.0


# OLD LOCAL DATABASE TRAIN SEARCH
def search_trains(source, destination):
    with get_connection() as connection:
        return connection.execute("""
            SELECT id, name, source, destination, available_seats, fare
            FROM trains
            WHERE LOWER(source) = LOWER(?)
              AND LOWER(destination) = LOWER(?)
            ORDER BY name
        """, (source, destination)).fetchall()


# OLD LOCAL DATABASE BOOKING
def book_ticket(user_id, train_id, passenger_name, seats):
    seats = int(seats)

    if seats < 1 or seats > 6:
        raise ValueError("Seats must be between 1 and 6.")

    passenger_name = passenger_name.strip()
    if not passenger_name:
        raise ValueError("Passenger name is required.")

    with get_connection() as connection:
        train = connection.execute("""
            SELECT * FROM trains WHERE id = ?
        """, (train_id,)).fetchone()

        if not train:
            raise LookupError("Train not found.")

        if train["available_seats"] < seats:
            raise ValueError("Not enough seats available.")

        pnr = "".join(secrets.choice(string.digits) for _ in range(10))
        total_fare = train["fare"] * seats

        connection.execute("""
            UPDATE trains
            SET available_seats = available_seats - ?
            WHERE id = ?
        """, (seats, train_id))

        connection.execute("""
            INSERT INTO bookings
            (pnr, user_id, train_id, passenger_name, seats, total_fare, status)
            VALUES (?, ?, ?, ?, ?, ?, 'CONFIRMED')
        """, (pnr, user_id, train_id, passenger_name, seats, total_fare))

    return pnr


# OLD LOCAL DATABASE CANCELLATION
def cancel_ticket(pnr):
    with get_connection() as connection:
        booking = connection.execute("""
            SELECT * FROM bookings WHERE pnr = ?
        """, (pnr,)).fetchone()

        if not booking or booking["status"] != "CONFIRMED":
            raise LookupError("Booking not found or already cancelled.")

        connection.execute("""
            UPDATE bookings SET status = 'CANCELLED' WHERE pnr = ?
        """, (pnr,))

        connection.execute("""
            UPDATE trains
            SET available_seats = available_seats + ?
            WHERE id = ?
        """, (booking["seats"], booking["train_id"]))

    return True


# LIVE TRAIN SEARCH
def search_live_trains(source_code, destination_code, journey_date):
    source_code = source_code.strip().upper()
    destination_code = destination_code.strip().upper()

    if not source_code or not destination_code:
        raise ValueError("Select both stations.")

    if source_code == destination_code:
        raise ValueError("Source and destination cannot be same.")

    date.fromisoformat(journey_date)

    response = requests.post(
        TRAIN_API,
        json={
            "from": source_code,
            "to": destination_code,
            "date": journey_date
        },
        timeout=30
    )
    response.raise_for_status()

    data = response.json()
    all_trains = data.get("trains", []) if isinstance(data, dict) else data

    if not isinstance(all_trains, list):
        raise ValueError("Invalid train API response.")

    return [
        train for train in all_trains
        if train.get("from_code", "").upper() == source_code
        and train.get("to_code", "").upper() == destination_code
    ]


# LIVE DEMO BOOKING
def book_live_demo_ticket(
    user_id, train_number, source_code, destination_code,
    journey_date, passenger_name, passenger_age, seats
):
    passenger_name = passenger_name.strip()
    passenger_age = int(passenger_age)
    seats = int(seats)

    if not passenger_name or passenger_age <= 0:
        raise ValueError("Enter valid passenger details.")

    if seats < 1 or seats > 6:
        raise ValueError("Seats must be between 1 and 6.")

    trains = search_live_trains(source_code, destination_code, journey_date)

    selected = next(
        (t for t in trains if str(t.get("number")) == str(train_number)),
        None
    )

    if not selected:
        raise LookupError("Train not available on selected route.")

    pnr = "".join(secrets.choice(string.digits) for _ in range(10))
    total_fare = DEMO_FARE_PER_SEAT * seats

    with get_connection() as connection:
        connection.execute("""
            INSERT INTO live_demo_bookings (
                pnr, user_id, train_number, train_name,
                source, destination, journey_date,
                departure, arrival, passenger_name,
                passenger_age, seats, total_fare, status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'CONFIRMED')
        """, (
            pnr, user_id, str(train_number),
            selected.get("name", "Unknown"),
            selected.get("from_name", source_code),
            selected.get("to_name", destination_code),
            journey_date,
            selected.get("dep_time"),
            selected.get("arr_time"),
            passenger_name, passenger_age, seats, total_fare
        ))

    return {
        "pnr": pnr,
        "total_fare": total_fare,
        "status": "CONFIRMED",
        "demo_only": True
    }


# PNR STATUS: OLD + LIVE BOOKINGS
def get_pnr_status(pnr, user_id):
    with get_connection() as connection:
        return connection.execute("""
            SELECT
                pnr, train_name, passenger_name, seats,
                total_fare, status, journey_date,
                departure, arrival, source, destination,
                1 AS demo_only
            FROM live_demo_bookings
            WHERE pnr = ? AND user_id = ?

            UNION ALL

            SELECT
                b.pnr, t.name, b.passenger_name, b.seats,
                b.total_fare, b.status, NULL, NULL, NULL,
                t.source, t.destination, 0
            FROM bookings b
            JOIN trains t ON b.train_id = t.id
            WHERE b.pnr = ? AND b.user_id = ?

            LIMIT 1
        """, (pnr, user_id, pnr, user_id)).fetchone()


# LIVE BOOKING CANCELLATION
def cancel_live_demo_ticket(pnr, user_id):
    with get_connection() as connection:
        cursor = connection.execute("""
            UPDATE live_demo_bookings
            SET status = 'CANCELLED'
            WHERE pnr = ? AND user_id = ? AND status = 'CONFIRMED'
        """, (pnr, user_id))

        if cursor.rowcount == 0:
            raise LookupError("Booking not found or already cancelled.")

    return True
