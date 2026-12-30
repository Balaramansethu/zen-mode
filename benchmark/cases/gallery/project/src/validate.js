/**
 * Checks the "Add" form. The caption and the name stay exactly as typed.
 * @param {{address?: string, caption?: string, name?: string}} body
 * @returns {{errors: string[], value: {address: string, caption: string, name: string}}}
 */
export function validatePhoto(body) {
  const value = {
    address: String(body.address ?? '').trim(),
    caption: String(body.caption ?? ''),
    name: String(body.name ?? ''),
  };
  const errors = [];
  const url = URL.parse(value.address);
  if (!value.address) errors.push('Please paste the web address of the photo.');
  else if (!url || !/^https?:\/\//i.test(value.address)) {
    errors.push('That is not a web address. It must start with http:// or https://.');
  }
  if (!value.caption.trim()) errors.push('Please write a caption.');
  if (!value.name.trim()) errors.push('Please write your name.');
  return { errors, value };
}
