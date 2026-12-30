import test from "node:test";
import assert from "node:assert/strict";
import { onRunPayroll, onSaveHours, readForm } from "../web/page.js";
import { escapeHtml, money, renderSlip } from "../web/render.js";

const event = (values) => ({
  target: Object.fromEntries(Object.entries(values).map(([k, v]) => [k, { value: v }])),
});

test("readForm trims the fields", () => {
  assert.deepEqual(readForm(event({ hours: " 8 " })), { hours: "8" });
});

test("escapeHtml and money", () => {
  assert.equal(escapeHtml("<a>"), "&#60;a&#62;");
  assert.equal(money(1250), "12.50");
});

test("save hours sends what was typed and shows the answer", async () => {
  let sent;
  const html = await onSaveHours(event({ worker: "w1", date: "2026-12-21", hours: "8" }), async (body) => {
    sent = body;
    return { ok: true, message: "Saved." };
  });
  assert.deepEqual(sent, { action: "save_hours", worker: "w1", date: "2026-12-21", hours: "8" });
  assert.match(html, /Saved\./);
});

test("run payroll shows people and total", async () => {
  const html = await onRunPayroll(event({ date: "2026-12-21" }), async () => ({
    ok: true,
    week: "2026-12-21",
    people: [{ name: "Ann", hours: 8, pay_cents: 8000 }],
    total_cents: 8000,
  }));
  assert.match(html, /Ann<\/td><td>8<\/td><td>80\.00/);
  assert.match(html, /Total to pay: 80\.00/);
});

test("payslip shows days and pay", () => {
  const html = renderSlip({ name: "Ann", week: "w", days: [{ date: "d", hours: 8 }], hours: 8, pay_cents: 8000 });
  assert.match(html, /d: 8 h/);
  assert.match(html, /Paid: 80\.00/);
});
