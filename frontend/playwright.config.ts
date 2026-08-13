import { defineConfig, devices } from "@playwright/test";

export default defineConfig({
  testDir: "./tests/e2e",
  timeout: 45_000,
  use: { baseURL: "http://127.0.0.1:3766", trace: "on-first-retry" },
  webServer: [
    {
      command: ".venv/bin/python -m app.db.seed && .venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8766",
      cwd: "../backend",
      url: "http://127.0.0.1:8766/health",
      env: {
        APP_ENV: "local",
        AI_PROVIDER: "mock",
        DATABASE_URL: "sqlite:////tmp/workbench-browser-security.db",
        JWT_SECRET_KEY: "e2e-only-jwt-secret-key-with-at-least-32-characters",
        ENABLE_DEMO_SEED: "true",
        DEMO_SEED_PASSWORD: "e2e-only-password",
        CORS_ORIGINS: "http://127.0.0.1:3766"
      }
    },
    {
      command: "npm run dev -- --hostname 127.0.0.1 --port 3766",
      url: "http://127.0.0.1:3766",
      env: { NEXT_PUBLIC_API_BASE_URL: "http://127.0.0.1:8766" }
    }
  ],
  projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }]
});
