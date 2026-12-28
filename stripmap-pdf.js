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
  function hundredMeterSeparators({x0,trackWidth,pageStart,pageEnd,laneY,laneHeight=17}){
    const values=[x0,trackWidth,pageStart,pageEnd,laneY,laneHeight].map(Number);
    if(values.some(value=>!Number.isFinite(value)))throw new TypeError('Nilai garis STA PDF harus berupa angka.');
    [x0,trackWidth,pageStart,pageEnd,laneY,laneHeight]=values;
    if(trackWidth<=0||laneHeight<=0||pageEnd<=pageStart)throw new RangeError('Rentang STA dan ukuran strip harus positif.');
    const pageLength=pageEnd-pageStart;
    let output='0.30 0.37 0.44 RG 0.38 w [1.8 2.2] 0 d\n';
    for(let station=Math.floor(pageStart/100)*100+100;station<pageEnd;station+=100){
      const x=x0+((station-pageStart)/pageLength)*trackWidth;
      output+=`${pdfNumber(x)} ${pdfNumber(laneY)} m ${pdfNumber(x)} ${pdfNumber(laneY+laneHeight)} l S\n`;
    }
    return output+'[] 0 d\n';
  }
  const api={A4_LANDSCAPE,linkAnnotation,hundredMeterSeparators};
  if(typeof module!=='undefined'&&module.exports)module.exports=api;
  root.STRIPMAP_PDF=api;
})(typeof window!=='undefined'?window:globalThis);
