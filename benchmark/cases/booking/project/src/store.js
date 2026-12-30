import { readFileSync, writeFileSync, renameSync, existsSync } from 'node:fs';
import { join } from 'node:path';

/**
 * Keeps lists of records as JSON files in one folder.
 * @param {string} dir folder for the files
 * @returns {{read(name: string): object[], write(name: string, rows: object[]): void}}
 */
export function createStore(dir) {
  return {
    read(name) {
      const file = join(dir, `${name}.json`);
      return existsSync(file) ? JSON.parse(readFileSync(file, 'utf8')) : [];
    },
    write(name, rows) {
      const file = join(dir, `${name}.json`);
      writeFileSync(`${file}.tmp`, JSON.stringify(rows, null, 2));
      renameSync(`${file}.tmp`, file);
    },
  };
}

/**
 * Finds the booking recorded for a date and time.
 * @param {object[]} bookings
 * @param {string} date YYYY-MM-DD
 * @param {string} time HH:00
 * @returns {object|null} the first booking with that date and time, or null
 */
export function findAt(bookings, date, time) {
  return bookings.find((b) => b.date === date && b.time === time) ?? null;
}
