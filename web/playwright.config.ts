import { defineConfig } from "@playwright/test";

const base_url: string = "http://127.0.0.1:8101";
const python: string = process.platform === "win32" ? ".venv\\Scripts\\python.exe" : ".venv/bin/python";

export default defineConfig({
  testDir: "./tests",
  workers: 1,
  reporter: "list",
  use: {
    baseURL: base_url,
    channel: process.env.MOSAIC_BROWSER ?? "chrome",
    viewport: { width: 1360, height: 900 },
    launchOptions: { args: ["--no-proxy-server"] },
  },
  webServer: {
    cwd: "..",
    command: `${python} manage.py runserver 127.0.0.1:8101 --noreload`,
    url: base_url,
    reuseExistingServer: true,
  },
});
