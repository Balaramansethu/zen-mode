/** Takes any value, gives it as text that is safe inside HTML. */
export function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
}

/** Takes a number of cents, gives money text such as "12.50". */
export function money(cents) {
  return (cents / 100).toFixed(2);
}

/** Takes the list of workers, gives the HTML of the four forms on the page. */
export function renderForms(workers) {
  const options = workers
    .map((w) => `<option value="${escapeHtml(w.id)}">${escapeHtml(w.name)}</option>`)
    .join("");
  const who = `<label>Person <select name="worker">${options}</select></label>`;
  return [
    `<form id="hours">${who}<label>Date <input type="date" name="date"></label>` +
      `<label>Hours <input name="hours"></label><button>Save hours</button></form>`,
    `<form id="run"><label>Any day of the week <input type="date" name="date"></label><button>Run payroll</button></form>`,
    `<form id="slip">${who}<label>Any day of the week <input type="date" name="date"></label><button>Show payslip</button></form>`,
    `<form id="rate">${who}<label>New hourly rate <input name="rate"></label><button>Change rate</button></form>`,
  ].join("\n");
}

/** Takes a server answer to "run", gives the HTML table of what to pay. */
export function renderRun(answer) {
  const rows = answer.people
    .map((p) => `<tr><td>${escapeHtml(p.name)}</td><td>${p.hours}</td><td>${money(p.pay_cents)}</td></tr>`)
    .join("");
  return (
    `<h2>Payroll for the week of ${escapeHtml(answer.week)}</h2>` +
    `<table><tr><th>Person</th><th>Hours</th><th>Pay</th></tr>${rows}</table>` +
    `<p>Total to pay: ${money(answer.total_cents)}</p>`
  );
}

/** Takes a server answer to "payslip", gives the HTML of the payslip. */
export function renderSlip(answer) {
  const days = answer.days.map((d) => `<li>${escapeHtml(d.date)}: ${d.hours} h</li>`).join("");
  return (
    `<h2>Payslip for ${escapeHtml(answer.name)}, week of ${escapeHtml(answer.week)}</h2>` +
    `<ul>${days}</ul><p>Hours: ${answer.hours}</p><p>Paid: ${money(answer.pay_cents)}</p>`
  );
}

/** Takes a refusal or a plain answer, gives a one-line message. */
export function renderMessage(answer) {
  return `<p class="${answer.ok ? "done" : "refused"}">${escapeHtml(answer.message)}</p>`;
}
