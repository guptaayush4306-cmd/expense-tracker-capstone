# Expense Tracker — Docker Compose Capstone

A full-stack expense tracker with an Nginx frontend, FastAPI backend,
and PostgreSQL database, running in separate Docker containers.

## Features

- Add, view, and delete expenses.
- Display total spending.
- Store expenses in PostgreSQL.
- Preserve database data using a named Docker volume.
- Check service health and inspect container logs.

## Architecture

| Service | Technology | Responsibility |
|---|---|---|
| frontend | HTML, CSS, JavaScript, Nginx | Serve the webpage and proxy API requests |
| backend | Python, FastAPI, Psycopg | Validate requests and perform database operations |
| db | PostgreSQL 16 | Store expenses |

The browser sends requests to Nginx on local port 8082.
Nginx forwards `/api/` requests to `backend:8000`, removing the `/api/`
prefix. The backend connects to PostgreSQL at `db:5432`.

Docker Compose provides the default network for service communication.

## Prerequisites

- Docker Engine running.
- Docker Compose plugin.
- Git.

## Local Setup

Run these commands from the project's root directory.

### 1. Configure environment variables

For a new checkout without an existing `.env` file:

```bash
cp .env.example .env
```

This copies the example configuration into a local configuration file.
Edit `.env` and replace the password placeholder before starting:

```bash
nano .env
```

Do not commit `.env` or real credentials.

### 2. Build and start the application

```bash
docker compose up -d --build
```

Builds the images and starts the services in the background.

### 3. Check service status

```bash
docker compose ps
```

Shows container status, published ports, and health checks.
Allow time for all three services to become healthy.

### 4. Open the application

- Frontend: http://127.0.0.1:8082
- Health through Nginx: http://127.0.0.1:8082/api/health
- Direct backend documentation: http://127.0.0.1:8000/docs

## API Endpoints

These are the backend paths. Browser requests through Nginx use
the `/api` prefix.

| Method | Path | Purpose |
|---|---|---|
| GET | / | API welcome message |
| GET | /health | Check database connectivity |
| POST | /expenses | Create an expense |
| GET | /expenses | List expenses |
| DELETE | /expenses/{expense_id} | Delete an expense |

Example body for creating an expense:

```json
{
  "title": "Lunch",
  "amount": 150.00,
  "category": "Food"
}
```

This creates a food expense of ₹150.

## Logs and Troubleshooting

```bash
docker compose logs --tail=50 backend
```

Shows the latest 50 backend log lines.

```bash
docker compose logs --tail=50 frontend db
```

Shows the latest log lines for Nginx and PostgreSQL.

For a failed request, inspect the relevant logs and verify service health.

## Persistence Test

1. Add an expense through the webpage.
2. Run:

```bash
docker compose down
docker compose up -d
```

The first command removes containers and the project network while
preserving the named volume. The second recreates the containers and
reattaches that volume.

3. Wait for services to become healthy.
4. Refresh the webpage and confirm the expense remains.

Do not use `docker compose down -v` when retaining data:
the `-v` option removes the named volume.

A volume provides persistence; it is not a database backup.

## Operational Notes

- The database has no published host port.
- Frontend and backend ports are bound to localhost for local testing.
- Services use `restart: unless-stopped`.
- Startup dependencies wait for database and backend health checks.
- Health checks report unhealthy status; they do not automatically
  restart unhealthy containers.
- This learning application has no user authentication. Use test data.

## Deployment Status

Local container deployment and persistence testing are complete.
AWS EC2 deployment, public-access verification, and deployment
screenshots are pending.

## AWS Deployment Evidence

- [Container status](evidence/aws-container-status.txt)
- [Health response](evidence/aws-health.json)
- [Service logs](evidence/aws-logs.txt)

![Expense Tracker running on AWS](evidence/aws-application.png)
