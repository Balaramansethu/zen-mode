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
