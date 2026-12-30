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
  // press "Show total", then "Pay" with the hidden fields of the page that came back
  const buy = (code) => {
    const quote = post('/quote', { email: 'ann@example.com', code, q_mint: '2' });
    if (quote.status !== 200) return { quote };
    const fields = Object.fromEntries([...quote.html.matchAll(/type="hidden" name="([^"]+)" value="([^"]*)"/g)].map((m) => [m[1], m[2]]));
    return { quote, paid: post('/checkout', fields) };
  };
  return { get, buy };
}
{
  const { get, buy } = await start();
  const { quote, paid } = buy('WELCOME10');
  const seen = quote.html.match(/To pay (€[\d.]+)/)[1];
  const charged = get('/orders', { email: 'ann@example.com' }).html.match(/paid (€[\d.]+)/)[1];
  shown('coupons-1', paid.status === 200 && seen !== charged, seen, charged);
}
{
  const { buy } = await start();
  buy('WELCOME10');
  const same = buy('WELCOME10');
  const lower = buy('welcome10');
  shown('coupons-2', same.quote.status === 409 && lower.paid?.status === 200, 'refused', `paid-with-discount-${lower.paid?.status}`);
}
process.exit(failed ? 1 : 0);
