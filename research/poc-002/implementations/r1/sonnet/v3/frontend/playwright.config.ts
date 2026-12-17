import { tmpdir } from "node:os";
import { join } from "node:path";
import { defineConfig } from "@playwright/test";

const PORT = 8123;
// A fresh data directory per run: the server seeds it from fixtures/seed.json on first start.
const dataDir = join(tmpdir(), `meeting-rooms-e2e-${String(PORT)}`);

export default defineConfig({
  testDir: "e2e",
  fullyParallel: false,
  workers: 1,
  reporter: "list",
  use: { baseURL: `http://127.0.0.1:${String(PORT)}` },
  webServer: {
    command: `rm -rf "${dataDir}" && DATA_DIR="${dataDir}" PORT=${String(PORT)} ./start.sh`,
    cwd: "..",
    url: `http://127.0.0.1:${String(PORT)}/api/rooms`,
    reuseExistingServer: false,
    timeout: 30_000,
  },
});
