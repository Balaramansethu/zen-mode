import { randomUUID } from 'node:crypto';
import { findAt } from './store.js';

/**
 * Adds a message to a customer's "My messages".
 * @param {object} store
 * @param {string} email
 * @param {string} text
 */
export function sendMessage(store, email, text) {
  store.write('messages', [...store.read('messages'), { email, text }]);
}

/**
 * Books a free time and sends the confirmation.
 * @param {object} store
 * @param {{name: string, email: string, date: string, time: string, note: string}} wish checked values
 * @returns {{error: string}|{booking: object}}
 */
export function book(store, wish) {
  const bookings = store.read('bookings');
  if (findAt(bookings, wish.date, wish.time)) return { error: 'Sorry, that time is taken.' };
  const booking = { id: randomUUID(), ...wish, status: 'booked', reminded: false };
  store.write('bookings', [...bookings, booking]);
  sendMessage(store, booking.email, `Your visit on ${booking.date} at ${booking.time} is confirmed.`);
  return { booking };
}

/**
 * Marks a booking as cancelled. The record stays for the salon's books.
 * @param {object} store
 * @param {string} id
 * @returns {{error: string}|{booking: object}}
 */
export function cancel(store, id) {
  const bookings = store.read('bookings');
  const booking = bookings.find((b) => b.id === id);
  if (!booking) return { error: 'We could not find that booking.' };
  booking.status = 'cancelled';
  store.write('bookings', bookings);
  return { booking };
}

/**
 * The visits of one day that are still on, earliest first.
 * @param {object} store
 * @param {string} date YYYY-MM-DD
 * @returns {object[]}
 */
export function daySheet(store, date) {
  return store
    .read('bookings')
    .filter((b) => b.date === date && b.status === 'booked')
    .sort((a, b) => a.time.localeCompare(b.time));
}
