# Train Ticket Booking System — Web Application

A learning/portfolio project built with Python, Flask and SQLite. It includes
account registration/login, train search, seat booking, PNR generation,
cancellation, and a personal booking dashboard.

## Features

- Register and log in (passwords are stored as hashes)
- Search trains by source and destination
- View available seats and ticket fare
- Book seats and receive a PNR
- View bookings in a personal dashboard
- Cancel a booking and release its seats
- Use SQLite transactions and conditional updates to reduce double-booking risk

## Tech stack

- Python 3
- Flask
- SQLite
- HTML, CSS, Bootstrap-style responsive layout (custom CSS)

## Run locally

```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000 in your browser.

The database and sample trains are created automatically on first run.

## Project structure

```text
Train-Ticket-Booking-System-Web/
├── app.py
├── database.py
├── booking.py
├── requirements.txt
├── README.md
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   └── dashboard.html
└── static/
    └── style.css
```
# RailEase

A Train Ticket Booking and Live Train Status Demo Web Application.

## Live Demo
https://railease-86cf.onrender.com/

## GitHub Repository
https://github.com/atuld8481/RailEase
## Notes before deployment

This is a demo, not a production railway booking service. Before deploying,
change `app.secret_key`, disable Flask debug mode, add CSRF protection,
rate limiting, email verification, secure cookie settings, tests, and
production-grade database/booking infrastructure. No real railway inventory
or payment gateway is connected.

If this is based on a team/course project, credit collaborators and describe
your own contribution accurately.
