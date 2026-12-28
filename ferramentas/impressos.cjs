// Arte de papelaria do jogo. Na raiz, com @napi-rs/canvas, rode node ferramentas/impressos.cjs.
const { createCanvas, GlobalFonts } = require('@napi-rs/canvas')
const fs = require('node:fs')
for (const nome of ['bebas','maquina','shrikhand','yellowtail','bowlby-one']) {
  if (!GlobalFonts.registerFromPath('ferramentas/fontes/'+nome+'.ttf',nome)) throw Error(nome)
}
const tela = createCanvas(2048,1536), c = tela.getContext('2d')
const papel='#e2cca0', carmim='#a12b21', azul='#142f35', ouro='#e4a338', preto='#211e19'
let semente=19941215
function sorte() {semente = (Math.imul(1664525,semente)+1013904223)>>>0;return semente/4294967296}
function faixa(x,y,l,a,cor){c.fillStyle=cor;c.fillRect(x,y,l,a)}
function bola(x,y,r,cor){c.fillStyle=cor;c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fill()}
function caixa(x,y,l,a,cor,p=4){c.strokeStyle=cor;c.lineWidth=p;c.strokeRect(x,y,l,a)}
function texto(t,y,tam,cor,fonte='bebas',x=256,max=406){
  c.font=tam+'px "'+fonte+'"';c.fillStyle=cor;c.textAlign='center';c.fillText(t,x,y,max)
}
function cartaz(i,cor){
  c.resetTransform();c.translate(i%4*512,Math.floor(i/4)*768)
  faixa(0,0,512,768,cor)
}
function raios(x,y,r,n,cor){
  c.save();c.translate(x,y);c.fillStyle=cor
  for(let i=0;i<n;i++){c.rotate(2*Math.PI/n);c.beginPath();c.moveTo(0,0);c.lineTo(r,0);c.lineTo(r,1.66*r/n);c.fill()}
  c.restore()
}
cartaz(0,papel)
caixa(22,22,468,724,carmim,7)
faixa(34,36,444,370,carmim)
raios(256,230,168,30,ouro)
bola(256,230,140,azul);bola(260,226,128,preto);bola(277,203,77,papel)
texto('8',245,116,preto,'bowlby-one',277)
texto('BAR DO TONHO',90,46,papel)
texto('Torneio de',478,87,azul,'yellowtail')
texto('SINUCA',620,172,carmim,'bowlby-one')
faixa(43,638,426,4,azul)
texto('DOMINGO   •   18 DE DEZEMBRO',691,49,azul)
texto('DUPLAS  /  INSCRIÇÕES NO BALCÃO',725,25,preto,'maquina')
cartaz(1,'#182822')
caixa(18,18,476,732,'#9d9981',3)
texto('Hoje tem',152,131,'#f3dab6','yellowtail')
faixa(58,189,398,4,papel)
for(const [i,[prato,valor]] of [['Caldinho','0,60'],['Empada','0,35'],['Café','0,15'],['Pinga','0,30']].entries()){
  texto(prato,287+i*91,72,'#e3dfbc','yellowtail',161,220)
  texto(valor,287+i*91,70,'#dac27d','yellowtail',391,136)
}
faixa(58,612,398,3,papel)
texto('A FICHA É NO CAIXA',701,55,papel)
cartaz(2,'#d9c6a2')
faixa(30,28,452,87,preto)
texto('FOLHA DO CENTRO',93,65,papel,'bowlby-one')
texto('GOIÂNIA    14 DE DEZEMBRO DE 1994    ANO VI',143,18,preto,'maquina')
faixa(30,158,452,5,preto)
texto('MAIS UM PARADO',250,99,preto)
texto('NA RODOVIÁRIA',338,99,preto)
faixa(32,360,272,193,'#897863')
for (let i=0;i<10;i++) faixa(35+i*27,371+sorte()*51,12,124,preto)
faixa(32,471,272,81,'#433e32');faixa(80,433,166,74,'#b09e7c')
for (let i=0;i<6;i++) faixa(86+25*i,439,20,30,preto)
bola(112,508,16,preto);bola(217,508,16,preto)
for (let j=0;j<3;j++)for(let i=0;i<32;i++) if(j===2||i>17)
  faixa(32+153*j,365+i*11,64+sorte()*74,4,preto)
