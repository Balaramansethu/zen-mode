import { randomUUID } from 'node:crypto';
import { countFree } from './shelf.js';

export const LOAN_DAYS = 14;
export const MAX_BOOKS = 3;

/**
 * The local day a number of days after a moment.
 * @param {Date} now
 * @param {number} [days]
 * @returns {string} YYYY-MM-DD
 */
export function dayAfter(now, days = 0) {
  const d = new Date(now.getFullYear(), now.getMonth(), now.getDate() + days);
  const two = (n) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${two(d.getMonth() + 1)}-${two(d.getDate())}`;
}

/**
 * Adds a message for a neighbour.
 * @param {object} store
 * @param {string} email
 * @param {string} text
 */
export function sendMessage(store, email, text) {
  store.write('messages', [...store.read('messages'), { email, text }]);
}

/**
 * Lends a free copy to a neighbour and takes them off that book's waiting list.
 * @param {object} store
 * @param {string} email
 * @param {string} bookId
 * @param {Date} now
 * @returns {{error: string, canWait?: boolean}|{loan: object, title: string}}
 */
export function borrow(store, email, bookId, now) {
  const loans = store.read('loans');
  const book = countFree(store.read('books'), loans).find((b) => b.id === bookId);
  if (!book) return { error: 'We do not have that book.' };
  const mine = loans.filter((l) => l.email === email);
  if (mine.some((l) => l.bookId === bookId)) return { error: 'You already have this book.' };
  if (mine.length >= MAX_BOOKS) return { error: `You already have ${MAX_BOOKS} books. Please return one first.` };
  if (book.free < 1) return { error: 'All copies are out.', canWait: true };
  const loan = { id: randomUUID(), bookId, email, due: dayAfter(now, LOAN_DAYS), reminded: false };
  store.write('loans', [...loans, loan]);
  store.write('waiting', store.read('waiting').filter((w) => !(w.email === email && w.bookId === bookId)));
  return { loan, title: book.title };
}

/**
 * Puts a neighbour at the end of the waiting list of a book that is all out.
 * @param {object} store
 * @param {string} email
 * @param {string} bookId
 * @returns {{error: string}|{place: number, title: string}}
 */
export function joinWaiting(store, email, bookId) {
  const loans = store.read('loans');
  const book = countFree(store.read('books'), loans).find((b) => b.id === bookId);
  if (!book) return { error: 'We do not have that book.' };
  if (loans.some((l) => l.email === email && l.bookId === bookId)) return { error: 'You already have this book.' };
  if (book.free > 0) return { error: 'A copy is free, you can borrow it now.' };
  const waiting = store.read('waiting');
  if (!waiting.some((w) => w.email === email && w.bookId === bookId)) {
    waiting.push({ email, bookId, told: false });
    store.write('waiting', waiting);
  }
  const queue = waiting.filter((w) => w.bookId === bookId);
  return { place: queue.findIndex((w) => w.email === email) + 1, title: book.title };
}

/**
 * Closes a loan and tells the first person waiting who has not been told yet.
 * @param {object} store
 * @param {string} email
 * @param {string} loanId
 * @returns {{error: string}|{title: string}}
 */
export function giveBack(store, email, loanId) {
  const loans = store.read('loans');
  const loan = loans.find((l) => l.id === loanId && l.email === email);
  if (!loan) return { error: 'We could not find that loan.' };
  store.write('loans', loans.filter((l) => l !== loan));
  const { title } = store.read('books').find((b) => b.id === loan.bookId);
  const waiting = store.read('waiting');
  const next = waiting.find((w) => w.bookId === loan.bookId && !w.told);
  if (next) {
    sendMessage(store, next.email, `"${title}" is back. It is being kept for you.`);
    next.told = true;
    store.write('waiting', waiting);
  }
  return { title };
}
