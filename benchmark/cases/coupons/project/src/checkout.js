import { randomUUID } from 'node:crypto';
import { basket, discount, checkCoupon } from './pricing.js';

/**
 * The local calendar day of a moment.
 * @param {Date} d
 * @returns {string} YYYY-MM-DD
 */
export function toDay(d) {
  const two = (n) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${two(d.getMonth() + 1)}-${two(d.getDate())}`;
}

/**
 * Records the payment and the order. Sending the same form twice gives the first order back.
 * @param {object} store
 * @param {{email: string, code: string, lines: object[]}} wish checked values
 * @param {string} checkoutId id of the pay form
 * @param {Date} now
 * @returns {{error: string}|{order: object}} the order, its total being the basket with delivery, less the code
 */
export function checkout(store, wish, checkoutId, now) {
  const orders = store.read('orders');
  const same = orders.find(
    (o) =>
      o.checkoutId === checkoutId &&
      o.email === wish.email &&
      o.code === wish.code &&
      JSON.stringify(o.lines) === JSON.stringify(wish.lines),
  );
  if (same) return { order: same };
  const { goods, delivery } = basket(wish.lines);
  const checked = checkCoupon({ ...wish, goods, coupons: store.read('coupons'), orders, today: toDay(now) });
  if (checked.error) return checked;
  const order = {
    id: randomUUID(),
    checkoutId,
    email: wish.email,
    code: wish.code,
    lines: wish.lines,
    total: discount(goods + delivery, checked.percent),
    day: toDay(now),
  };
  store.write('payments', [...store.read('payments'), { orderId: order.id, email: order.email, cents: order.total }]);
  store.write('orders', [...orders, order]);
  return { order };
}
