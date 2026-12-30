export const DELIVERY = 495;
export const FREE_DELIVERY_FROM = 5000;

/**
 * Takes a percentage off an amount.
 * @param {number} cents
 * @param {number} percent
 * @returns {number} the amount that is left, in cents
 */
export function discount(cents, percent) {
  return cents - Math.round((cents * percent) / 100);
}

/**
 * @param {{price: number, qty: number}[]} lines
 * @returns {{goods: number, delivery: number}} price of the teas and of the delivery, in cents
 */
export function basket(lines) {
  const goods = lines.reduce((sum, l) => sum + l.price * l.qty, 0);
  return { goods, delivery: goods >= FREE_DELIVERY_FROM ? 0 : DELIVERY };
}

/**
 * Looks a code up, in capitals or not.
 * @param {object[]} coupons
 * @param {string} code
 * @returns {object|undefined}
 */
export function findCoupon(coupons, code) {
  return coupons.find((c) => c.code.toUpperCase() === code.toUpperCase());
}

/**
 * Tells whether a customer has an order with this code.
 * @param {object[]} orders
 * @param {string} email
 * @param {string} code
 * @returns {boolean}
 */
export function hasUsed(orders, email, code) {
  return orders.some((o) => o.email === email && o.code === code);
}

/**
 * Says whether a code may be used for this order. No code is fine.
 * @param {{email: string, code: string, goods: number, coupons: object[], orders: object[], today: string}} input
 * @returns {{error: string}|{percent: number}}
 */
export function checkCoupon({ email, code, goods, coupons, orders, today }) {
  if (!code) return { percent: 0 };
  const coupon = findCoupon(coupons, code);
  if (!coupon) return { error: 'We do not know that code.' };
  if (coupon.until && today > coupon.until) return { error: 'That code has ended.' };
  if (goods < (coupon.minGoods ?? 0)) {
    return { error: `That code needs at least €${(coupon.minGoods / 100).toFixed(2)} of tea.` };
  }
  if (hasUsed(orders, email, code)) return { error: 'You have already used that code.' };
  return { percent: coupon.percent };
}

/**
 * The amount shown to the customer before paying.
 * @param {{price: number, qty: number}[]} lines
 * @param {number} percent discount on the teas
 * @returns {{goods: number, off: number, delivery: number, total: number}}
 */
export function quote(lines, percent) {
  const { goods, delivery } = basket(lines);
  const reduced = discount(goods, percent);
  return { goods, off: goods - reduced, delivery, total: reduced + delivery };
}
