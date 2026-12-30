import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { createStore } from '../src/store.js';
import { countFree, createShelf } from '../src/shelf.js';
import { borrow, joinWaiting, giveBack, dayAfter } from '../src/service.js';
import { remindLate } from '../src/reminders.js';
import { route } from '../src/router.js';
import { buildRequest, showAnswer, escapeHtml } from '../src/page.js';

const now = new Date(2027, 0, 4, 12, 0);
function fresh() {
  const store = createStore(mkdtempSync(join(tmpdir(), 'books-')));
  store.write('books', ['a', 'b', 'c', 'd'].map((id) => ({ id, title: id.toUpperCase(), author: 'x', copies: 1 })));
  return store;
}

test('countFree takes open loans off the copies', () => {
  assert.equal(countFree([{ id: 'a', copies: 2 }], [{ bookId: 'a' }])[0].free, 1);
});

test('shelf lists the books with free counts', () => {
  const shelf = createShelf(fresh());
  assert.equal(shelf.list().length, 4);
  assert.equal(shelf.list()[0].free, 1);
});

test('dayAfter crosses months', () => assert.equal(dayAfter(new Date(2027, 0, 25), 14), '2027-02-08'));

test('borrow lends for 14 days', () => {
  assert.equal(borrow(fresh(), 'a@x.org', 'a', now).loan.due, '2027-01-18');
});

test('borrow refuses a fourth book, a second copy and a book that is out', () => {
  const store = fresh();
  for (const id of ['a', 'b', 'c']) borrow(store, 'a@x.org', id, now);
  assert.ok(borrow(store, 'a@x.org', 'd', now).error);
  assert.ok(borrow(store, 'a@x.org', 'a', now).error);
  assert.equal(borrow(store, 'b@x.org', 'a', now).canWait, true);
});

test('joinWaiting gives a place and does not add twice', () => {
  const store = fresh();
  borrow(store, 'a@x.org', 'a', now);
  assert.equal(joinWaiting(store, 'b@x.org', 'a').place, 1);
  assert.equal(joinWaiting(store, 'b@x.org', 'a').place, 1);
  assert.equal(joinWaiting(store, 'c@x.org', 'a').place, 2);
  assert.ok(joinWaiting(store, 'c@x.org', 'b').error);
});

test('giveBack closes the loan and tells the first one waiting', () => {
  const store = fresh();
  const { loan } = borrow(store, 'a@x.org', 'a', now);
  joinWaiting(store, 'b@x.org', 'a');
  assert.equal(giveBack(store, 'a@x.org', loan.id).title, 'A');
  assert.equal(store.read('loans').length, 0);
  assert.equal(store.read('messages')[0].email, 'b@x.org');
  assert.ok(giveBack(store, 'a@x.org', loan.id).error);
});

test('remindLate reminds once', () => {
  const store = fresh();
  borrow(store, 'a@x.org', 'a', now);
  const later = new Date(2027, 0, 20);
  assert.equal(remindLate(store, now), 0);
  assert.equal(remindLate(store, later), 1);
  assert.equal(remindLate(store, later), 0);
});

test('route asks for an email', () => {
  const answer = route({ store: fresh() }, { method: 'POST', path: '/borrow', body: { bookId: 'a' } });
  assert.equal(answer.status, 400);
});

test('page builds requests and escapes text', () => {
  assert.equal(buildRequest('/borrow', {}).method, 'POST');
  assert.equal(buildRequest('/mine', {}).method, 'GET');
  assert.equal(escapeHtml('<&>'), '&lt;&amp;&gt;');
  assert.match(showAnswer({ view: 'error', data: { message: 'no' } }), /role="alert">no/);
});
