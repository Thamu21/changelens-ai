export const label = value => String(value ?? 'Unknown').replaceAll('_', ' ').toLowerCase().replace(/^\w/, c => c.toUpperCase());
export const terminal = status => ['completed', 'failed'].includes(status);
export const date = value => {
  if (!value) return 'Not available';
  const utc = /(?:Z|[+-]\d{2}:\d{2})$/.test(value) ? value : `${value}Z`;
  return new Date(utc).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' });
};

// Python source offsets count Unicode code points; JS string offsets count UTF-16 units.
// This only renders backend-produced edit spans; it does not compute a new diff.
export function highlightedParts(reference, edits, side) {
  if (!reference) return [];
  const chars = Array.from(reference.text);
  const spans = edits.map(e => [Math.max(0, e[`${side}_start`] - reference.start), Math.min(chars.length, e[`${side}_end`] - reference.start)])
    .filter(([a, b]) => b > a).sort((a, b) => a[0] - b[0]);
  const parts = []; let cursor = 0;
  for (const [start, end] of spans) {
    if (start > cursor) parts.push({ text: chars.slice(cursor, start).join(''), changed: false });
    if (end > cursor) parts.push({ text: chars.slice(Math.max(start, cursor), end).join(''), changed: true });
    cursor = Math.max(cursor, end);
  }
  if (cursor < chars.length) parts.push({ text: chars.slice(cursor).join(''), changed: false });
  return parts;
}
