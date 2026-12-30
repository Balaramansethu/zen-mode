import { createServer } from 'node:http';
import { fileURLToPath } from 'node:url';
import { createStore } from './store.js';
import { createShelf } from './shelf.js';
import { buildRequest, showAnswer } from './page.js';
import { route } from './router.js';
import { remindLate } from './reminders.js';

/**
 * Puts together what the running site needs.
 * @param {string} dir data folder
 * @param {() => Date} [now]
 * @returns {{store: object, shelf: object, now: () => Date}}
 */
export function createApp(dir, now = () => new Date()) {
  const store = createStore(dir);
  return { store, shelf: createShelf(store), now };
}

/**
 * Handles one visit of the browser, from the form fields to the HTML.
 * @param {ReturnType<typeof createApp>} app
 * @param {string} method
 * @param {string} url path with query
 * @param {string} [raw] form body of a POST
 * @returns {{status: number, html: string}}
 */
export function respond(app, method, url, raw = '') {
  const { pathname, search } = new URL(url, 'http://localhost');
  const form = Object.fromEntries(new URLSearchParams(method === 'POST' ? raw : search));
  const answer = route(app, buildRequest(pathname, form));
  return { status: answer.status, html: showAnswer(answer) };
}

if (import.meta.main) {
  const app = createApp(fileURLToPath(new URL('../data', import.meta.url)));
  const remind = () => remindLate(app.store, app.now());
  remind();
  setInterval(remind, 60 * 60 * 1000);
  createServer(async (req, res) => {
    req.setEncoding('utf8');
    let raw = '';
    for await (const chunk of req) raw += chunk;
    const { status, html } = respond(app, req.method, req.url, raw);
    res.writeHead(status, { 'content-type': 'text/html; charset=utf-8' }).end(html);
  }).listen(3000);
}