texto('ESPORTES    |    A FINAL FICA PRA DOMINGO',745,17,preto,'maquina')
cartaz(3,ouro)
raios(256,370,242,32,'#c77c33')
caixa(23,23,466,722,azul,9)
texto('CLUBE DA VILA',102,66,azul)
texto('Último',218,105,carmim,'yellowtail')
texto('Forró',357,142,azul,'shrikhand')
texto('do ano',463,126,azul,'yellowtail')
faixa(38,507,436,110,carmim)
texto('SÁBADO   17 DEZ',591,84,papel)
texto('ZÉ PREÁ E SEU TRIO',691,66,azul)
texto('A PARTIR DAS NOVE',730,25,azul,'maquina')
cartaz(4,'#d9c49b')
texto('BAR DO TONHO',94,73,carmim)
texto('COMANDA    Nº 0148',146,32,preto,'maquina')
caixa(41,173,430,545,'#526456')
faixa(340,173,3,545,'#526456')
for(let i=0;i<10;i++) faixa(41,219+i*50,430,2,'#526456')
for(const [i,t] of ['3 cafés','1 pastel','2 fichas'].entries())texto(t,259+50*i,41,azul,'yellowtail',169)
texto('14 / 12',650,51,azul,'yellowtail',152)
cartaz(5,'#133740')
caixa(18,18,476,732,papel,10)
caixa(33,33,446,702,papel,3)
texto('SETOR',139,63,papel)
texto('CENTRAL',232,89,papel,'bowlby-one')
faixa(54,270,404,5,papel)
texto('148',566,328,papel)
texto('GOIÂNIA',692,82,papel)
cartaz(6,'#dfbc76')
caixa(20,20,472,728,carmim,10)
texto('CAFÉ',198,162,carmim,'bowlby-one')
bola(256,382,170,azul);bola(361,387,51,papel);bola(361,387,35,azul)
faixa(139,344,211,105,papel);bola(245,425,91,papel)
c.fillStyle=preto;c.beginPath();c.ellipse(244,346,105,20,0,0,Math.PI*2);c.fill()
texto('Corumbá',632,105,carmim,'shrikhand')
texto('TORRADO AQUI EM GOIÁS',707,49,azul)
cartaz(7,'#dcceac')
faixa(13,16,486,150,carmim)
texto('DEZEMBRO 1994',121,86,papel)
texto('15',524,452,preto)
texto('QUINTA-FEIRA',642,84,carmim)
texto('Armazém São Dimas',723,54,azul,'yellowtail')
// Falhas de tinta, dobra horizontal, fibra e borda escurecida.
const tinta=c.getImageData(0,0,2048,1536)
const px=tinta.data
for(let y=0;y<1536;y++)for(let x=0;x<2048;x++){
  const u=x%512,v=y%768,k=(y*2048+x)*4
  const d=Math.min(u,v,512-u,768-v)
  const dobra=Math.abs(v-385-1.8*Math.sin(u/46))
  const base=0.92-0.29*Math.exp(-d/17)+0.05*Math.cos(u/89+v/53)+0.12*(sorte()-0.5)
  const sal=(sorte()<0.012?54:0)+(sorte()-0.5)*22+(dobra<1.6?27:0)
  for(let j=0;j<3;j++)px[k+j]=px[k+j]*base+sal
}
c.resetTransform();c.putImageData(tinta,0,0)
fs.writeFileSync('assets/cenario/tex/impressos.png',tela.toBuffer('image/png'))
