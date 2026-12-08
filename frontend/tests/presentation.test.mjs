import test from 'node:test';
import assert from 'node:assert/strict';
import { highlightedParts, terminal, label, date } from '../src/services/presentation.js';

test('diff spans use passage-relative offsets', () => {
  const parts = highlightedParts({ start: 10, text: '15 days' }, [{ old_start: 10, old_end: 12 }], 'old');
  assert.deepEqual(parts, [{ text: '15', changed: true }, { text: ' days', changed: false }]);
});
test('Python code-point offsets do not split emoji in JavaScript', () => {
  const parts = highlightedParts({ start: 20, text: '📄 30 days' }, [{ new_start: 22, new_end: 24 }], 'new');
  assert.deepEqual(parts, [{ text: '📄 ', changed: false }, { text: '30', changed: true }, { text: ' days', changed: false }]);
});
test('unchanged text and empty insertion spans are preserved', () => {
  assert.deepEqual(highlightedParts({ start: 0, text: '<script>source</script>' }, [], 'old'), [{ text: '<script>source</script>', changed: false }]);
  assert.deepEqual(highlightedParts(null, [], 'old'), []);
});
test('terminal statuses stop job polling', () => {
  assert.ok(terminal('completed')); assert.ok(terminal('failed'));
  for (const status of ['queued', 'retrieving', 'analyzing']) assert.equal(terminal(status), false);
});
test('presentation labels do not imply confidence or change raw values', () => {
  assert.equal(label('INSUFFICIENT_EVIDENCE'), 'Insufficient evidence');
  assert.notEqual(date('2026-12-01T12:30:00'), 'Invalid Date');
});
