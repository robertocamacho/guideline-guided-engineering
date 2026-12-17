import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "e2e",
  workers: 1,
  use: { baseURL: "http://127.0.0.1:8765" },
  webServer: {
    command:
      'sh -c \'rm -rf "$TMPDIR/e2e-data" && DATA_DIR="$TMPDIR/e2e-data" HOST=127.0.0.1 PORT=8765 ../start.sh\'',
    url: "http://127.0.0.1:8765/api/rooms",
    reuseExistingServer: false,
    env: { TMPDIR: process.env.TMPDIR ?? "/tmp" },
  },
});
