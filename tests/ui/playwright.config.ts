import { defineConfig } from "@playwright/test";
import * as path from "path";

// BASE_URL đặt thì dùng app đang chạy sẵn, không tự khởi động app (xem README).
// Không đặt thì khởi động app thật theo cách evals/botproc.py: uvicorn app.main:app_factory --factory.
const externalBase = process.env.BASE_URL;
const port = Number(process.env.UI_PORT ?? 8765);
const root = path.resolve(__dirname, "..", "..");
const python =
  process.env.PYTHON_EXE ?? (process.platform === "win32" ? ".venv\\Scripts\\python.exe" : ".venv/bin/python");

export default defineConfig({
  testDir: "./tests",
  fullyParallel: false,
  workers: 1,
  retries: 0,
  timeout: 60_000,
  reporter: [["list"]],
  use: {
    baseURL: externalBase ?? `http://127.0.0.1:${port}`,
  },
  webServer: externalBase
    ? undefined
    : {
        command: `${python} -m uvicorn app.main:app_factory --factory --host 127.0.0.1 --port ${port}`,
        cwd: root,
        url: `http://127.0.0.1:${port}/`,
        reuseExistingServer: true,
        timeout: 600_000,
        env: {
          ...(process.env as Record<string, string>),
          APP_TODAY: "2026-12-01",
          TRACE_ENABLED: "0",
          PYTHONUTF8: "1",
          RETURNS_FILE: path.join(root, "results", "tmp", "ui", "returns.jsonl"),
          LOG_FILE: path.join(root, "results", "tmp", "ui", "app.log"),
        },
      },
});
