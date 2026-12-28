// Mascara original. R: polimento longitudinal, G: riscos e lascas, B: baixo-relevo da .45.
// Rode node ferramentas/marcas.cjs na raiz, com @napi-rs/canvas.
const {createCanvas, GlobalFonts}=require('@napi-rs/canvas')
const fs=require('node:fs')
for(const fonte of ['bebas','maquina']) GlobalFonts.registerFromPath('ferramentas/fontes/'+fonte+'.ttf',fonte)
const w=1024,h=512,tela=createCanvas(w,h), c=tela.getContext('2d')
let s=45
function acaso(){s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296}
c.fillStyle='#000';c.fillRect(0,0,w,h)
for(let i=0;i<2700;i++){
  const x=acaso()*w,y=acaso()*h
  c.lineWidth=0.25+acaso()*1.15;c.strokeStyle='rgba(0,255,0,'+(0.09+acaso()**3*0.9)+')'
  c.beginPath();c.moveTo(x,y);c.lineTo(x+1+acaso()**5*53,y+5*(acaso()-0.5));c.stroke()
}
c.strokeStyle=c.fillStyle='#0000ff';c.lineWidth=4;c.textAlign='center'
c.font='73px bebas';c.fillText('SÉRIE   45',461,244,280)
c.font='35px maquina';c.fillText('Nº  088194',456,298,250)
c.beginPath();c.arc(196,239,59,0,2*Math.PI);c.stroke()
c.beginPath();c.arc(196,239,46,0,2*Math.PI);c.stroke()
c.font='60px bebas';c.fillText('CG',196,261)
for(let i=0;i<3;i++)for(const x of [83,268]) c.fillRect(x+4*i,224+i*13,40-8*i,5)
for(let i=0;i<7;i++){
  c.beginPath();c.moveTo(691+i*33,133);c.lineTo(650+i*33,367);c.lineWidth=12;c.stroke()
}
const mapa=c.getImageData(0,0,w,h)
for(let y=0;y<h;y++){
 const f=acaso()
 for(let x=0;x<w;x++) mapa.data[4*(y*w+x)]=45+f*103+acaso()*85
}
c.putImageData(mapa,0,0)
fs.writeFileSync('assets/texturas/marcas.png',tela.toBuffer('image/png'))
