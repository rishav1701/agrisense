import { defineConfig } from "@playwright/test";
import { fileURLToPath } from "node:url";

const python = process.platform === "win32" ? ".venv\\Scripts\\python.exe" : ".venv/bin/python";
const baseURL = "http://127.0.0.1:8765";

export default defineConfig({
  testDir: "./e2e",
  outputDir: "./node_modules/.cache/agrisense-browser-tests",
  reporter: "list",
  use: {
    baseURL,
    browserName: "chromium",
    channel: process.env.PLAYWRIGHT_CHANNEL || undefined,
    screenshot: "only-on-failure",
    actionTimeout: 5000,
  },
  projects: [
    { name: "desktop", use: { viewport: { width: 1440, height: 900 } } },
    { name: "mobile", use: { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true } },
  ],
  webServer: {
    command: `${python} -m uvicorn src.api.main:app --host 127.0.0.1 --port 8765`,
    cwd: fileURLToPath(new URL("../", import.meta.url)),
    url: `${baseURL}/api/health`,
    reuseExistingServer: false,
  },
});
