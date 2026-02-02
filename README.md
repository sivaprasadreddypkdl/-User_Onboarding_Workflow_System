User Onboarding & Approval Platform

This repository contains a minimal, secure User Onboarding and Approval Platform:

- Backend: FastAPI with JWT auth, password hashing, SQLAlchemy, Celery tasks (Redis).
- Frontend: React admin UI to login and approve/reject pending users.
- Orchestration: Docker + docker-compose with Postgres and Redis.

Features:
- End users self-register and remain in PENDING state until an admin approves or rejects them.
- Admin UI to view pending users and approve/reject.
- Secrets and configuration via environment variables.
- Stateless backend suitable for horizontal scaling; asynchronous workflow via Celery.

Quick start (development):

1. Copy `.env.example` to `.env` and edit values.
2. Run:

```bash
docker-compose up --build
```

3. Backend API: http://localhost:8000
4. Frontend (admin UI): http://localhost:3000

See each folder for details.
