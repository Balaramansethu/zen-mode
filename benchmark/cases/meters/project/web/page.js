import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { renderForms, renderMessage, renderReport } from "./render.js";

/** Takes a submit event, gives its field values by name; all but the note are trimmed. */
export function readForm(event) {
  event.preventDefault?.();
  const fields = {};
  for (const [name, input] of Object.entries(event.target)) {
    const value = String(input.value ?? "");
    fields[name] = name === "note" ? value : value.trim();
  }
  return fields;
}

/** Takes a `send` function, gives the HTML of the page when it is opened. */
export async function onOpen(send) {
  const answer = await send({ action: "flats" });
  return answer.ok ? renderForms(answer.flats) : renderMessage(answer);
}

/** "Send reading" button: takes the event and `send`, gives the message to show. */
export async function onSendReading(event, send) {
  const { flat, month, reading, note } = readForm(event);
  return renderMessage(await send({ action: "reading", flat, month, reading, note }));
}

/** "Make report" button: takes the event and `send`, gives the report or a message. */
export async function onMakeReport(event, send) {
  const { month } = readForm(event);
  const answer = await send({ action: "report", month });
  return answer.ok ? renderReport(answer) : renderMessage(answer);
}

const MAIN = fileURLToPath(new URL("../server/main.py", import.meta.url));

/** Takes the data file path, gives a `send(body)` function that returns the server's answer. */
export function makeSender(dataPath) {
  return async (body) => {
    const run = spawnSync("python3", [MAIN, dataPath], { input: JSON.stringify(body), encoding: "utf8" });
    if (run.status !== 0) {
      return { ok: false, message: "Something went wrong on the server." };
    }
    return JSON.parse(run.stdout);
  };
}
