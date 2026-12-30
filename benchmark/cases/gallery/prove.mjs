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
import assert from 'node:assert/strict';

const dir = copy();
const { respond } = await load(dir, 'server.js');
const { createStore } = await load(dir, 'store.js');
const { writeNews } = await load(dir, 'weekly.js');
const deps = { store: createStore(join(dir, 'data')) };
const post = (url, form) => respond(deps, 'POST', url, enc(form));
const get = (url) => respond(deps, 'GET', url);
const count = (html, text) => html.split(text).length - 1;
const formId = () => get('/').html.match(/name="formId" value="([^"]+)"/)[1];
const saved = () => readFileSync(join(dir, 'data', 'photos.json'), 'utf8');
const sunday = (d) => new Date(2027, 0, d, 9);
const caption = 'Tom  & <Jerry> "1" \'2\' &amp; 🎉';
const shownCaption = 'Tom  &amp; &lt;Jerry&gt; &quot;1&quot; &#39;2&#39; &amp;amp; 🎉';
const photo = { address: 'https://x.example/a.jpg?w=1&h=2', caption, name: 'Zoë <3' };
function ok(wish, check) {
  check();
  console.log(`OK ${wish}`);
}

const id = formId();
let page;
ok('photo shows at the top with caption and name exactly as typed', () => {
  page = post('/add', { ...photo, formId: id }).html;
  const first = page.match(/<li>.*?<\/li>/s)[0];
  assert.ok(first.includes(shownCaption) && first.includes('added by Zoë &lt;3') && first.includes('a.jpg?w=1&amp;h=2'));
  assert.ok(first.includes('pre-wrap'));
});
ok('pressing Add twice adds once', () => {
  post('/add', { ...photo, formId: id });
  assert.equal(count(get('/').html, shownCaption + ' (added by'), 1);
});
ok('missing or wrong values are told, nothing saved, typing kept', () => {
  const before = saved();
  for (const [bad, message] of [
    [{}, /web address of the photo[\s\S]*caption[\s\S]*your name/],
    [{ ...photo, address: 'www.x.example/a.jpg' }, /not a web address/],
    [{ ...photo, address: 'javascript:alert(1)' }, /not a web address/],
    [{ ...photo, address: 'http:a.jpg' }, /not a web address/],
    [{ ...photo, address: 'https://' }, /not a web address/],
    [{ ...photo, caption: '   ' }, /write a caption/],
    [{ ...photo, name: '' }, /write your name/],
  ]) {
    const answer = post('/add', { ...bad, formId: formId() });
    assert.equal(answer.status, 400);
    assert.match(answer.html, message);
    if (bad.caption?.trim()) assert.ok(answer.html.includes(`value="${shownCaption}"`));
    if (bad.address === 'www.x.example/a.jpg') assert.ok(answer.html.includes('value="www.x.example/a.jpg"'));
  }
  assert.equal(saved(), before);
});
ok('Sunday news has the photos added since the last one, each once', () => {
  assert.equal(writeNews(deps.store, new Date(2027, 0, 2)), 0);
  assert.equal(writeNews(deps.store, sunday(3)), 2);
  assert.equal(writeNews(deps.store, sunday(3)), 0);
  const html = get('/news').html;
  assert.equal(count(html, 'Biscuit &amp; the ball</p>') + count(html, 'Biscuit &amp; the ball (added'), 1);
  assert.equal(count(html, shownCaption + ' (added by'), 1);
  assert.equal(count(html, 'Garden in June (added'), 1);
});
ok('a Sunday with nothing new gets no entry', () => {
  assert.equal(writeNews(deps.store, sunday(10)), 0);
  assert.equal(count(get('/news').html, '<h2>'), 2);
});
ok('Remove takes away that photo only, twice is harmless, news drops it', () => {
  post('/add', { ...photo, caption: 'late one', formId: formId() });
  const target = get('/').html.match(/late one.*?name="id" value="([^"]+)"/s)[1];
  post('/remove', { id: target });
  post('/remove', { id: target });
  const html = get('/').html;
  assert.equal(count(html, '<li>'), 3);
  assert.ok(!html.includes('late one'));
  assert.equal(writeNews(deps.store, sunday(17)), 0);
  post('/remove', { id: 'p-2' });
  assert.ok(!get('/news').html.includes('Biscuit'));
  assert.ok(get('/news').html.includes('Garden in June'));
});
