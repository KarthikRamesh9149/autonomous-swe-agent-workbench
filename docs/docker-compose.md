# Docker Compose

The local Compose stack starts PostgreSQL, Redis, FastAPI, and Next.js.

The Dockerfiles are optimized for local development. `.dockerignore` files exclude dependency caches, generated build output, test caches, SQLite files, and `.env` files. The frontend Compose service builds and starts Next.js in production mode for stable end-to-end local verification.

Use:

```bash
make up
make down
make logs
```

Run migrations and seed data from a second shell after services are healthy:

```bash
make migrate
make seed
```

If another local app already uses ports 3000 or 8000, override host ports without editing the file:

```powershell
$env:FRONTEND_PORT="3002"
$env:BACKEND_PORT="8002"
$env:NEXT_PUBLIC_API_BASE_URL="http://localhost:8002"
docker compose up --build
```
