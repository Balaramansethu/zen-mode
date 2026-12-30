import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { createStore, findAt } from '../src/store.js';
import { validateBooking, toDay } from '../src/validate.js';
import { book, cancel, daySheet } from '../src/service.js';
import { sendReminders } from '../src/reminders.js';
import { route } from '../src/router.js';
import { buildRequest, showAnswer, escapeHtml } from '../src/page.js';

const fresh = () => createStore(mkdtempSync(join(tmpdir(), 'salon-')));
const now = new Date(2027, 0, 4, 12, 0);
const wish = { name: 'Ann', email: 'ann@example.com', date: '2027-01-05', time: '09:00', note: 'hi' };

test('store keeps rows and starts empty', () => {
  const store = fresh();
  assert.deepEqual(store.read('x'), []);
  store.write('x', [{ a: 1 }]);
  assert.deepEqual(store.read('x'), [{ a: 1 }]);
});

test('findAt finds a booking by date and time', () => {
  assert.equal(findAt([wish], '2027-01-05', '09:00'), wish);
  assert.equal(findAt([wish], '2027-01-05', '10:00'), null);
});

test('toDay gives the local day', () => assert.equal(toDay(now), '2027-01-04'));

test('validateBooking tidies good values', () => {
  const { value } = validateBooking({ ...wish, email: ' Ann@Example.com ', notes: ' hi ' }, now);
  assert.equal(value.email, 'ann@example.com');
  assert.equal(value.note, 'hi');
});

test('validateBooking refuses bad values', () => {
  for (const bad of [{ name: ' ' }, { email: 'x' }, { date: '2027-02-30' }, { time: '17:00' }, { date: '2027-01-04' }]) {
    assert.ok(validateBooking({ ...wish, ...bad }, now).error, JSON.stringify(bad));
  }
});

test('book confirms once per time', () => {
  const store = fresh();
  assert.ok(book(store, wish).booking.id);
  assert.ok(book(store, wish).error);
  assert.equal(store.read('messages').length, 1);
});

test('cancel marks the booking and daySheet lists only booked visits', () => {
  const store = fresh();
  const { booking } = book(store, wish);
  assert.equal(daySheet(store, wish.date).length, 1);
  assert.equal(cancel(store, booking.id).booking.status, 'cancelled');
  assert.equal(daySheet(store, wish.date).length, 0);
  assert.ok(cancel(store, 'nope').error);
});

test('sendReminders reminds once', () => {
  const store = fresh();
  book(store, wish);
  assert.equal(sendReminders(store, now), 1);
  assert.equal(sendReminders(store, now), 0);
});

test('route answers unknown pages with 404', () => {
  assert.equal(route({ store: fresh(), now: () => now }, { method: 'GET', path: '/nope', body: {} }).status, 404);
});

test('buildRequest makes a booking request', () => {
  assert.deepEqual(buildRequest('/book', wish), { method: 'POST', path: '/bookings', body: wish });
});

test('page escapes what people typed', () => {
  assert.equal(escapeHtml('<a&"\'>'), '&lt;a&amp;&quot;&#39;&gt;');
  assert.match(showAnswer({ view: 'error', data: { message: '<b>' } }), /&lt;b&gt;/);
});
