// Patches de tecido da empreiteira, da vigilância e dos bombeiros fictícios.
const {createCanvas,GlobalFonts} = require('@napi-rs/canvas')
const fs=require('node:fs')
for (const f of ['bebas','maquina']) GlobalFonts.registerFromPath('ferramentas/fontes/'+f+'.ttf',f)
const tela=createCanvas(1024,768), c=tela.getContext('2d')
c.textAlign='center'
for (const [i,insignia] of [['TAMANDUÁ','OBRAS  E  SERVIÇOS','#391e13','#f6cf69'],
 ['VIGIA','SEGURANÇA','#172426','#d4c496'],['RESGATE','BRIGADA  •  04','#7f3021','#f2d69d']].entries()){
 const [a,b,fundo,tinta]=insignia
 c.save();c.translate(0,i*256); c.fillStyle=fundo;c.fillRect(0,0,1024,256)
 c.strokeStyle=c.fillStyle=tinta;c.lineWidth=5;c.setLineDash([9,4]);c.strokeRect(13,13,998,230)
 c.setLineDash([]);c.lineWidth=6;c.strokeRect(25,25,974,206)
 if(!i){
  c.beginPath();c.moveTo(52,155);c.bezierCurveTo(56,30,163,58,200,107);c.lineTo(271,161);c.lineTo(203,143);c.lineTo(184,173);c.lineTo(157,173);c.lineTo(142,143);c.lineTo(128,172);c.lineTo(102,172);c.lineTo(105,130);c.lineTo(52,155);c.fill()
  c.strokeStyle=fundo;c.lineWidth=18;c.beginPath();c.moveTo(126,76);c.lineTo(161,129);c.lineTo(163,81);c.stroke()
 }else{
  c.beginPath();c.arc(146,125,77,0,Math.PI*2);c.stroke()
  c.font='145px bebas';c.fillText(i===1?'V':'+',146,179)
 }
 c.font='142px bebas';c.fillText(a,615,151,693)
 c.font='47px maquina';c.fillText(b,613,204,640)
 c.restore()
}
fs.writeFileSync('assets/texturas/distintivos.png',tela.toBuffer('image/png'))
