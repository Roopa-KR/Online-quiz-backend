# ExHub Quiz System

ExHub is a beginner-friendly, menu-driven console quiz application built with Python and SQLite.

## Features

- User registration and login
- Admin login with predefined credentials
- Role-based access control
- Quiz by subject with 10 random questions
- One question at a time with skip support
- Score, correct/wrong counts, and feedback summary
- Admin user management
- Admin question management
- Account deletion request flow for users

## Default Credentials

- Admin email: `admin@exhub.com`
- Admin password: `Admin@123`
- Demo user email: `user@exhub.com`
- Demo user password: `User@123`

## Project Structure

- `main.py` - application entry point
- `db/` - database connection and initialization
- `models/` - OOP classes such as User, Admin, Question, Result
- `services/` - authentication, quiz, admin, and result services
- `utils/` - helper and validation functions
- `sql/` - schema and seed queries

## How to Run

1. Open a terminal in the project folder.
2. Run:

```bash
python main.py
```

This project does not require a virtual environment. A normal Python installation with SQLite support is enough. If you prefer isolation, you can still use a venv.

## Notes

- This version uses SQLite because the requirements explicitly asked for a SQLite database.
- If you want a MySQL version later, the same structure can be adapted to `mysql-connector-python`.
