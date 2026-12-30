export const HOURS = ['09:00', '10:00', '11:00', '12:00', '13:00', '14:00', '15:00', '16:00'];

/**
 * Turns a moment into its local calendar day.
 * @param {Date} date
 * @returns {string} YYYY-MM-DD
 */
export function toDay(date) {
  const two = (n) => String(n).padStart(2, '0');
  return `${date.getFullYear()}-${two(date.getMonth() + 1)}-${two(date.getDate())}`;
}

/**
 * Checks a booking form and tidies its values.
 * @param {{name?: string, email?: string, date?: string, time?: string, notes?: string}} body
 * @param {Date} now
 * @returns {{error: string}|{value: {name: string, email: string, date: string, time: string, note: string}}}
 */
export function validateBooking(body, now) {
  const name = String(body.name ?? '').trim();
  const email = String(body.email ?? '').trim().toLowerCase();
  const { date = '', time = '' } = body;
  if (!name) return { error: 'Please type your name.' };
  if (!/^[^\s@]+@[^\s@]+$/.test(email)) return { error: 'Please type a valid email address.' };
  const start = new Date(`${date}T${time}`);
  if (!/^\d{4}-\d{2}-\d{2}$/.test(date) || Number.isNaN(start.getTime()) || toDay(start) !== date) {
    return { error: 'Please pick a real day.' };
  }
  if (!HOURS.includes(time)) return { error: 'Please pick one of the listed times.' };
  if (start <= now) return { error: 'That time has already gone by.' };
  return { value: { name, email, date, time, note: String(body.notes ?? '').trim() } };
}
