# Task Management API

## 1. Project Overview

A REST API built using **FastAPI** as part of the Task Management API capstone project.

This project demonstrates:

- FastAPI application setup and modular routing using `APIRouter`.
- Dependency injection using `Depends()`.
- Request validation using Pydantic v2.
- Application configuration using Pydantic Settings.
- Environment variable management using `.env`.
- Automated API testing.

The application currently supports task creation request validation, task retrieval, health checks, and dependency injection demonstrations.

The task collection is currently stored in memory. The POST endpoint validates and returns the submitted task but does not persist it in the collection.

## 2. Project Structure

```text
task-management-api/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── core/
│   │   ├── __init__.py
│   │   └── config.py
│   ├── routers/
│   │   ├── __init__.py
│   │   └── tasks.py
│   └── schemas/
│       └── task.py
├── tests/
├── requirements.txt
└── README.md
```

### File Responsibilities

- `main.py`: Initializes the FastAPI application, loads application settings, and registers routers.
- `routers/tasks.py`: Defines task-related endpoints, the in-memory task collection, and dependency injection.
- `schemas/task.py`: Defines Pydantic request schemas and field validation rules.
- `core/config.py`: Manages application settings and environment variable configuration.
- `tests/`: Contains automated API tests.
- `requirements.txt`: Lists application dependencies.

## 3. Prerequisites

- Python 3.11 or later.
- pip (Python package installer).
- Git.
- Basic knowledge of Python and REST APIs.

## 4. Installation and Setup

### 4.1 Clone the repository

```bash
git clone https://github.com/Mihql/rest-api-design.git
cd rest-api-design/my-fastapi-project/task-management-api
```

### 4.2 Create a virtual environment

```bash
python -m venv .venv
```

### 4.3 Activate the virtual environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 4.4 Install application dependencies

```bash
python -m pip install -r requirements.txt
```

## 5. Environment Configuration

Application settings are managed centrally using **Pydantic Settings**.

The configuration is defined in:

```text
app/core/config.py
```

The `Settings` class inherits from `BaseSettings`, allowing application settings to be loaded from environment variables and the configured `.env` file.

### 5.1 Create the environment file

Create a `.env` file in the project root:

```env
APP_NAME=Task Management API
DEBUG=False
```

### 5.2 Available settings

| Variable | Default | Description |
|---|---|---|
| `APP_NAME` | `Task Management API` | Controls the FastAPI application title. |
| `DEBUG` | `False` | Controls the FastAPI debug setting. |

Environment variables can override the default values defined in the `Settings` class.

The application loads `.env` using UTF-8 encoding.

### 5.3 Security

The `.env` file should not be committed to Git because it may contain sensitive configuration values.

Make sure `.env` is included in `.gitignore`.

## 6. Running the Application

Start the development server:

```bash
python -m uvicorn app.main:app --reload
```

Application URL:

`http://127.0.0.1:8000`

Interactive Swagger documentation:

`http://127.0.0.1:8000/docs`

Alternative API documentation:

`http://127.0.0.1:8000/redoc`

The application title and debug configuration are loaded from the application settings.

## 7. API Endpoints

| Method | Endpoint | Description | Success Status |
|---|---|---|---|
| GET | `/health` | Application health check | 200 |
| POST | `/api/v1/tasks` | Validates and returns submitted task data | 201 |
| GET | `/api/v1/tasks` | Retrieves the task collection | 200 |
| GET | `/api/v1/tasks/{task_id}` | Retrieves a task by ID | 200 |
| GET | `/api/v1/dependency-test` | Demonstrates dependency injection | 200 |

### 7.1 Create a task

**POST** `/api/v1/tasks`

Example request:

```json
{
  "title": "Learn FastAPI",
  "description": "Complete Module 3",
  "completed": false
}
```

Expected response status:

`201 Created`

The endpoint validates the request using the `TaskCreate` schema and returns the submitted task.

**Note:** This endpoint does not currently save the submitted task in the in-memory collection.

### 7.2 Retrieve all tasks

**GET** `/api/v1/tasks`

Returns the existing in-memory task collection.

Example response:

```json
{
  "tasks": [
    {
      "id": 101,
      "title": "Complete Module 3",
      "description": "Finish FastAPI capstone",
      "completed": false
    },
    {
      "id": 102,
      "title": "Learn pytest",
      "description": "Write automated API tests",
      "completed": false
    },
    {
      "id": 103,
      "title": "Complete FE-4",
      "description": "Finish application setup",
      "completed": true
    }
  ]
}
```

### 7.3 Retrieve a task by ID

**GET** `/api/v1/tasks/{task_id}`

Example:

`GET /api/v1/tasks/101`

Returns the matching task.

If the task does not exist, the API returns:

```json
{
  "detail": "Task not found"
}
```

Response status: `404 Not Found`.

## 8. Request Schemas and Validation

Request schemas are defined using Pydantic v2 in:

`app/schemas/task.py`

### 8.1 TaskCreate

Used to validate incoming task creation requests.

| Field | Type | Required | Constraints