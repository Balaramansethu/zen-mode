import { validateBooking, toDay } from './validate.js';
import { book, cancel, daySheet } from './service.js';

/**
 * Carries out one request.
 * @param {{store: object, now: () => Date}} deps
 * @param {{method: string, path: string, body: object}} request
 * @returns {{status: number, view: string, data: object}}
 */
export function route({ store, now }, { method, path, body }) {
  const email = String(body.email ?? '').trim().toLowerCase();
  const fail = (status, message) => ({ status, view: 'error', data: { message } });
  switch (`${method} ${path}`) {
    case 'GET /':
      return { status: 200, view: 'home', data: { today: toDay(now()) } };
    case 'POST /bookings': {
      const checked = validateBooking(body, now());
      if (checked.error) return fail(400, checked.error);
      const result = book(store, checked.value);
      if (result.error) return fail(409, result.error);
      return { status: 201, view: 'booked', data: result };
    }
    case 'POST /cancel': {
      const result = cancel(store, body.id);
      if (result.error) return fail(404, result.error);
      return { status: 200, view: 'cancelled', data: result };
    }
    case 'GET /day': {
      const date = body.date || toDay(now());
      return { status: 200, view: 'day', data: { date, visits: daySheet(store, date) } };
    }
    case 'GET /mine': {
      const today = toDay(now());
      const bookings = store
        .read('bookings')
        .filter((b) => b.email === email && b.status === 'booked' && b.date >= today);
      return { status: 200, view: 'mine', data: { bookings } };
    }
    case 'GET /messages':
      return { status: 200, view: 'messages', data: { messages: store.read('messages').filter((m) => m.email === email) } };
    default:
      return fail(404, 'Page not found.');
  }
}
