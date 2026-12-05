import { tmpdir } from "node:os";
import { join } from "node:path";
import { defineConfig } from "@playwright/test";

/**
 * Records the backup demonstration video: the real interface and API in recorded mode, driven by e2e/demo.video.ts.
 * Build the interface first (`npm run build`). Run: `npx playwright test -c playwright.video.config.ts`.
 * The video (WebM) lands in test-results/; convert it with ffmpeg (-c:v libx264 -pix_fmt yuv420p -crf 23).
 */
const port = Number(process.env.GRANITE_VIDEO_PORT ?? 8032);
const python = process.env.GRANITE_PYTHON ?? "python";

export default defineConfig({
  testDir: "e2e",
  testMatch: /.*\.video\.ts/,
  timeout: 600_000,
  expect: { timeout: 120_000 },
  reporter: "list",
  use: {
    baseURL: `http://127.0.0.1:${port}`,
    viewport: { width: 1600, height: 900 },
    video: { mode: "on", size: { width: 1600, height: 900 } },
    channel: "chrome",
    launchOptions: { slowMo: 120 },
  },
  webServer: {
    command: `"${python}" -m uvicorn granite_api.main:app_from_env --factory --port ${port}`,
    cwd: "../api",
    url: `http://127.0.0.1:${port}/api/health`,
    timeout: 120_000,
    reuseExistingServer: false,
    env: {
      GRANITE_LLM_MODE: "recorded",
      GRANITE_DB_URL: `sqlite:///${join(tmpdir(), `granite-video-${process.pid}.db`).replace(/\\/g, "/")}`,
      GRANITE_STATIC_DIR: "../web/dist",
      GRANITE_RATE_LIMIT: "0",
      ...(process.env.GRANITE_VIDEO_CASSETTE ? { GRANITE_CASSETTE: process.env.GRANITE_VIDEO_CASSETTE } : {}),
    },
  },
});
