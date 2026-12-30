/**
 * Counts the copies of each book that are not lent out.
 * @param {object[]} books
 * @param {object[]} loans open loans
 * @returns {object[]} the books, each with a `free` count
 */
export function countFree(books, loans) {
  return books.map((book) => ({
    ...book,
    free: book.copies - loans.filter((l) => l.bookId === book.id).length,
  }));
}

/**
 * The list shown on the front page. It is built on the first visit and kept,
 * so that the files are not read again for every visitor.
 * @param {object} store
 * @returns {{list(): object[]}}
 */
export function createShelf(store) {
  let kept = null;
  return {
    list() {
      kept ??= countFree(store.read('books'), store.read('loans'));
      return kept;
    },
  };
}
