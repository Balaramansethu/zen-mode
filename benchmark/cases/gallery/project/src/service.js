import { randomUUID } from 'node:crypto';

/**
 * Adds a photo to the album. The same form sent again changes nothing.
 * @param {object} store
 * @param {{address: string, caption: string, name: string}} photo checked values
 * @param {string} formId id of the form that was sent
 * @returns {object} the stored photo
 */
export function addPhoto(store, photo, formId) {
  const photos = store.read('photos');
  const same = photos.find(
    (p) => p.formId === formId && p.address === photo.address && p.caption === photo.caption && p.name === photo.name,
  );
  if (same) return same;
  const stored = { id: randomUUID(), formId, ...photo, announced: false };
  store.write('photos', [...photos, stored]);
  return stored;
}

/**
 * Removes one photo. An id that is already gone is not an error.
 * @param {object} store
 * @param {string} id
 */
export function removePhoto(store, id) {
  store.write('photos', store.read('photos').filter((p) => p.id !== id));
}

/**
 * @param {object} store
 * @returns {object[]} all photos, newest first
 */
export function album(store) {
  return store.read('photos').toReversed();
}

/**
 * The news entries with the photos that are still in the album, newest entry first.
 * Entries whose photos were all removed are left out.
 * @param {object} store
 * @returns {{day: string, photos: object[]}[]}
 */
export function news(store) {
  const photos = store.read('photos');
  return store
    .read('news')
    .map(({ day, ids }) => ({ day, photos: photos.filter((p) => ids.includes(p.id)) }))
    .filter((entry) => entry.photos.length > 0)
    .toReversed();
}
