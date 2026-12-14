# RailEase – Train Ticket Booking & Live Train Status System

**A Flask-based train ticket booking and railway information demo web application.**

[![Live Demo](https://img.shields.io/badge/Live-Demo-success)](https://railease-86cf.onrender.com/)
[![Python](https://img.shields.io/badge/Python-3-blue)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-Web%20Framework-black)](https://flask.palletsprojects.com/)
[![SQLite](https://img.shields.io/badge/Database-SQLite-lightgrey)](https://www.sqlite.org/)

## Live Application

**Website:** https://railease-86cf.onrender.com/

**GitHub Repository:** https://github.com/atuld8481/RailEase

## About the Project

RailEase is a train ticket booking and railway information demo application developed using Python, Flask, SQLite, HTML, CSS, and JavaScript.

It provides a simple interface for users to search trains, manage demo bookings, check PNR status, and view train running information.

## Features

- User registration and secure login with hashed passwords.
- Train search by source and destination.
- Train details, seat availability, and fare display.
- Demo ticket booking with PNR generation.
- Personal booking dashboard.
- PNR status lookup using PNR number.
- Ticket cancellation.
- Live train running status using an external API.
- Automatic live status refresh.
- Tatkal booking countdown planner for AC and non-AC classes.
- Responsive user interface for desktop and mobile devices.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, Flask |
| Database | SQLite |
| Frontend | HTML, CSS, JavaScript |
| API Integration | Requests |
| Production Server | Gunicorn |
| Hosting | Render |
| Version Control | Git, GitHub |

## Project Structure

```text
RailEase/
├── app.py
├── booking.py
├── database.py
├── requirements.txt
├── Procfile
├── README.md
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   └── pnr_status.html
└── static/
    └── style.css
```

## Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/atuld8481/RailEase.git
cd RailEase
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the secret key

Set a secure environment variable named `SECRET_KEY` before running the application.

### 5. Start the application

```bash
python app.py
```

Open your browser:

http://127.0.0.1:5000

The SQLite database and sample train records are initialized automatically when the application starts.

## Deployment

RailEase is deployed on Render using Gunicorn.

- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`
- Production secret: Configured through the Render environment variables.

## Important Disclaimer

RailEase is an educational and portfolio demonstration project.

- It does not provide actual IRCTC ticket reservations.
- Bookings and generated PNR numbers are demo records.
- No real railway inventory or payment gateway is connected.
- Live train information depends on the availability and accuracy of the external API.
- Tatkal countdown is an informational planner, not a guarantee of ticket availability.

## Future Improvements

- Persistent production database.
- Improved authentication and CSRF protection.
- Automated testing and error monitoring.
- Enhanced real-time train information.
- Improved booking and notification workflows.

---

**Developed as a learning and portfolio project using Python, Flask, SQLite, HTML, CSS, and JavaScript.**
