import { randomUUID } from 'node:crypto';
import { validatePhoto } from './validate.js';
import { addPhoto, removePhoto, album, news } from './service.js';

/**
 * Carries out one request.
 * @param {{store: object}} deps
 * @param {{method: string, path: string, body: object}} request
 * @returns {{status: number, view: string, data: object}}
 */
export function route({ store }, { method, path, body }) {
  const showAlbum = (status, extra = {}) => ({
    status,
    view: 'album',
    data: { photos: album(store), formId: randomUUID(), errors: [], typed: {}, ...extra },
  });
  switch (`${method} ${path}`) {
    case 'GET /':
      return showAlbum(200);
    case 'POST /add': {
      const { errors, value } = validatePhoto(body);
      if (errors.length > 0) return showAlbum(400, { errors, typed: body });
      addPhoto(store, value, body.formId);
      return showAlbum(200);
    }
    case 'POST /remove':
      removePhoto(store, body.id);
      return showAlbum(200);
    case 'GET /news':
      return { status: 200, view: 'news', data: { entries: news(store) } };
    default:
      return { status: 404, view: 'missing', data: {} };
  }
}
