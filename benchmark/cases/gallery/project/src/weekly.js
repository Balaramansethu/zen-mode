/**
 * On a Sunday, writes one news entry with the photos not announced before.
 * @param {object} store
 * @param {Date} now
 * @returns {number} how many photos were announced
 */
export function writeNews(store, now) {
  if (now.getDay() !== 0) return 0;
  const two = (n) => String(n).padStart(2, '0');
  const day = `${now.getFullYear()}-${two(now.getMonth() + 1)}-${two(now.getDate())}`;
  const entries = store.read('news');
  if (entries.some((e) => e.day === day)) return 0;
  const photos = store.read('photos');
  const fresh = photos.filter((p) => !p.announced);
  if (fresh.length === 0) return 0;
  store.write('news', [...entries, { day, ids: fresh.map((p) => p.id) }]);
  for (const p of fresh) p.announced = true;
  store.write('photos', photos);
  return fresh.length;
}
