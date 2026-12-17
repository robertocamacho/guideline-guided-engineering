import { defineConfig, devices } from "@playwright/test";

export default defineConfig({
  testDir: "./e2e",
  fullyParallel: false,
  workers: 1,
  use: {
    baseURL: "http://127.0.0.1:8123",
    trace: "retain-on-failure",
  },
  projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }],
  webServer: {
    command:
      "DATA_DIR=$(mktemp -d -t gather-e2e-XXXXXX) HOST=127.0.0.1 PORT=8123 ../start.sh",
    url: "http://127.0.0.1:8123/api/rooms",
    reuseExistingServer: false,
    timeout: 30000,
  },
});
