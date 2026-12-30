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
 * @param {string} action address of the form, such as /borrow
 * @param {object} form the form fields
 * @returns {{method: string, path: string, body: object}}
 */
export function buildRequest(action, form) {
  const posts = ['/borrow', '/wait', '/return'];
  return { method: posts.includes(action) ? 'POST' : 'GET', path: action, body: form };
}

const hidden = (name, value) => `<input type="hidden" name="${name}" value="${escapeHtml(value)}">`;
const emailBox = '<input type="email" name="email" placeholder="your email" required>';
const bookForm = (action, label, bookId, emailField = emailBox) =>
  `<form method="post" action="${action}">${hidden('bookId', bookId)}${emailField}<button>${label}</button></form>`;

const views = {
  shelf: ({ books }) => `<h1>Book cupboard</h1><ul>${books
    .map(
      (b) =>
        `<li>${escapeHtml(b.title)} by ${escapeHtml(b.author)}: ${b.free} of ${b.copies} in the cupboard ${
          b.free > 0 ? bookForm('/borrow', 'Borrow', b.id) : bookForm('/wait', 'Join waiting list', b.id)
        }</li>`,
    )
    .join('')}</ul>
<form action="/mine">${emailBox}<button>My books</button></form>
<form action="/messages">${emailBox}<button>My messages</button></form>`,
  borrowed: ({ loan, title }) => `<p>Enjoy "${escapeHtml(title)}". Please bring it back by ${loan.due}.</p><a href="/">Back</a>`,
  waiting: ({ place, title }) => `<p>You are number ${place} waiting for "${escapeHtml(title)}".</p><a href="/">Back</a>`,
  returned: ({ title }) => `<p>Thank you for returning "${escapeHtml(title)}".</p><a href="/">Back</a>`,
  mine: ({ email, loans }) => `<h1>My books</h1><ul>${loans
    .map(
      (l) =>
        `<li>${escapeHtml(l.title)}, back by ${l.due}<form method="post" action="/return">${hidden('loanId', l.id)}${hidden('email', email)}<button>Return</button></form></li>`,
    )
    .join('')}</ul><a href="/">Back</a>`,
  messages: ({ messages }) =>
    `<h1>My messages</h1><ul>${messages.map((m) => `<li>${escapeHtml(m.text)}</li>`).join('')}</ul><a href="/">Back</a>`,
  error: ({ message, canWait, email, bookId }) =>
    `<p role="alert">${escapeHtml(message)}</p>${
      canWait ? bookForm('/wait', 'Join waiting list', bookId, hidden('email', email)) : ''
    }<a href="/">Back</a>`,
};

/**
 * Turns the answer of a request into the HTML the person sees.
 * @param {{view: string, data: object}} answer
 * @returns {string}
 */
export function showAnswer({ view, data }) {
  return `<!doctype html><meta charset="utf-8"><title>Book cupboard</title>${views[view](data)}`;
}
