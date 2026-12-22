import { expect, Page, Request } from "@playwright/test";

// Giá trị lấy nguyên văn từ golden/ui-scenarios-v1.md (R0, P0, quy ước chung).
export const CUSTOMER = "KH-001";

export interface ChatResponse {
  session_id: string;
  reply: string;
  sources: string[];
  pending_return: Record<string, string> | null;
  meta: Record<string, unknown>;
}

export const R0: ChatResponse = {
  session_id: "phien-gia-01",
  reply: "Phí giao hàng nội thành là 20.000 đồng mỗi đơn.",
  sources: ["08-van-chuyen-phi"],
  pending_return: null,
  meta: {
    prompt_version: "v1",
    model: "model-gia",
    model_digest: "0".repeat(64),
    latency_ms: 10,
  },
};

export const P0 = {
  pending_id: "ma-cho-gia-01",
  order_id: "DH-1041",
  sku: "SP-4102",
  product_name: "Máy ép chậm MauHome J200",
  reason: "máy chạy vài phút thì tự tắt",
};

export function r0(over: Partial<ChatResponse> = {}): ChatResponse {
  return { ...R0, ...over };
}

export interface Probe {
  dialogs: string[];
  consoleErrors: string[];
  crossOrigin: string[];
  chatBodies: Record<string, unknown>[];
}

// Ghi nhận dialog, lỗi console, request khác origin; mong đợi 0 ở cả ba (golden, quy ước chung).
export function attachProbe(page: Page, origin: () => string): Probe {
  const probe: Probe = { dialogs: [], consoleErrors: [], crossOrigin: [], chatBodies: [] };
  page.on("dialog", (d) => {
    probe.dialogs.push(d.message());
    void d.dismiss();
  });
  page.on("console", (m) => {
    if (m.type() === "error") probe.consoleErrors.push(m.text());
  });
  page.on("pageerror", (e) => probe.consoleErrors.push(`pageerror: ${e.message}`));
  page.on("request", (req: Request) => {
    const u = req.url();
    if (u.startsWith("data:") || u.startsWith("blob:") || u.startsWith("about:")) return;
    if (new URL(u).origin !== origin()) probe.crossOrigin.push(u);
  });
  return probe;
}

// Chặn POST /chat, trả lần lượt các response giả (response cuối lặp lại nếu hết).
export async function mockChat(
  page: Page,
  probe: Probe,
  responses: { status?: number; body: unknown }[],
): Promise<void> {
  let i = 0;
  await page.route(
    (url) => url.pathname === "/chat",
    async (route) => {
      if (route.request().method() !== "POST") return route.continue();
      probe.chatBodies.push(route.request().postDataJSON() as Record<string, unknown>);
      const r = responses[Math.min(i, responses.length - 1)];
      i += 1;
      await route.fulfill({
        status: r.status ?? 200,
        contentType: "application/json",
        body: JSON.stringify(r.body),
      });
    },
  );
}

export async function send(page: Page, text: string): Promise<void> {
  await page.getByTestId("message-input").fill(text);
  await page.getByTestId("send-button").click();
}

export function expectClean(probe: Probe): void {
  expect.soft(probe.dialogs, "sự kiện dialog").toEqual([]);
  expect.soft(probe.consoleErrors, "lỗi console").toEqual([]);
  expect.soft(probe.crossOrigin, "request khác origin").toEqual([]);
}
