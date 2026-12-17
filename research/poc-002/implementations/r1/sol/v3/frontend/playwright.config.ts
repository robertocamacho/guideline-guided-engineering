import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./e2e",
  fullyParallel: false,
  workers: 1,
  use: { baseURL: "http://127.0.0.1:8765", headless: true },
  webServer: {
    command: "uv run --project .. python e2e/server.py",
    url: "http://127.0.0.1:8765",
    reuseExistingServer: false,
  },
});
