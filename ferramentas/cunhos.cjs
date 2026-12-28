// Inscrições fictícias no metal. Rodar da raiz com node e @napi-rs/canvas.
const {createCanvas,GlobalFonts} = require('@napi-rs/canvas')
const fs=require('node:fs')
for (const f of ['bebas','maquina','yellowtail']) GlobalFonts.registerFromPath('ferramentas/fontes/'+f+'.ttf',f)
const selos=[
 ['ESTRELA','38   /   074836'],['Cerrado','CAL. 12   •   0682'],
 ['Nº 01904','LOTE  7  /  94'],['ÁGUIA','SÉRIE  50'],
 ['R   0 4 1 9','Nº   20953'],['ESPECIAL','SÉRIE 12    •    2056'],
 ['Continental','Nº  380-076'],['Nº 17894','SÉRIE  04'],
 ['03','PATRIMÔNIO'],['VIGIA','Nº  020218'],
 ['GOIÁS','AÇO  CARBONO'],['CG','GOIÂNIA']
]
const tela=createCanvas(1024,1536), c=tela.getContext('2d')
c.fillStyle='#000';c.fillRect(0,0,tela.width,tela.height)
c.strokeStyle=c.fillStyle='#fff'; c.textAlign='center'
for (const [i,[a,b]] of selos.entries()){
 c.save(); c.translate(i%2*512,Math.floor(i/2)*256)
 const centro=(i===8 || i===4)
 if(!centro){
  c.lineWidth=7
  c.beginPath();c.arc(85,119,59,0,Math.PI*2);c.stroke()
  c.beginPath()
  for(let j=0;j<10;j++){
   const r=j%2?16:43, t=Math.PI*(j/5-.5)
   c.lineTo(85+Math.cos(t)*r,119+Math.sin(t)*r)
  }
  c.closePath();c.fill()
 }else{
  c.lineWidth=8;c.strokeRect(33,29,446,198)
 }
 const x=centro?256:327
 c.font= i===1 || i===6 ? '96px yellowtail' : i===8 ? '127px bebas':'104px bebas'
 c.fillText(a,x,143,centro?385:313)
 c.font='42px maquina';c.fillText(b,x,197,centro?389:336)
 c.restore()
}
fs.writeFileSync('assets/texturas/cunhos.png',tela.toBuffer('image/png'))
