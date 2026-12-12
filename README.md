# CarePoint Hospital Management System

A beginner-friendly hospital administration project built with **FastAPI, MySQL, SQLAlchemy, Jinja2, HTML and CSS**.

## Features
- Dashboard with patient, doctor, appointment and unpaid-bill counts
- Patient registration, listing, editing and deletion
- Doctor management and consultation fees
- Appointment creation, status updates and deletion
- Billing creation, payment-status updates and deletion
- Responsive admin dashboard

## 1. Requirements
- Python 3.10+
- MySQL Server running locally
- A MySQL account (the examples use `root`)

## 2. Create the database
Log in to MySQL from Command Prompt:

```cmd
mysql -u root -p
```

Then run:

```sql
CREATE DATABASE hospital_management CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Exit MySQL with `exit`.

## 3. Configure your password
Open `database.py` and replace `YOUR_MYSQL_PASSWORD` with your MySQL root password.

If the password contains URL-reserved characters such as `@`, `/`, `#` or `:`, use a URL-encoded password or set the connection URL using SQLAlchemy's URL.create. Do not share your password.

## 4. Install packages
Open a terminal in this project folder:

```cmd
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
```

## 5. Run the project

```cmd
uvicorn main:app --reload
```

Open this address in your browser:

http://127.0.0.1:8000

The tables are created automatically the first time the application starts.

## Suggested first-use order
1. Add a doctor.
2. Register a patient.
3. Create an appointment.
4. Create a bill for the patient.
5. Update appointment and payment statuses.

## Important notes
- This is an educational starter project, not a production-ready hospital information system.
- It does not include login, role permissions, audit logging, backups, or medical-record privacy controls.
- Do not enter real patient medical information. Add authentication, authorization, secure deployment and privacy safeguards before any real-world use.
- Patient/doctor deletion is blocked when related appointments or bills exist, to avoid broken references.
