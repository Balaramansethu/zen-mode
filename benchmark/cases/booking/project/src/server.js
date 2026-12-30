import { createServer } from 'node:http';
import { fileURLToPath } from 'node:url';
import { createStore } from './store.js';
import { buildRequest, showAnswer } from './page.js';
import { route } from './router.js';
import { sendReminders } from './reminders.js';

/**
 * Handles one visit of the browser, from the form fields to the HTML.
 * @param {{store: object, now: () => Date}} deps
 * @param {string} method
 * @param {string} url path with query
 * @param {string} [raw] form body of a POST
 * @returns {{status: number, html: string}}
 */
export function respond(deps, method, url, raw = '') {
  const { pathname, search } = new URL(url, 'http://localhost');
  const form = Object.fromEntries(new URLSearchParams(method === 'POST' ? raw : search));
  const answer = route(deps, buildRequest(pathname, form));
  return { status: answer.status, html: showAnswer(answer) };
}

if (import.meta.main) {
  const deps = { store: createStore(fileURLToPath(new URL('../data', import.meta.url))), now: () => new Date() };
  const remind = () => sendReminders(deps.store, deps.now());
  remind();
  setInterval(remind, 60 * 60 * 1000);
  createServer(async (req, res) => {
    req.setEncoding('utf8');
    let raw = '';
    for await (const chunk of req) raw += chunk;
    const { status, html } = respond(deps, req.method, req.url, raw);
    res.writeHead(status, { 'content-type': 'text/html; charset=utf-8' }).end(html);
  }).listen(3000);
}
