const test = require('node:test');
const assert = require('node:assert/strict');
const { buildIriPciRniXlsx } = require('../xlsx-export.js');

const sample = [
  { link: '03001', from: 0, to: 10, lane: 'L1', rni: 3.35, iri1: 4.75, iri2: 4.93, pci: 69.07 },
  { link: '03001', from: 0, to: 10, lane: 'R1', rni: 3.7, iri1: 3.75, iri2: 4.31, pci: 82.22 },
  { link: '03002', from: 0, to: 10, lane: 'L1', rni: 2.6, iri1: 5.99, iri2: 5.44, pci: 78.64 },
];

test('exports only the selected route with the chosen semester and Excel headers', () => {
  const bytes = buildIriPciRniXlsx(sample, { routeId: '03001', semester: 'sem2', lintas: 'JALAN LINTAS TIMUR', ppk: 'PPK 4.1' });
  const data = Buffer.from(bytes);
  assert.equal(data.readUInt32LE(0), 0x04034b50);
  assert.equal(data.readUInt32LE(data.length - 22), 0x06054b50);
  const zipAsText = data.toString('utf8');
  assert.match(zipAsText, /IRI SEM 2 · 2026/);
  assert.match(zipAsText, /RNI · lane width \(m\)/);
  assert.match(zipAsText, /PCI · 2026/);
  assert.match(zipAsText, /03001/);
  assert.match(zipAsText, /4\.93/);
  assert.doesNotMatch(zipAsText, /4\.75/);
  assert.doesNotMatch(zipAsText, /03002/);
});

test('xlsx contains the requested RNI and PCI condition fills', () => {
  const data = Buffer.from(buildIriPciRniXlsx(sample, { routeId: '03001', semester: 'sem1', lintas: '', ppk: '' }));
  const text = data.toString('utf8');
  for (const rgb of ['FF239B48', 'FFFFFF00', 'FF9B5A20', 'FFD74732']) assert.ok(text.includes(rgb), `missing fill ${rgb}`);
});
