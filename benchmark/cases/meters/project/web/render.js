/** Takes any value, gives it as text that is safe inside HTML. */
export function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
}

/** Takes litres, gives cubic metres text such as "8.400". */
export function cubicMetres(litres) {
  return (litres / 1000).toFixed(3);
}

/** Takes the list of flats, gives the HTML of the two forms. */
export function renderForms(flats) {
  const options = flats
    .map((f) => `<option value="${escapeHtml(f.id)}">${escapeHtml(f.name)}</option>`)
    .join("");
  return [
    `<form id="reading"><label>Flat <select name="flat">${options}</select></label>` +
      `<label>Month <input type="month" name="month"></label><label>Meter number <input name="reading"></label>` +
      `<label>Note <input name="note"></label><button>Send reading</button></form>`,
    `<form id="report"><label>Month <input type="month" name="month"></label><button>Make report</button></form>`,
  ].join("\n");
}

/** Takes one report line, gives its table row. */
export function renderRow(line) {
  const figures =
    line.used_litres === null
      ? `<td colspan="2">Cannot be worked out: no reading for ${escapeHtml(line.missing.join(" and "))}</td>`
      : `<td>${cubicMetres(line.used_litres)}</td><td>${(line.charge_cents / 100).toFixed(2)}</td>`;
  return `<tr><td>${escapeHtml(line.name)}</td>${figures}<td style="white-space:pre-wrap">${escapeHtml(line.note)}</td></tr>`;
}

/** Takes a server answer to "report", gives the HTML of the report. */
export function renderReport(answer) {
  let total = `Total: ${(answer.total_cents / 100).toFixed(2)}`;
  if (answer.missing_count === answer.lines.length) {
    total = "No total: no flat could be worked out.";
  } else if (answer.missing_count > 0) {
    total += ` (incomplete: ${answer.missing_count} flat(s) could not be worked out)`;
  }
  return (
    `<h2>Water report for ${escapeHtml(answer.month)}</h2>` +
    `<table><tr><th>Flat</th><th>Used (cubic metres)</th><th>Charge</th><th>Note</th></tr>` +
    `${answer.lines.map(renderRow).join("")}</table><p>${total}</p>`
  );
}

/** Takes a refusal or a plain answer, gives a one-line message. */
export function renderMessage(answer) {
  return `<p class="${answer.ok ? "done" : "refused"}">${escapeHtml(answer.message)}</p>`;
}
