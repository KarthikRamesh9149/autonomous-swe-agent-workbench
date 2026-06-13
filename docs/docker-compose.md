# Docker Compose

The local Compose stack starts PostgreSQL, Redis, FastAPI, and Next.js.

The Dockerfiles are optimized for local development. `.dockerignore` files exclude dependency caches, generated build output, test caches, SQLite files, and `.env` files.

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
