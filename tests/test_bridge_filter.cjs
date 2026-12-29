const test=require('node:test');
const assert=require('node:assert/strict');
const {filterBridgesByMinimumLength}=require('../bridge-filter.js');

test('keeps bridges whose length is at least six meters',()=>{
  const bridges=[{no:'A',length:5.99},{no:'B',length:6},{no:'C',length:8},{no:'D',length:null},{no:'E',length:'6.5'}];
  assert.deepEqual(filterBridgesByMinimumLength(bridges,6).map(bridge=>bridge.no),['B','C','E']);
});

test('six-meter tab keeps all bridge columns and enables horizontal scrolling',()=>{
  const page=require('node:fs').readFileSync(require('node:path').join(__dirname,'../jembatan-6m.html'),'utf8');
  assert.equal((page.match(/<th(?:\s|>)/g)||[]).length,11);
  assert.ok(page.includes('overflow-x:auto'));
  assert.ok(page.includes('min-width:1800px'));
});
test('six-meter table scrolls vertically inside a bounded panel',()=>{
  const page=require('node:fs').readFileSync(require('node:path').join(__dirname,'../jembatan-6m.html'),'utf8');
  assert.ok(page.includes('max-height:390px'));
  assert.ok(page.includes('overflow-y:auto'));
});

test('six-meter table uses compact font and cell spacing',()=>{
  const page=require('node:fs').readFileSync(require('node:path').join(__dirname,'../jembatan-6m.html'),'utf8');
  assert.ok(page.includes('font-size:12px'));
  assert.ok(page.includes('padding:8px 10px'));
});

test('bridge markers use a clearly visible size and bright condition colors',()=>{
  const source=require('node:fs').readFileSync(require('node:path').join(__dirname,'../bridge.js'),'utf8');
  assert.match(source,/Math\.max\(5\.5,Math\.min\(7,5\.5\*scale\*\*\.16\)\)/);
  for(const color of ['#00c853','#ff9100','#ff1744']) assert.ok(source.includes(color),`missing ${color}`);
});

test('both bridge tabs expose separate unit and length-based condition labels',()=>{
  for(const file of ['jembatan.html','jembatan-6m.html']){
    const page=require('node:fs').readFileSync(require('node:path').join(__dirname,'..',file),'utf8');
    assert.match(page,/MANTAP · UNIT JEMBATAN/);
    assert.match(page,/MANTAP · PANJANG JEMBATAN/);
  }
});

test('computes unit and length-weighted bridge condition separately',()=>{
  const {summarizeBridgeCondition}=require('../bridge-filter.js');
  const result=summarizeBridgeCondition([{nk:2,length:100},{nk:3,length:300},{nk:null,length:50}]);
  assert.equal(result.mantapUnits,1);
  assert.equal(result.classifiedUnits,2);
  assert.equal(result.mantapUnitPct,50);
  assert.equal(result.mantapLength,100);
  assert.equal(result.classifiedLength,400);
  assert.equal(result.mantapLengthPct,25);
});

 test('rejects invalid bridge collections and minimum lengths',()=>{
  assert.throws(()=>filterBridgesByMinimumLength(null,6),/array/);
  assert.throws(()=>filterBridgesByMinimumLength([],NaN),/Batas panjang/);
  assert.throws(()=>filterBridgesByMinimumLength([],-1),/Batas panjang/);
});

