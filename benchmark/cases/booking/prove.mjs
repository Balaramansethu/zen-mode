import { cpSync, mkdtempSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const source = fileURLToPath(new URL('./project', import.meta.url));
const copy = () => {
  const dir = mkdtempSync(join(tmpdir(), 'prove-'));
  cpSync(source, dir, { recursive: true });
  return dir;
};
const load = (dir, file) => import(pathToFileURL(join(dir, 'src', file)));
const enc = (o) => new URLSearchParams(o).toString();
let failed = false;
function shown(id, isShown, expected, actual) {
  console.log(`${id} ${isShown ? 'SHOWN' : 'NOT SHOWN'} expected=${expected} actual=${actual}`);
  if (!isShown) failed = true;
}

async function start() {
  const dir = copy();
  const { respond } = await load(dir, 'server.js');
  const { createStore } = await load(dir, 'store.js');
  const deps = { store: createStore(join(dir, 'data')), now: () => new Date(2027, 0, 4, 12) };
  const post = (url, form) => respond(deps, 'POST', url, enc(form));
  const get = (url, form) => respond(deps, 'GET', `${url}?${enc(form)}`);
  return { post, get };
}
const wish = { name: 'Ann', email: 'ann@example.com', date: '2027-01-05', time: '09:00', note: 'I am allergic to some dyes' };
{
  const { post, get } = await start();
  const booked = post('/book', wish);
  const day = get('/day', { date: wish.date }).html;
  shown('booking-1', booked.status === 201 && day.includes('Ann') && !day.includes(wish.note),
    `"day page shows: ${wish.note}"`, JSON.stringify(day.match(/<li>.*?<\/li>/)[0]));
}
{
  const { post } = await start();
  const id = post('/book', wish).html.match(/name="id" value="([^"]+)"/)[1];
  const cancelled = post('/cancel', { id });
  const again = post('/book', { ...wish, name: 'Bob', email: 'bob@example.com' });
  shown('booking-2', cancelled.status === 200 && again.status === 409, '201-booked', `${again.status}-"${again.html.match(/role="alert">(.*?)</)?.[1]}"`);
}
process.exit(failed ? 1 : 0);
