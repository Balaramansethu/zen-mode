import { dayAfter, sendMessage } from './service.js';

/**
 * Sends one reminder for each loan that is past its return day.
 * @param {object} store
 * @param {Date} now
 * @returns {number} how many reminders were sent
 */
export function remindLate(store, now) {
  const today = dayAfter(now);
  const books = store.read('books');
  const loans = store.read('loans');
  const late = loans.filter((l) => l.due < today && !l.reminded);
  for (const loan of late) {
    const { title } = books.find((b) => b.id === loan.bookId);
    sendMessage(store, loan.email, `"${title}" was due back on ${loan.due}. Please return it.`);
    loan.reminded = true;
  }
  store.write('loans', loans);
  return late.length;
}
