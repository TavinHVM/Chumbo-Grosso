// Mural do quarto 34 na edição pública. Só silhuetas desenhadas, sem retratos.
// Na raiz do projeto, com @napi-rs/canvas disponível, rode node ferramentas/recortes.cjs.
const {createCanvas,GlobalFonts}=require('@napi-rs/canvas')
const fs=require('node:fs')
GlobalFonts.registerFromPath('ferramentas/fontes/bebas.ttf','Letra')
GlobalFonts.registerFromPath('ferramentas/fontes/maquina.ttf','Maquina')
const papel=createCanvas(1536,576), c=papel.getContext('2d')
let semente=34
function sorte(){semente=(Math.imul(semente,1664525)+1013904223)>>>0;return semente/4294967296}
function caixa(x,y,l,a,cor){c.fillStyle=cor;c.fillRect(x,y,l,a)}
function elipse(x,y,l,a,cor){
 c.fillStyle=cor;c.beginPath();c.ellipse(x,y,l,a,0,0,Math.PI*2);c.fill()
}
function forma(cor,...pontos){
 c.fillStyle=cor;c.beginPath();c.moveTo(pontos[0],pontos[1])
 for(let i=2;i<pontos.length;i+=2)c.lineTo(pontos[i],pontos[i+1])
 c.closePath();c.fill()
}
const sombra='#1d1e1e',luz='#e5d8b9',chumbo='#484540'
function sobretudo(x,y,t,flor,k){
 c.save();c.translate(x,y);c.scale(t,t)
 if([0,4,5].includes(k))c.scale(-1,1)
 const passo=[14,3,1,20,4,9,12,2][k]
 forma(sombra,-16,-77,-2,-76,-7-passo,-24,-10-passo,-13,-1-passo,-8,-3-passo,-5,-21-passo,-6,-19-passo,-19)
 forma(sombra,0,-76,16,-75,16+passo,-9,27+passo,-5,28+passo,0,4+passo,0)
 forma(sombra,-21,-144,-12,-149,8,-150,19,-141,15,-100,29,-49,-11,-52,-26,-49,-33-passo,-46,-21,-89)
 forma(sombra,-9,-143,-9,-161,7,-163,9,-145,17,-138,-2,-131)
 elipse(0,-166,13,16,sombra)
 elipse(-2,-176,15,9,sombra)
 for(let i=0;i<12;i++)elipse(sorte()*22-13,sorte()*6-181,4,4,sombra)
 forma(sombra,10,-175,16,-165,13,-164,11,-155,4,-154)
 forma('#9c8c72',-21,-143,0,-131,-15,-136,-7,-119)
 forma(chumbo,-17,-139,-9,-132,-12,-111,-21,-94,-29,-89)
 forma(sombra,-19,-142,-23,-137,-34,-87,-28,-85,-14,-119)
 if(flor)forma(sombra,18,-143,28,-117,43,-120,45,-112,20,-102,12,-129)
 else forma(sombra,17,-140,22,-129,25,-110,27+passo,-94,24+passo,-88,16,-103,10,-129)
 forma(chumbo,-4,-103,-7,-64,-12-passo,-54,-4,-58,0,-78)
 if(flor){
  forma(chumbo,48,-141,56,-157,45,-111,41,-110)
  for(let i=0;i<10;i++)elipse(51+sorte()*18-9,-154+sorte()*17,4,5,i%2?luz:'#a39679')
 }
 c.restore()
}
for(let k=0;k<8;k++){
 c.save();c.translate(k%4*384,Math.floor(k/4)*288)
 c.beginPath();c.rect(0,0,384,288);c.clip()
 const ceu=c.createLinearGradient(0,0,0,280)
 ceu.addColorStop(0,k%2?'#827d71':'#aca28b');ceu.addColorStop(.68,luz);ceu.addColorStop(1,chumbo)
 caixa(0,0,384,288,ceu)
 c.translate(192,144);c.rotate((sorte()-.5)*.16)
 const escala=[1.1,1,1.12,1.22,1.43,1.04,1.21,1.17][k]
 c.scale(escala,escala);c.translate(-192,-144+(k===4?21:0))
 for(let i=0;i<24;i++){
  const t=i*20-26,h=54+sorte()*95
  caixa(t,209-h,24,h,'#766f61')
  for(let j=0;j<5;j++)if(sorte()<.5)caixa(t+7,217-h+j*18,6,8,luz)
 }
 caixa(-30,205,450,120,'#a09780')
 if([0,3,7].includes(k)){
  for(const x of [6,77,148]){
   caixa(x,57,68,142,chumbo);forma(sombra,x-3,57,x+34,25,x+71,57)
   caixa(x+5,57,14,142,'#8f8675')
   for(let i=0;i<11;i++)caixa(x,60+i*13,68,1,'#615c52')
  }
  caixa(-10,168,185,44,sombra)
 }else if([1,4,6].includes(k)){
  caixa(48,18,372,183,chumbo);caixa(64,89,270,110,luz)
  for(let i=0;i<5;i++)caixa(76+i*58,89,6,110,sombra)
  caixa(48,157,320,48,sombra);caixa(29,29,357,45,sombra)
  c.fillStyle=luz;c.font='38px Letra';c.fillText('BAR DO TONHO',148,65)
 }else{
  for(const x of [18,87,286,335]){
   caixa(x-19,169,55,47,chumbo);caixa(x+5,109,8,70,chumbo);caixa(x-12,126,41,8,chumbo)
  }
 }
 for(let i=0;i<160;i++)caixa(sorte()*420-15,206+87*sorte(),sorte()*40,1,sorte()<.6?chumbo:luz)
 const x=[230,120,195,280,224,140,170,242][k]
 elipse(x-50,249,88,6,'#585248');sobretudo(x,249,[1,.84,1.15,.71,1.32,.88,1.13,1.12][k],k===2||k===5,k)
 if(k===7||k===1||k===5){
  for(let i=0;i<140;i++)caixa(420*sorte()-13,300*sorte(),1,4+19*sorte(),'#decdb577')
 }
 if(k%3===0)caixa(28,-30,24,360,sombra)
 if(k%2===1)forma(sombra,320,-40,355,-40,405,325,372,325)
 c.restore()
}
const dados=c.getImageData(0,0,1536,576)
for(let i=0;i<dados.data.length;i+=4){
 const x=(i/4)%384-192, y=Math.floor(i/6144)%288-144
 const tom=(sorte()+sorte()-1)*42-0.0008*(x*x+y*y)
 for(let j=0;j<3;j++)dados.data[i+j]+=tom
}
c.putImageData(dados,0,0)
for(let k=0;k<8;k++){
 const x=k%4*384,y=Math.floor(k/4)*288
 c.font='16px Maquina';c.fillStyle='#ffcd94'
 c.fillText('15 12 '+[89,89,90,91,92,93,94,94][k],x+266,y+269)
}
fs.writeFileSync('assets/cenario/tex/recortes.png',papel.toBuffer('image/png'))
