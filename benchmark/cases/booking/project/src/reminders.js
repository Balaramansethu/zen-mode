import { toDay } from './validate.js';
import { sendMessage } from './service.js';

/**
 * Sends one reminder for each visit that is on tomorrow.
 * @param {object} store
 * @param {Date} now
 * @returns {number} how many reminders were sent
 */
export function sendReminders(store, now) {
  const tomorrow = toDay(new Date(now.getFullYear(), now.getMonth(), now.getDate() + 1));
  const bookings = store.read('bookings');
  const due = bookings.filter((b) => b.date === tomorrow && b.status === 'booked' && !b.reminded);
  for (const b of due) {
    sendMessage(store, b.email, `Reminder: your visit is tomorrow, ${b.date} at ${b.time}.`);
    b.reminded = true;
  }
  store.write('bookings', bookings);
  return due.length;
}
