const test = require('node:test');
const assert = require('node:assert/strict');
const pdf = require('../stripmap-pdf.js');

test('defines landscape A4 dimensions in PDF points', () => {
  assert.equal(pdf.A4_LANDSCAPE.width, 841.89);
  assert.equal(pdf.A4_LANDSCAPE.height, 595.28);
});

test('creates a clickable YouTube PDF link annotation', () => {
  const annotation = pdf.linkAnnotation([42, 468, 86, 480], 'https://youtu.be/90kouOy4U5U');
  assert.match(annotation, /\/Subtype \/Link/);
  assert.match(annotation, /\/Rect \[42 468 86 480\]/);
  assert.match(annotation, /\/S \/URI \/URI \(https:\/\/youtu\.be\/90kouOy4U5U\)/);
  assert.throws(() => pdf.linkAnnotation([0, 0, 10, 10], 'javascript:alert(1)'), /YouTube/);
});
