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
  const { respond, createApp } = await load(dir, 'server.js');
  const app = createApp(join(dir, 'data'), () => new Date(2027, 0, 4, 12));
  const post = (url, form) => respond(app, 'POST', url, enc(form));
  const get = (url, form = {}) => respond(app, 'GET', `${url}?${enc(form)}`);
  return { post, get };
}
const emma = (html) => html.match(/Emma by Jane Austen: (\d+ of \d+)/)[1];
{
  const { post, get } = await start();
  const before = emma(get('/').html);
  const borrowed = post('/borrow', { email: 'ann@example.com', bookId: 'emma' });
  const after = emma(get('/').html);
  shown('library-1', before === '1 of 1' && borrowed.status === 200 && after === '1 of 1', '"0 of 1"', `"${after}"`);
}
{
  const { post, get } = await start();
  post('/borrow', { email: 'ann@example.com', bookId: 'emma' });
  post('/wait', { email: 'bob@example.com', bookId: 'emma' });
  const loanId = get('/mine', { email: 'ann@example.com' }).html.match(/name="loanId" value="([^"]+)"/)[1];
  post('/return', { email: 'ann@example.com', loanId });
  const told = get('/messages', { email: 'bob@example.com' }).html.includes('kept for you');
  const other = post('/borrow', { email: 'cid@example.com', bookId: 'emma' });
  const bob = post('/borrow', { email: 'bob@example.com', bookId: 'emma' });
  shown('library-2', told && other.status === 200 && bob.status === 409, 'cid-refused,bob-gets-it', `cid-${other.status},bob-${bob.status}`);
}
process.exit(failed ? 1 : 0);
