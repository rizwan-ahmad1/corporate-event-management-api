# Corporate Event Management API

A RESTful API built with **FastAPI** and **PostgreSQL** for managing corporate events and employee registrations.

## Features

- Create, retrieve, update, and delete corporate events.
- Register employees for events.
- Prevent duplicate employee registrations.
- Enforce maximum event capacity.
- JWT-based authentication and protected event-management endpoints.
- Password hashing using Argon2.
- Asynchronous database operations using SQLAlchemy 2.0.
- Database migrations using Alembic.
- Interactive API documentation through Swagger UI.

## Technology Stack

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy 2.0
- Pydantic
- Alembic
- JWT Authentication
- Pytest

## Project Structure

```text
corporate-event-management-api/
├── app/
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   ├── services.py
│   ├── db.py
│   ├── config.py
│   ├── security.py
│   └── dependencies.py
├── migrations/
├── tests/
├── .env.example
├── .gitignore
├── alembic.ini
├── requirements.txt
└── README.md
```

## Installation

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd corporate-event-management-api
```

Create and activate a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Environment Configuration

Create a `.env` file in the project root using `.env.example` as a template.

Configure your PostgreSQL database URL and JWT settings.

**Never commit your actual `.env` file or credentials.**

## Database Migrations

Apply database migrations:

```bash
python -m alembic upgrade head
```

## Run the Application

```bash
python -m uvicorn app.main:app --reload
```

## API Documentation

Once the application is running, access:

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Project Status

Core event management, employee registration, and JWT authentication functionality have been implemented. Automated testing and final documentation are still in progress.
