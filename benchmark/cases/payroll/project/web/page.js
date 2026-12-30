import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { renderForms, renderMessage, renderRun, renderSlip } from "./render.js";

/** Takes a submit event, gives the trimmed values of its form fields by name. */
export function readForm(event) {
  event.preventDefault?.();
  const fields = {};
  for (const [name, input] of Object.entries(event.target)) {
    fields[name] = String(input.value ?? "").trim();
  }
  return fields;
}

/** Takes a `send` function, gives the HTML of the page when it is opened. */
export async function onOpen(send) {
  const answer = await send({ action: "workers" });
  return answer.ok ? renderForms(answer.workers) : renderMessage(answer);
}

/** "Save hours" button: takes the event and `send`, gives the message to show. */
export async function onSaveHours(event, send) {
  const { worker, date, hours } = readForm(event);
  return renderMessage(await send({ action: "save_hours", worker, date, hours }));
}

/** "Run payroll" button: takes the event and `send`, gives the pay table or a message. */
export async function onRunPayroll(event, send) {
  const { date } = readForm(event);
  const answer = await send({ action: "run", date });
  return answer.ok ? renderRun(answer) : renderMessage(answer);
}

/** "Show payslip" button: takes the event and `send`, gives the payslip or a message. */
export async function onShowPayslip(event, send) {
  const { worker, date } = readForm(event);
  const answer = await send({ action: "payslip", worker, date });
  return answer.ok ? renderSlip(answer) : renderMessage(answer);
}

/** "Change rate" button: takes the event and `send`, gives the message to show. */
export async function onChangeRate(event, send) {
  const { worker, rate } = readForm(event);
  return renderMessage(await send({ action: "change_rate", worker, rate }));
}

const MAIN = fileURLToPath(new URL("../server/main.py", import.meta.url));

/** Takes the database path, gives a `send(body)` function that returns the server's answer. */
export function makeSender(dbPath) {
  return async (body) => {
    const run = spawnSync("python3", [MAIN, dbPath], { input: JSON.stringify(body), encoding: "utf8" });
    if (run.status !== 0) {
      return { ok: false, message: "Something went wrong on the server." };
    }
    return JSON.parse(run.stdout);
  };
}
