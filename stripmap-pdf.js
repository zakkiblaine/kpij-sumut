(function(root){
  const A4_LANDSCAPE = Object.freeze({width:841.89,height:595.28});
  function pdfNumber(value){
    if(!Number.isFinite(Number(value)))throw new TypeError('Koordinat anotasi PDF tidak valid.');
    return Number(value).toFixed(2).replace(/\.00$/,'');
  }
  function escapePdfString(value){return String(value).replace(/\\/g,'\\\\').replace(/\(/g,'\\(').replace(/\)/g,'\\)')}
  function linkAnnotation(rect,url){
    if(!Array.isArray(rect)||rect.length!==4||rect.some(value=>!Number.isFinite(Number(value))))throw new TypeError('Rect PDF harus berisi empat koordinat.');
    const target=new URL(String(url));
    if(target.protocol!=='https:'||!['youtu.be','youtube.com','www.youtube.com','m.youtube.com'].includes(target.hostname.toLowerCase()))throw new Error('Tautan PDF hanya diizinkan ke YouTube HTTPS.');
    if(Number(rect[0])>=Number(rect[2])||Number(rect[1])>=Number(rect[3]))throw new RangeError('Area klik PDF harus memiliki ukuran positif.');
    return `<< /Type /Annot /Subtype /Link /Rect [${rect.map(pdfNumber).join(' ')}] /Border [0 0 0] /A << /S /URI /URI (${escapePdfString(target.href)}) >> >>`;
  }
  const api={A4_LANDSCAPE,linkAnnotation};
  if(typeof module!=='undefined'&&module.exports)module.exports=api;
  root.STRIPMAP_PDF=api;
})(typeof window!=='undefined'?window:globalThis);
