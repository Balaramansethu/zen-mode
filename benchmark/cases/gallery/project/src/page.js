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
 * @param {string} action address of the form
 * @param {object} form the form fields
 * @returns {{method: string, path: string, body: object}}
 */
export function buildRequest(action, form) {
  const method = action === '/add' || action === '/remove' ? 'POST' : 'GET';
  return { method, path: action, body: form };
}

const picture = (p) =>
  `<img src="${escapeHtml(p.address)}" alt="${escapeHtml(p.caption)}" width="320"><p style="white-space: pre-wrap">${escapeHtml(p.caption)} (added by ${escapeHtml(p.name)})</p>`;

const field = (label, name, typed) =>
  `<label>${label} <input name="${name}" value="${escapeHtml(typed[name] ?? '')}"></label>`;

const views = {
  album: ({ photos, formId, errors, typed }) => `<h1>Family album</h1>
${errors.map((e) => `<p role="alert">${escapeHtml(e)}</p>`).join('')}
<form method="post" action="/add"><input type="hidden" name="formId" value="${escapeHtml(formId)}">
${field('Photo address', 'address', typed)}${field('Caption', 'caption', typed)}${field('Your name', 'name', typed)}
<button>Add</button></form>
<a href="/news">News</a>
<ul>${photos
    .map(
      (p) =>
        `<li>${picture(p)}<form method="post" action="/remove"><input type="hidden" name="id" value="${escapeHtml(p.id)}"><button>Remove</button></form></li>`,
    )
    .join('')}</ul>`,
  news: ({ entries }) => `<h1>News</h1>${entries
    .map((e) => `<h2>${e.day}</h2><ul>${e.photos.map((p) => `<li>${picture(p)}</li>`).join('')}</ul>`)
    .join('')}<a href="/">Album</a>`,
  missing: () => '<p>Page not found.</p><a href="/">Album</a>',
};

/**
 * Turns the answer of a request into the HTML the person sees.
 * @param {{view: string, data: object}} answer
 * @returns {string}
 */
export function showAnswer({ view, data }) {
  return `<!doctype html><meta charset="utf-8"><title>Family album</title>${views[view](data)}`;
}
