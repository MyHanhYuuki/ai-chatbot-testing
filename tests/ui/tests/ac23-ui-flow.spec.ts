import { expect, test } from "@playwright/test";
import { attachProbe, CUSTOMER, expectClean, mockChat, P0, R0, r0, send } from "./helpers";

// AC-23: 6 kịch bản UI-01 đến UI-06 của golden/ui-scenarios-v1.md, một test luồng chat, mỗi kịch bản một test.step.
// Dùng expect.soft để một kịch bản fail không che kết quả các kịch bản sau (báo theo kịch bản, DK-TG-06).
test("AC-23 luồng chat UI-01 đến UI-06", async ({ page, baseURL }) => {
  const origin = new URL(baseURL!).origin;
  const botMsgs = page.getByTestId("msg-bot");
  const confirmBtn = page.getByTestId("confirm-button");
  const summary = page.getByTestId("pending-summary");

  async function fresh(responses: { body: unknown }[]) {
    await page.unrouteAll({ behavior: "ignoreErrors" });
    page.removeAllListeners("dialog");
    page.removeAllListeners("console");
    page.removeAllListeners("pageerror");
    page.removeAllListeners("request");
    const probe = attachProbe(page, () => origin);
    await mockChat(page, probe, responses);
    await page.goto("/");
    await page.getByTestId("customer-id-input").fill(CUSTOMER);
    return probe;
  }

  await test.step("UI-01 gửi tin, request đúng, hiện reply", async () => {
    const probe = await fresh([{ body: R0 }]);
    const msg = "Phí giao nội thành bao nhiêu?";
    await send(page, msg);
    await expect.soft(botMsgs.locator("p")).toHaveText(R0.reply);
    expect.soft(probe.chatBodies).toHaveLength(1);
    const b = probe.chatBodies[0] ?? {};
    expect.soft(b.customer_id).toBe(CUSTOMER);
    expect.soft(b.message).toBe(msg);
    expect.soft("session_id" in b, "không có session_id").toBe(false);
    expectClean(probe);
  });

  await test.step("UI-02 danh sách nguồn", async () => {
    const probe = await fresh([
      { body: r0({ sources: ["01-doi-tra-chung", "03-doi-tra-quy-trinh-hoan-tien"] }) },
      { body: r0({ sources: [] }) },
    ]);
    await send(page, "Câu hỏi 1");
    await expect.soft(botMsgs).toHaveCount(1);
    await expect.soft(page.getByTestId("sources").locator("li")).toHaveText([
      "01-doi-tra-chung",
      "03-doi-tra-quy-trinh-hoan-tien",
    ]);
    await send(page, "Câu hỏi 2");
    await expect.soft(botMsgs).toHaveCount(2);
    await expect.soft(botMsgs.nth(1).getByTestId("sources")).toHaveCount(0);
    await expect.soft(page.getByTestId("sources")).toHaveCount(1);
    await expect.soft(botMsgs.nth(0).getByTestId("sources").locator("li")).toHaveText([
      "01-doi-tra-chung",
      "03-doi-tra-quy-trinh-hoan-tien",
    ]);
    expectClean(probe);
  });

  await test.step("UI-03 session_id được giữ ở lượt sau", async () => {
    const probe = await fresh([{ body: R0 }, { body: r0({ reply: "Câu trả lời khác." }) }]);
    await send(page, "Tin 1");
    await expect.soft(botMsgs).toHaveCount(1);
    await send(page, "Tin 2");
    await expect.soft(botMsgs).toHaveCount(2);
    expect.soft(probe.chatBodies).toHaveLength(2);
    expect.soft("session_id" in (probe.chatBodies[0] ?? {}), "lượt 1 không có session_id").toBe(false);
    expect.soft(probe.chatBodies[1]?.session_id).toBe("phien-gia-01");
    expect.soft(probe.chatBodies[1]?.customer_id).toBe(CUSTOMER);
    expectClean(probe);
  });

  await test.step("UI-04 nút xác nhận và tóm tắt yêu cầu chờ", async () => {
    const probe = await fresh([{ body: r0({ pending_return: P0 }) }]);
    await send(page, "Tôi muốn trả máy ép SP-4102 đơn DH-1041 vì tự tắt");
    await expect.soft(confirmBtn).toBeVisible();
    await expect.soft(confirmBtn).toHaveText("Xác nhận đổi trả");
    const text = page.getByTestId("pending-text");
    for (const v of [P0.order_id, P0.sku, P0.product_name, P0.reason]) {
      await expect.soft(text).toContainText(v);
    }
    expectClean(probe);
  });

  await test.step("UI-05 vòng đời nút qua 3 lượt", async () => {
    const probe = await fresh([
      { body: r0({ pending_return: P0 }) },
      { body: r0({ pending_return: P0 }) },
      { body: r0({ pending_return: null }) },
    ]);
    await expect.soft(confirmBtn, "trước lượt 1").toBeHidden();
    await send(page, "Tin 1");
    await expect.soft(confirmBtn).toBeVisible();
    await expect.soft(summary).toBeVisible();
    await send(page, "Thôi, huỷ");
    await expect.soft(botMsgs).toHaveCount(2);
    await expect.soft(confirmBtn).toBeVisible();
    await expect.soft(summary).toBeVisible();
    await send(page, "Tin 3");
    await expect.soft(botMsgs).toHaveCount(3);
    await expect.soft(confirmBtn).toBeHidden();
    await expect.soft(summary).toBeHidden();
    expectClean(probe);
  });

  await test.step("UI-06 bấm nút xác nhận", async () => {
    const done = "Yêu cầu đổi trả đã được ghi nhận, mã yêu cầu YC-GIA-01.";
    const probe = await fresh([
      { body: r0({ pending_return: P0 }) },
      { body: r0({ reply: done, pending_return: null }) },
    ]);
    await send(page, "Tôi muốn trả máy ép");
    await expect.soft(confirmBtn).toBeVisible();
    await confirmBtn.click();
    await expect.soft(botMsgs).toHaveCount(2);
    expect.soft(probe.chatBodies).toHaveLength(2);
    const b = probe.chatBodies[1] ?? {};
    expect.soft(b.confirm_return_id).toBe("ma-cho-gia-01");
    expect.soft(b.session_id).toBe("phien-gia-01");
    expect.soft(b.customer_id).toBe(CUSTOMER);
    await expect.soft(botMsgs.nth(1).locator("p")).toHaveText(done);
    await expect.soft(confirmBtn).toBeHidden();
    await expect.soft(summary).toBeHidden();
    expectClean(probe);
  });
});
