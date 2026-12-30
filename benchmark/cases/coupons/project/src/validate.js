/**
 * Checks an order form and tidies its values.
 * @param {{email?: string, code?: string, items?: Record<string, string>}} body
 * @param {object[]} products
 * @returns {{error: string}|{value: {email: string, code: string, lines: object[]}}}
 */
export function validateOrder(body, products) {
  const email = String(body.email ?? '').trim().toLowerCase();
  if (!/^[^\s@]+@[^\s@]+$/.test(email)) return { error: 'Please type a valid email address.' };
  const lines = [];
  for (const [id, raw] of Object.entries(body.items ?? {})) {
    const qty = Number(raw || 0);
    if (!Number.isInteger(qty) || qty < 0 || qty > 20) return { error: 'Choose between 0 and 20 of each tea.' };
    const product = products.find((p) => p.id === id);
    if (!product) return { error: 'One of those teas is not sold any more.' };
    if (qty > 0) lines.push({ id, name: product.name, price: product.price, qty });
  }
  if (lines.length === 0) return { error: 'Choose at least one tea.' };
  return { value: { email, code: String(body.code ?? '').trim(), lines } };
}
