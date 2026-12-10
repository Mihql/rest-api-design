# Task Management API

## Project Overview

A REST API foundation built using FastAPI as part of the Task Management API capstone project.

This project demonstrates the initial application setup, modular routing using `APIRouter`, and dependency injection using FastAPI's `Depends()`.

The application currently includes a health check endpoint, task retrieval endpoints, and a dependency injection demonstration.

## Project Structure

```text
task-management-api/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── routers/
│   │   ├── __init__.py
│   │   └── tasks.py
│   └── core/
│       └── __init__.py
├── tests/
├── requirements.txt
└── README.md
```

### File Responsibilities

- `main.py`: Initializes the FastAPI application and registers routers.
- `routers/tasks.py`: Defines task-related API endpoints and demonstrates dependency injection.
- `core/`: Reserved for future application configuration.
- `tests/`: Contains automated API endpoint tests.
- `requirements.txt`: Lists project dependencies.

## Prerequisites

- Python 3.11 or later.
- pip (Python package installer).
- Git.
- Basic knowledge of Python and REST APIs.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Mihql/rest-api-design.git
cd rest-api-design/my-fastapi-project/task-management-api
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

## Running the Application

```bash
python -m uvicorn app.main:app --reload
```

Application URL: `http://127.0.0.1:8000`

Swagger documentation: `http://127.0.0.1:8000/docs`

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Application health check |
| GET | `/api/v1/tasks` | Retrieve task collection |
| GET | `/api/v1/tasks/{task_id}` | Retrieve task by ID |
| GET | `/api/v1/dependency-test` | Demonstrate dependency injection using `Depends()` |

## Running Tests

Install testing dependencies:

```bash
pip install -r tests/requirements.txt
```

Run automated tests:

```bash
python -m pytest -v
```

Run code quality checks:

```bash
ruff check .
```
