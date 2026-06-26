# Algo Trading Backend

Production-ready FastAPI backend foundation for an algo trading app. This project intentionally excludes broker and trading logic for now.

## Stack

- FastAPI
- PostgreSQL
- SQLAlchemy
- Alembic
- JWT authentication
- Pydantic settings
- Docker and Docker Compose

## Project Structure

```text
app/
  api/
    v1/
      auth.py
    deps.py
    routes.py
  core/
    config.py
    exception_handlers.py
    exceptions.py
    security.py
  db/
    base.py
    session.py
  models/
    user.py
  repositories/
    user.py
  schemas/
    auth.py
    user.py
  main.py
alembic/
  versions/
```

## Local Setup

1. Create an environment file:

```bash
cp .env.example .env
```

2. Start PostgreSQL and the API:

```bash
docker compose up --build
```

3. In another terminal, run migrations:

```bash
docker compose exec api alembic upgrade head
```

4. Open the API:

```text
http://localhost:8000/docs
```

## Development Without Docker

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload
```

On Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
alembic upgrade head
uvicorn app.main:app --reload
```

## API Endpoints

- `GET /health`
- `POST /auth/signup`
- `POST /auth/login`
- `GET /auth/me`
- `POST /api/v1/auth/signup`
- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me`

Login uses OAuth2 password form fields:

- `username`: user email
- `password`: user password

Use the returned bearer token to call `/api/v1/auth/me`.

## Alembic

Create a new migration after changing models:

```bash
alembic revision --autogenerate -m "describe change"
```

Apply migrations:

```bash
alembic upgrade head
```

## Security Notes

- Change `SECRET_KEY` in production.
- Store production secrets outside source control.
- Run the API behind HTTPS in production.
