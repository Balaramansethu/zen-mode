import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { createStore } from '../src/store.js';
import { validateOrder } from '../src/validate.js';
import { discount, basket, findCoupon, hasUsed, checkCoupon, quote } from '../src/pricing.js';
import { checkout, toDay } from '../src/checkout.js';
import { route } from '../src/router.js';
import { buildRequest, money, escapeHtml } from '../src/page.js';

const products = [{ id: 'mint', name: 'Mint', price: 650 }];
const coupons = [{ code: 'TEN', percent: 10, until: '2027-01-04', minGoods: 1000 }];
const lines = [{ id: 'mint', name: 'Mint', price: 650, qty: 2 }];
const now = new Date(2027, 0, 4);

test('validateOrder tidies good values', () => {
  const { value } = validateOrder({ email: ' A@X.org ', code: ' ten ', items: { mint: '2' } }, products);
  assert.deepEqual(value, { email: 'a@x.org', code: 'ten', lines });
});

test('validateOrder refuses bad values', () => {
  for (const body of [{ email: 'x' }, { email: 'a@x.org', items: {} }, { email: 'a@x.org', items: { mint: '1.5' } }, { email: 'a@x.org', items: { no: '1' } }]) {
    assert.ok(validateOrder(body, products).error);
  }
});

test('discount and basket', () => {
  assert.equal(discount(1005, 10), 904);
  assert.deepEqual(basket(lines), { goods: 1300, delivery: 495 });
  assert.equal(basket([{ price: 2500, qty: 2 }]).delivery, 0);
});

test('findCoupon and hasUsed', () => {
  assert.equal(findCoupon(coupons, 'ten').code, 'TEN');
  assert.equal(hasUsed([{ email: 'a', code: 'TEN' }], 'a', 'TEN'), true);
  assert.equal(hasUsed([{ email: 'a', code: 'TEN' }], 'b', 'TEN'), false);
});

test('checkCoupon gives reasons', () => {
  const input = { email: 'a', code: 'TEN', goods: 1300, coupons, orders: [], today: '2027-01-04' };
  assert.equal(checkCoupon(input).percent, 10);
  assert.ok(checkCoupon({ ...input, today: '2027-01-05' }).error);
  assert.ok(checkCoupon({ ...input, goods: 999 }).error);
  assert.ok(checkCoupon({ ...input, code: 'NO' }).error);
  assert.ok(checkCoupon({ ...input, orders: [{ email: 'a', code: 'TEN' }] }).error);
});

test('quote takes the discount off the teas', () => {
  assert.deepEqual(quote(lines, 10), { goods: 1300, off: 130, delivery: 495, total: 1665 });
});

test('checkout records one payment per form', () => {
  const store = createStore(mkdtempSync(join(tmpdir(), 'tea-')));
  const wish = { email: 'a@x.org', code: '', lines };
  const first = checkout(store, wish, 'f1', now).order;
  assert.equal(first.total, 1795);
  assert.equal(checkout(store, wish, 'f1', now).order.id, first.id);
  assert.equal(store.read('payments').length, 1);
});

test('toDay, money and escapeHtml', () => {
  assert.equal(toDay(now), '2027-01-04');
  assert.equal(money(1665), '€16.65');
  assert.equal(escapeHtml('"<'), '&quot;&lt;');
});

test('buildRequest collects the teas', () => {
  assert.deepEqual(buildRequest('/quote', { q_mint: '2', email: 'a@x.org' }).body.items, { mint: '2' });
});

test('route answers unknown pages with 404', () => {
  assert.equal(route({}, { method: 'GET', path: '/nope', body: {} }).status, 404);
});
