import { randomUUID } from 'node:crypto';
import { validateOrder } from './validate.js';
import { basket, checkCoupon, quote } from './pricing.js';
import { checkout, toDay } from './checkout.js';

/**
 * Carries out one request.
 * @param {{store: object, now: () => Date}} deps
 * @param {{method: string, path: string, body: object}} request
 * @returns {{status: number, view: string, data: object}}
 */
export function route({ store, now }, { method, path, body }) {
  const fail = (status, message) => ({ status, view: 'error', data: { message } });
  const answer = (view, data) => ({ status: 200, view, data });
  if (method === 'GET' && path === '/') return answer('shop', { products: store.read('products') });
  if (method === 'GET' && path === '/orders') {
    const email = String(body.email ?? '').trim().toLowerCase();
    return answer('orders', { orders: store.read('orders').filter((o) => o.email === email) });
  }
  if (method !== 'POST' || !['/quote', '/checkout'].includes(path)) return fail(404, 'Page not found.');

  const checked = validateOrder(body, store.read('products'));
  if (checked.error) return fail(400, checked.error);
  const wish = checked.value;

  if (path === '/checkout') {
    const result = checkout(store, wish, body.checkoutId, now());
    return result.error ? fail(409, result.error) : answer('paid', result);
  }
  const coupon = checkCoupon({
    ...wish,
    goods: basket(wish.lines).goods,
    coupons: store.read('coupons'),
    orders: store.read('orders'),
    today: toDay(now()),
  });
  if (coupon.error) return fail(409, coupon.error);
  return answer('quote', { ...wish, ...quote(wish.lines, coupon.percent), checkoutId: randomUUID() });
}
