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

test('draws a subtle dashed separator at every interior 100 m STA', () => {
  const lines = pdf.hundredMeterSeparators({ x0: 10, trackWidth: 30, pageStart: 0, pageEnd: 300, laneY: 20, laneHeight: 17 });
  assert.match(lines, /\[1\.8 2\.2\] 0 d/);
  assert.match(lines, /20 20 m 20 37 l S/);
  assert.match(lines, /30 20 m 30 37 l S/);
  assert.equal((lines.match(/ l S/g) || []).length, 2);
  assert.match(lines, /\[\] 0 d/);
  assert.throws(() => pdf.hundredMeterSeparators({ x0: 10, trackWidth: 30, pageStart: 300, pageEnd: 0, laneY: 20 }), /positif/);
});
