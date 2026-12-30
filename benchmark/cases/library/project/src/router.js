import { borrow, joinWaiting, giveBack } from './service.js';

/**
 * Carries out one request.
 * @param {{store: object, shelf: object, now: () => Date}} deps
 * @param {{method: string, path: string, body: object}} request
 * @returns {{status: number, view: string, data: object}}
 */
export function route({ store, shelf, now }, { method, path, body }) {
  const email = String(body.email ?? '').trim().toLowerCase();
  const answer = (view, data, status = 200) => ({ status, view, data });
  const outcome = (view, result) =>
    result.error
      ? answer('error', { message: result.error, canWait: result.canWait, email, bookId: body.bookId }, 409)
      : answer(view, result);
  if (method === 'POST' && !/^[^\s@]+@[^\s@]+$/.test(email)) {
    return answer('error', { message: 'Please type a valid email address.' }, 400);
  }
  switch (`${method} ${path}`) {
    case 'GET /':
      return answer('shelf', { books: shelf.list() });
    case 'POST /borrow':
      return outcome('borrowed', borrow(store, email, body.bookId, now()));
    case 'POST /wait':
      return outcome('waiting', joinWaiting(store, email, body.bookId));
    case 'POST /return':
      return outcome('returned', giveBack(store, email, body.loanId));
    case 'GET /mine': {
      const books = store.read('books');
      const loans = store
        .read('loans')
        .filter((l) => l.email === email)
        .map((l) => ({ ...l, title: books.find((b) => b.id === l.bookId).title }));
      return answer('mine', { email, loans });
    }
    case 'GET /messages':
      return answer('messages', { messages: store.read('messages').filter((m) => m.email === email) });
    default:
      return answer('error', { message: 'Page not found.' }, 404);
  }
}
