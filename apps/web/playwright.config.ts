import { defineConfig } from "@playwright/test";

// Keep the local test runner quiet when the host exports a forced colour flag.
process.env.FORCE_COLOR = "0";

const sqlitePath = process.env.FGA_SQLITE_PATH ?? ".fga-playwright.sqlite3";
const pythonCommand = process.env.FGA_PYTHON ?? "python";
const remoteBaseURL = process.env.FGA_E2E_BASE_URL?.trim();
const appToken = process.env.FGA_APP_TOKEN?.trim();

export default defineConfig({
  testDir: "./e2e",
  testIgnore: process.env.FGA_QA_ARTIFACTS ? undefined : "**/visual-audit.spec.ts",
  fullyParallel: false,
  workers: 1,
  retries: 0,
  use: {
    baseURL: remoteBaseURL ?? "http://127.0.0.1:8000",
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
    video: "retain-on-failure",
    ...(appToken ? { extraHTTPHeaders: { Authorization: `Bearer ${appToken}` } } : {})
  },
  ...(remoteBaseURL ? {} : {
    webServer: {
      command: `${pythonCommand} scripts/run_local.py --port 8000`,
      cwd: "../..",
      port: 8000,
      reuseExistingServer: true,
      env: {
        PYTHONPATH: "src",
        FGA_ENVIRONMENT: "test",
        FGA_ROUND_REPOSITORY: "sqlite",
        FGA_SQLITE_PATH: sqlitePath,
        FGA_FRONTEND_DIST: "apps/web/dist"
      }
    }
  })
});
