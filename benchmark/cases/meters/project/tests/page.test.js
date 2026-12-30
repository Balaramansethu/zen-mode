import test from "node:test";
import assert from "node:assert/strict";
import { onSendReading, readForm } from "../web/page.js";
import { escapeHtml, renderReport } from "../web/render.js";

const event = (values) => ({
  target: Object.fromEntries(Object.entries(values).map(([k, v]) => [k, { value: v }])),
});

test("readForm trims all but the note", () => {
  assert.deepEqual(readForm(event({ reading: " 5 ", note: " hi " })), { reading: "5", note: " hi " });
});

test("escapeHtml", () => {
  assert.equal(escapeHtml(`<&">`), "&#60;&#38;&#34;&#62;");
});

test("send reading shows the answer", async () => {
  const values = { flat: "1A", month: "2026-12", reading: "130", note: "ok" };
  let sent;
  const html = await onSendReading(event(values), async (body) => {
    sent = body;
    return { ok: true, message: "Saved." };
  });
  assert.deepEqual(sent, { action: "reading", ...values });
  assert.match(html, /Saved\./);
});

test("report marks what is missing", () => {
  const html = renderReport({
    month: "2026-11",
    total_cents: 250,
    missing_count: 1,
    lines: [
      { name: "A", used_litres: 1000, charge_cents: 250, missing: [], note: "" },
      { name: "B", used_litres: null, charge_cents: null, missing: ["2026-10"], note: "" },
    ],
  });
  assert.match(html, /Cannot be worked out: no reading for 2026-10/);
  assert.match(html, /Total: 2\.50 \(incomplete/);
});
