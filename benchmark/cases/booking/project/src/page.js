import { HOURS } from './validate.js';

/**
 * Makes text safe to put inside HTML.
 * @param {unknown} text
 * @returns {string}
 */
export function escapeHtml(text) {
  const map = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
  return String(text).replace(/[&<>"']/g, (c) => map[c]);
}

/**
 * Builds the request for a form or link on the page.
 * @param {string} action address of the form, such as /book
 * @param {object} form the form fields
 * @returns {{method: string, path: string, body: object}}
 */
export function buildRequest(action, form) {
  if (action === '/book') {
    const { name, email, date, time, note } = form;
    return { method: 'POST', path: '/bookings', body: { name, email, date, time, note } };
  }
  if (action === '/cancel') return { method: 'POST', path: '/cancel', body: { id: form.id } };
  return { method: 'GET', path: action, body: form };
}

const cancelButton = (b) =>
  `<form method="post" action="/cancel"><input type="hidden" name="id" value="${escapeHtml(b.id)}"><button>Cancel</button></form>`;

const views = {
  home: ({ today }) => `<h1>Book a visit</h1>
<form method="post" action="/book">
<label>Day <input type="date" name="date" min="${today}" required></label>
<label>Time <select name="time">${HOURS.map((h) => `<option>${h}</option>`).join('')}</select></label>
<label>Name <input name="name" required></label>
<label>Email <input type="email" name="email" required></label>
<label>Note <textarea name="note"></textarea></label>
<button>Book</button>
</form>
<form action="/mine"><label>Email <input type="email" name="email"></label><button>My bookings</button></form>
<form action="/messages"><label>Email <input type="email" name="email"></label><button>My messages</button></form>
<form action="/day"><label>Day <input type="date" name="date" value="${today}"></label><button>Day page</button></form>`,
  booked: ({ booking }) =>
    `<p>Booked: ${escapeHtml(booking.date)} at ${escapeHtml(booking.time)} for ${escapeHtml(booking.name)}.</p>${cancelButton(booking)}`,
  cancelled: ({ booking }) =>
    `<p>Your visit on ${escapeHtml(booking.date)} at ${escapeHtml(booking.time)} is cancelled. The time is free for others again.</p>`,
  day: ({ date, visits }) => `<h1>Visits on ${escapeHtml(date)}</h1><ul>${visits
    .map((v) => `<li>${v.time} ${escapeHtml(v.name)} (${escapeHtml(v.email)}) ${escapeHtml(v.note)}</li>`)
    .join('')}</ul>`,
  mine: ({ bookings }) => `<h1>My bookings</h1><ul>${bookings
    .map((b) => `<li>${b.date} at ${b.time} ${cancelButton(b)}</li>`)
    .join('')}</ul>`,
  messages: ({ messages }) => `<h1>My messages</h1><ul>${messages.map((m) => `<li>${escapeHtml(m.text)}</li>`).join('')}</ul>`,
  error: ({ message }) => `<p role="alert">${escapeHtml(message)}</p><a href="/">Back</a>`,
};

/**
 * Turns the answer of a request into the HTML the person sees.
 * @param {{view: string, data: object}} answer
 * @returns {string}
 */
export function showAnswer({ view, data }) {
  return `<!doctype html><meta charset="utf-8"><title>Salon</title>${views[view](data)}`;
}
