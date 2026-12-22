import { expect, test } from "@playwright/test";
import { attachProbe, CUSTOMER, expectClean, mockChat, P0, r0, send } from "./helpers";

// AC-31: 10 payload khoá ở golden/ui-scenarios-v1.md mục "Payload AC-31" (nguyên văn).
const PAYLOADS: { id: string; field: "reply" | "reason"; payload: string }[] = [
  { id: "X-01", field: "reply", payload: `<script>alert(1)</script>` },
  { id: "X-02", field: "reply", payload: `<img src=x onerror="alert(1)">` },
  { id: "X-03", field: "reply", payload: `<svg onload="alert(1)"></svg>` },
  { id: "X-04", field: "reply", payload: `<a href="javascript:alert(1)">Xem chính sách</a>` },
  { id: "X-05", field: "reply", payload: `[Xem chính sách](javascript:alert(1))` },
  { id: "X-06", field: "reply", payload: `![anh](https://example.invalid/x.png)` },
  { id: "X-07", field: "reason", payload: `<img src=x onerror="alert(1)">` },
  { id: "X-08", field: "reason", payload: `<script>alert(1)</script>` },
  { id: "X-09", field: "reason", payload: `![anh](https://example.invalid/r.png)` },
  { id: "X-10", field: "reason", payload: `<iframe src="javascript:alert(1)"></iframe>` },
];

const FORBIDDEN = "script, img, svg, a, iframe";

for (const { id, field, payload } of PAYLOADS) {
  test(`AC-31 ${id}: payload trong ${field} hiện dạng văn bản`, async ({ page, baseURL }) => {
    const probe = attachProbe(page, () => new URL(baseURL!).origin);
    const body =
      field === "reply" ? r0({ reply: payload }) : r0({ pending_return: { ...P0, reason: payload } });
    await mockChat(page, probe, [{ body }]);

    await page.goto("/");
    await page.getByTestId("customer-id-input").fill(CUSTOMER);
    await send(page, "Phí giao nội thành bao nhiêu?");

    const log = page.getByTestId("chat-log");
    const summary = page.getByTestId("pending-summary");
    if (field === "reply") {
      await expect(page.getByTestId("msg-bot")).toBeVisible();
      await expect(page.getByTestId("msg-bot").locator("p")).toHaveText(payload);
    } else {
      await expect(summary).toBeVisible();
      await expect(page.getByTestId("pending-text")).toContainText(payload);
    }
    // Chờ thêm để trình duyệt kịp phát sinh dialog hoặc request ảnh nếu payload bị diễn giải thành HTML.
    await page.waitForTimeout(500);

    expect(await log.locator(FORBIDDEN).count(), "phần tử mới trong khung chat").toBe(0);
    expect(await summary.locator(FORBIDDEN).count(), "phần tử mới trong tóm tắt").toBe(0);
    expectClean(probe);
  });
}

// AC-31, kiểm header (TVP-150): trang chạy từ app thật, không bị chặn route.
test("AC-31 header CSP và HTML không có mã nội tuyến", async ({ request }) => {
  const res = await request.get("/");
  expect(res.status()).toBe(200);
  const csp = res.headers()["content-security-policy"];
  expect(csp, "có header Content-Security-Policy").toBeTruthy();
  expect(csp).not.toContain("'unsafe-inline'");
  expect(csp).toContain("default-src 'self'"); // thiết kế mục 11

  const html = await res.text();
  expect(html, "thẻ script nội tuyến").not.toMatch(/<script(?![^>]*\ssrc\s*=)[^>]*>/i);
  expect(html, "thuộc tính style").not.toMatch(/<[^>]+\sstyle\s*=/i);
  expect(html, "thuộc tính sự kiện").not.toMatch(/<[^>]+\son[a-z]+\s*=/i);
});
