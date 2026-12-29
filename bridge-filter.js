(function(root){
  function filterBridgesByMinimumLength(bridges, minimumMeters=0){
    if(!Array.isArray(bridges))throw new TypeError('Daftar jembatan harus berupa array.');
    if(!Number.isFinite(Number(minimumMeters))||Number(minimumMeters)<0)throw new RangeError('Batas panjang jembatan tidak valid.');
    return bridges.filter(bridge=>Number.isFinite(Number(bridge.length))&&Number(bridge.length)>=Number(minimumMeters));
  }
  function summarizeBridgeCondition(bridges){
    if(!Array.isArray(bridges))throw new TypeError('Daftar jembatan harus berupa array.');
    const classified=bridges.filter(b=>b.nk!==null&&b.nk!==undefined&&b.nk!==''&&Number.isInteger(Number(b.nk))&&Number(b.nk)>=0&&Number(b.nk)<=5);
    const mantap=classified.filter(b=>Number(b.nk)<=2);
    const mantapLength=mantap.reduce((sum,b)=>sum+(Number(b.length)||0),0);
    const classifiedLength=classified.reduce((sum,b)=>sum+(Number(b.length)||0),0);
    return {mantapUnits:mantap.length,classifiedUnits:classified.length,mantapUnitPct:classified.length?100*mantap.length/classified.length:0,mantapLength,classifiedLength,mantapLengthPct:classifiedLength?100*mantapLength/classifiedLength:0};
  }
  const api={filterBridgesByMinimumLength,summarizeBridgeCondition};
  if(typeof module!=='undefined'&&module.exports)module.exports=api;
  root.BRIDGE_FILTERS=api;
})(typeof window!=='undefined'?window:globalThis);
