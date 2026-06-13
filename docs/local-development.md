# Local Development

## Setup

```bash
cp .env.example .env
make up
make migrate
make seed
```

Backend: `http://localhost:8000`
Frontend: `http://localhost:3000`

## Troubleshooting

If Python dependencies are missing, install with `python -m pip install -e "backend[dev]"`.

If frontend dependencies are missing, run `npm install` in `frontend`.

If demo repos drift, run `make reset-demo-repos`.

On Windows without Bash, run:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/reset-demo-repos.ps1
```
