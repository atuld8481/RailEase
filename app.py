import os

import requests
from functools import wraps
from flask import (
    Flask, render_template, request, redirect,
    url_for, flash, session, jsonify
)
from werkzeug.security import generate_password_hash, check_password_hash

from database import initialize_database, get_connection
from booking import (
    search_trains,
    book_ticket,
    cancel_ticket,
    cancel_live_demo_ticket,
    get_pnr_status,
    search_live_trains,
    book_live_demo_ticket
)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "local-development-only-change-me")

STATION_API = "https://lokox.devh.in/api/v1/search/station"

initialize_database()


def login_required(route):
    @wraps(route)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login first.", "error")
            return redirect(url_for("login"))
        return route(*args, **kwargs)
    return wrapper


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/stations")
def api_stations():
    query = request.args.get("q", "").strip()

    if len(query) < 2:
        return jsonify([])

    try:
        response = requests.get(
            STATION_API,
            params={"q": query},
            timeout=20
        )
        response.raise_for_status()
        data = response.json()

        return jsonify(data if isinstance(data, list) else data.get("stations", []))

    except requests.RequestException:
        return jsonify({"error": "Station search temporarily unavailable."}), 502


@app.route("/api/trains")
def api_trains():
    source = request.args.get("from", "").strip().upper()
    destination = request.args.get("to", "").strip().upper()
    journey_date = request.args.get("date", "").strip()

    if not source or not destination or not journey_date:
        return jsonify({"error": "Please provide source, destination and date."}), 400

    try:
        trains = search_live_trains(source, destination, journey_date)

        formatted_trains = []

        for train in trains:
            formatted_trains.append({
                **train,
                "departure": train.get("dep_time"),
                "arrival": train.get("arr_time"),
                "duration": train.get("duration"),
                "distance_km": train.get("distance_km")
            })

        return jsonify({
            "count": len(formatted_trains),
            "date": journey_date,
            "from": source,
            "to": destination,
            "trains": formatted_trains
        })

    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    except requests.RequestException:
        return jsonify({"error": "Train service temporarily unavailable."}), 502

    except Exception:
        app.logger.exception("Train search failed")
        return jsonify({"error": "Unable to search trains."}), 500


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or not password:
            flash("All fields are required.", "error")
            return redirect(url_for("register"))

        with get_connection() as connection:
            existing = connection.execute(
                "SELECT id FROM users WHERE email = ?", (email,)
            ).fetchone()

            if existing:
                flash("Email already registered.", "error")
                return redirect(url_for("register"))

            connection.execute("""
                INSERT INTO users (name, email, password_hash)
                VALUES (?, ?, ?)
            """, (name, email, generate_password_hash(password)))

        flash("Registration successful. Please login.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        with get_connection() as connection:
            user = connection.execute(
                "SELECT * FROM users WHERE email = ?", (email,)
            ).fetchone()

        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            flash("Login successful.", "success")
            return redirect(url_for("dashboard"))

        flash("Invalid email or password.", "error")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/book/<int:train_id>", methods=["POST"])
@login_required
def book(train_id):
    try:
        passenger_name = request.form.get("passenger_name", "").strip()
        seats = int(request.form.get("seats", 1))

        result = book_ticket(
            session["user_id"], train_id, passenger_name, seats
        )
        flash("Demo ticket booked. PNR: " + str(result), "success")

    except (ValueError, LookupError) as error:
        flash(str(error), "error")

    return redirect(url_for("dashboard"))


@app.route("/live-book/<train_number>", methods=["POST"])
@login_required
def live_book(train_number):
    try:
        result = book_live_demo_ticket(
            session["user_id"],
            train_number,
            request.form.get("source_code", ""),
            request.form.get("destination_code", ""),
            request.form.get("journey_date", ""),
            request.form.get("passenger_name", ""),
            request.form.get("age", 18),
            request.form.get("seats", 1)
        )

        flash(
            "Demo booking confirmed! PNR: "
            + result["pnr"]
            + " | Fare: ₹"
            + str(result["total_fare"]),
            "success"
        )

    except (ValueError, LookupError) as error:
        flash(str(error), "error")

    except requests.RequestException:
        flash("Train API unavailable. Booking not completed.", "error")

    return redirect(url_for("dashboard"))


@app.route("/dashboard")
@login_required
def dashboard():
    with get_connection() as connection:
        old_bookings = connection.execute("""
            SELECT b.*, t.name AS train_name,
                   NULL AS journey_date, NULL AS departure,
                   NULL AS arrival, 0 AS demo_only
            FROM bookings b
            JOIN trains t ON b.train_id = t.id
            WHERE b.user_id = ?
        """, (session["user_id"],)).fetchall()

        live_bookings = connection.execute("""
            SELECT *, 1 AS demo_only
            FROM live_demo_bookings
            WHERE user_id = ?
        """, (session["user_id"],)).fetchall()

    bookings = sorted(
        list(old_bookings) + list(live_bookings),
        key=lambda item: item["created_at"],
        reverse=True
    )

    return render_template("dashboard.html", bookings=bookings)


@app.route("/pnr-status", methods=["GET", "POST"])
def pnr_status():
    booking = None

    if request.method == "POST":
        if "user_id" not in session:
            flash("Please login to check your PNR.", "error")
            return redirect(url_for("login"))

        pnr = request.form.get("pnr", "").strip()

        if not pnr.isdigit() or len(pnr) != 10:
            flash("Please enter a valid 10-digit PNR number.", "error")
        else:
            booking = get_pnr_status(pnr, session["user_id"])

            if not booking:
                flash("No booking found for this PNR.", "error")

    return render_template("pnr_status.html", booking=booking)


@app.route("/cancel/<pnr>", methods=["POST"])
@login_required
def cancel(pnr):
    try:
        with get_connection() as connection:
            live = connection.execute("""
                SELECT pnr FROM live_demo_bookings
                WHERE pnr = ? AND user_id = ?
            """, (pnr, session["user_id"])).fetchone()

            old = connection.execute("""
                SELECT pnr FROM bookings
                WHERE pnr = ? AND user_id = ?
            """, (pnr, session["user_id"])).fetchone()

        if live:
            cancel_live_demo_ticket(pnr, session["user_id"])
        elif old:
            cancel_ticket(pnr)
        else:
            raise LookupError("Booking not found.")

        flash("Ticket cancelled successfully.", "success")

    except LookupError as error:
        flash(str(error), "error")

    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    app.run(debug=False)
