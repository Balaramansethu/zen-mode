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
 * @param {number} cents
 * @returns {string} the amount in euro
 */
export function money(cents) {
  return `€${(cents / 100).toFixed(2)}`;
}

/**
 * Builds the request for a form or link on the page. Fields named q_<tea> become items.
 * @param {string} action address of the form
 * @param {object} form the form fields
 * @returns {{method: string, path: string, body: object}}
 */
export function buildRequest(action, form) {
  if (action !== '/quote' && action !== '/checkout') return { method: 'GET', path: action, body: form };
  const items = {};
  for (const [key, value] of Object.entries(form)) {
    if (key.startsWith('q_')) items[key.slice(2)] = value;
  }
  const { email, code, checkoutId } = form;
  return { method: 'POST', path: action, body: { email, code, checkoutId, items } };
}

const hidden = (name, value) => `<input type="hidden" name="${escapeHtml(name)}" value="${escapeHtml(value)}">`;

const views = {
  shop: ({ products }) => `<h1>Tea shop</h1><form method="post" action="/quote">
${products
  .map((p) => `<label>${escapeHtml(p.name)} ${money(p.price)} <input type="number" min="0" max="20" name="q_${escapeHtml(p.id)}"></label>`)
  .join('')}
<label>Email <input type="email" name="email" required></label>
<label>Discount code <input name="code"></label>
<button>Show total</button></form>
<form action="/orders"><label>Email <input type="email" name="email"></label><button>My orders</button></form>`,
  quote: ({ email, code, lines, goods, off, delivery, total, checkoutId }) => `<h1>Your total</h1>
<p>Teas ${money(goods)}</p><p>Discount -${money(off)}</p><p>Delivery ${money(delivery)}</p><p><strong>To pay ${money(total)}</strong></p>
<form method="post" action="/checkout">${hidden('email', email)}${hidden('code', code)}${hidden('checkoutId', checkoutId)}${lines
    .map((l) => hidden(`q_${l.id}`, l.qty))
    .join('')}<button>Pay</button></form>`,
  paid: ({ order }) => `<p>Thank you. Your order is paid.</p><a href="/orders?email=${encodeURIComponent(order.email)}">My orders</a>`,
  orders: ({ orders }) => `<h1>My orders</h1><ul>${orders
    .map((o) => `<li>${o.day}: ${o.lines.map((l) => `${l.qty} x ${escapeHtml(l.name)}`).join(', ')}, paid ${money(o.total)}</li>`)
    .join('')}</ul><a href="/">Back</a>`,
  error: ({ message }) => `<p role="alert">${escapeHtml(message)}</p><a href="/">Back</a>`,
};

/**
 * Turns the answer of a request into the HTML the person sees.
 * @param {{view: string, data: object}} answer
 * @returns {string}
 */
export function showAnswer({ view, data }) {
  return `<!doctype html><meta charset="utf-8"><title>Tea shop</title>${views[view](data)}`;
}
