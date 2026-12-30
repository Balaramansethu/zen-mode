import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { createStore } from '../src/store.js';
import { validatePhoto } from '../src/validate.js';
import { addPhoto, removePhoto, album, news } from '../src/service.js';
import { writeNews } from '../src/weekly.js';
import { route } from '../src/router.js';
import { buildRequest, showAnswer, escapeHtml } from '../src/page.js';

const fresh = () => createStore(mkdtempSync(join(tmpdir(), 'album-')));
const photo = { address: 'https://x.org/a.jpg', caption: 'A', name: 'Bo' };
const sunday = new Date(2027, 0, 3);

test('validatePhoto keeps the text as typed and lists what is wrong', () => {
  assert.deepEqual(validatePhoto({ ...photo, caption: ' A ' }), { errors: [], value: { ...photo, caption: ' A ' } });
  assert.equal(validatePhoto({}).errors.length, 3);
  assert.equal(validatePhoto({ ...photo, address: 'javascript:alert(1)' }).errors.length, 1);
  assert.equal(validatePhoto({ ...photo, address: 'photo.jpg' }).errors.length, 1);
  assert.equal(validatePhoto({ ...photo, address: 'http:photo.jpg' }).errors.length, 1);
});

test('addPhoto ignores a form sent twice, album is newest first', () => {
  const store = fresh();
  addPhoto(store, photo, 'f1');
  addPhoto(store, photo, 'f1');
  addPhoto(store, { ...photo, caption: 'B' }, 'f1');
  assert.deepEqual(album(store).map((p) => p.caption), ['B', 'A']);
});

test('removePhoto removes one', () => {
  const store = fresh();
  const a = addPhoto(store, photo, 'f1');
  addPhoto(store, photo, 'f2');
  removePhoto(store, a.id);
  removePhoto(store, a.id);
  assert.equal(album(store).length, 1);
});

test('writeNews announces each photo once, on Sundays', () => {
  const store = fresh();
  addPhoto(store, photo, 'f1');
  assert.equal(writeNews(store, new Date(2027, 0, 4)), 0);
  assert.equal(writeNews(store, sunday), 1);
  assert.equal(writeNews(store, new Date(2027, 0, 10)), 0);
  assert.equal(news(store)[0].photos.length, 1);
});

test('news drops removed photos and empty entries', () => {
  const store = fresh();
  const a = addPhoto(store, photo, 'f1');
  writeNews(store, sunday);
  removePhoto(store, a.id);
  assert.deepEqual(news(store), []);
});

test('route keeps what was typed after a mistake', () => {
  const answer = route({ store: fresh() }, { method: 'POST', path: '/add', body: { caption: 'Hi' } });
  assert.equal(answer.status, 400);
  assert.equal(answer.data.typed.caption, 'Hi');
});

test('page builds requests and escapes text', () => {
  assert.equal(buildRequest('/add', {}).method, 'POST');
  assert.equal(escapeHtml('<&"\'>'), '&lt;&amp;&quot;&#39;&gt;');
  assert.match(showAnswer({ view: 'missing', data: {} }), /not found/);
});
