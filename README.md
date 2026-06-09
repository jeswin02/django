# Django REST Auth Backend

Production-ready Django 5 backend scaffold with DRF, JWT authentication, a custom user model, CORS, OpenAPI docs, and tests.

## Requirements

- Python 3.12+
- Django 5.x
- SQLite for local development

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

On macOS/Linux, use `source .venv/bin/activate` and `cp .env.example .env`.

The API runs at:

- API base: `http://127.0.0.1:8000/api/v1/`
- Swagger UI: `http://127.0.0.1:8000/api/docs/`
- OpenAPI schema: `http://127.0.0.1:8000/api/schema/`

## Tests

```bash
python manage.py test
```

## Endpoints

| Method | URL | Auth | Description |
| --- | --- | --- | --- |
| POST | `/api/v1/auth/register/` | No | Create a user and return JWT tokens |
| POST | `/api/v1/auth/login/` | No | Login with email and password |
| POST | `/api/v1/auth/logout/` | Yes | Blacklist a refresh token |
| POST | `/api/v1/auth/token/refresh/` | No | Refresh access token |
| GET | `/api/v1/auth/profile/` | Yes | Retrieve authenticated user |
| PATCH | `/api/v1/auth/profile/` | Yes | Update authenticated user |
| POST | `/api/v1/auth/password/change/` | Yes | Change password |
| POST | `/api/v1/auth/password/reset/` | No | Request password reset email |
| POST | `/api/v1/auth/password/reset/confirm/` | No | Confirm password reset |

## Sample Requests

### Register

```bash
curl -X POST http://127.0.0.1:8000/api/v1/auth/register/ ^
  -H "Content-Type: application/json" ^
  -d "{\"email\":\"jane@example.com\",\"username\":\"jane\",\"password\":\"StrongPass123!\",\"password_confirm\":\"StrongPass123!\",\"first_name\":\"Jane\",\"last_name\":\"Doe\"}"
```

Response:

```json
{
  "success": true,
  "message": "Registration successful.",
  "data": {
    "user": {
      "id": 1,
      "email": "jane@example.com",
      "username": "jane",
      "first_name": "Jane",
      "last_name": "Doe",
      "is_active": true,
      "created_at": "2026-06-09T10:00:00Z",
      "updated_at": "2026-06-09T10:00:00Z"
    },
    "tokens": {
      "refresh": "eyJ...",
      "access": "eyJ..."
    }
  },
  "errors": null
}
```

### Login

```bash
curl -X POST http://127.0.0.1:8000/api/v1/auth/login/ ^
  -H "Content-Type: application/json" ^
  -d "{\"email\":\"jane@example.com\",\"password\":\"StrongPass123!\"}"
```

### Profile

```bash
curl http://127.0.0.1:8000/api/v1/auth/profile/ ^
  -H "Authorization: Bearer <access_token>"
```

### Password Change

```bash
curl -X POST http://127.0.0.1:8000/api/v1/auth/password/change/ ^
  -H "Authorization: Bearer <access_token>" ^
  -H "Content-Type: application/json" ^
  -d "{\"old_password\":\"StrongPass123!\",\"new_password\":\"NewStrongPass123!\",\"new_password_confirm\":\"NewStrongPass123!\"}"
```

### Password Reset Request

```bash
curl -X POST http://127.0.0.1:8000/api/v1/auth/password/reset/ ^
  -H "Content-Type: application/json" ^
  -d "{\"email\":\"jane@example.com\"}"
```

The reset UID and token are printed by the console email backend during development.

### Password Reset Confirm

```bash
curl -X POST http://127.0.0.1:8000/api/v1/auth/password/reset/confirm/ ^
  -H "Content-Type: application/json" ^
  -d "{\"uid\":\"<uidb64>\",\"token\":\"<token>\",\"new_password\":\"ResetPass123!\",\"new_password_confirm\":\"ResetPass123!\"}"
```
