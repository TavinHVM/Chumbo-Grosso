# Monta o trailer: cada corte cai numa batida (120 bpm, 0,5 s). Uso: python monta.py
import subprocess, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
U='/mnt/user-data/uploads/Projetos/chumbo-claude/build/trailer/'; Q='/home/claude/chumbo-grosso/assets/quadrinhos/'; F='/home/claude/chumbo-grosso/ferramentas/fontes/'
os.chdir('/home/claude/trailer')
# (clipe, quadro inicial, segundos, velocidade, zoom)
C=[('rua',150,2.5,1,1),('rosto',200,1.5,1,1.06),('#a1',0,1.25,1,1.10),('#a6',0,.75,1,1.12),('doutor',250,1.75,1,1),('preto',0,.25,1,1),
('balcao',146,1.0,1,1),('estacao',150,1.0,1,1),('tunel',198,1.5,1,1),('facao',165,1.0,1,1),('frio',160,.5,1,1),
('camara',255,1.0,1,1),('#c3',0,.5,1,1.08),('celine',205,1.5,1,1),('hotel',150,1.0,1,1),('corredor',205,1.0,1,1),('praca',150,.5,1,1),('plataforma',165,1.0,1,1),('secretaria',150,.5,1,1),
('voo',182,2.0,.64,1),('janela',262,2.0,1,1),
('mesas',180,.5,1,1),('tunel',262,.75,1,1),('#d6',0,.25,1,1.1),('facao',222,.5,1,1),('#l1',0,.25,1,1.1),('corredor',270,.5,1,1),('galeria',150,.25,1,1),('#z3',0,.25,1,1.1),('balcao',212,.25,1,1),('#f2',0,.25,1,1.12),('voo',232,.25,.8,1),
('fim',0,5.6,1,1)]
import sys; SO=[int(x) for x in sys.argv[1:]]
def r(*a): subprocess.run(['ffmpeg','-v','error','-y',*map(str,a)],check=True)
V=['-c:v','libx264','-preset','veryfast','-crf','12','-pix_fmt','yuv420p','-r','60','-c:a','pcm_s16le','-ar','48000','-ac','2']
def quadrinho(n):
    a=Image.open(Q+n+'.jpg').convert('RGB'); e=max(1920/a.width,1080/a.height); a=a.resize((round(a.width*e)+1,round(a.height*e)+1),Image.LANCZOS)
    x=(a.width-1920)//2; y=int((a.height-1080)*.4); a.crop((x,y,x+1920,y+1080)).save(f'm/{n}.png')
def fonte(n,t): return ImageFont.truetype(F+n+'.ttf',t)
def texto(arq,linhas,f,y,x=None,esp=0,cor=(238,228,205)):
    im=Image.new('RGBA',(1920,1080),(0,0,0,0)); so=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(im); ds=ImageDraw.Draw(so)
    for l in linhas:
        w=sum(f.getlength(c)+esp for c in l)-esp; px=(1920-w)/2 if x is None else x
        for c in l:
            ds.text((px,y),c,font=f,fill=(0,0,0,235)); d.text((px,y),c,font=f,fill=cor+(255,)); px+=f.getlength(c)+esp
        y+=f.size*1.12
    b=so.filter(ImageFilter.GaussianBlur(9)); b=Image.alpha_composite(b,so.filter(ImageFilter.GaussianBlur(3))); Image.alpha_composite(b,im).save(arq)
maq=fonte('maquina',60); beb=fonte('bebas',190)
T=[]
lugar='Goiânia, dezembro de 1994.'
for i in range(1,len(lugar)+1): texto(f'm/l{i:02d}.png',[lugar[:i]],maq,900,150); 
texto('m/t1.png',['Há seis anos ele lacrou um caminhão.'],maq,900,150); texto('m/t2.png',['Tinha alguma coisa batendo lá dentro.'],maq,900,150)
texto('m/t3.png',['Agora ele vai atrás do dono da carga.'],maq,900,150)
texto('m/b1.png',['SETE FASES'],beb,440,None,10); texto('m/b2.png',['DOZE ARMAS'],beb,440,None,10); texto('m/b3.png',['NENHUMA PRESSA'],beb,790,None,10)

TX={0:[(f'm/l{i:02d}.png',.35+(i-1)*.045,(.35+i*.045) if i<len(lugar) else 9) for i in range(1,len(lugar)+1)],1:[('m/t1.png',.12,9)],2:[('m/t2.png',0,9)],4:[('m/t3.png',.15,9)],7:[('m/b1.png',0,9)],11:[('m/b2.png',0,9)],19:[('m/b3.png',.25,1.8)]}
def queima(s,i):
    if i not in TX: return
    ds=' '.join
    a=[]; fc=''; ant='0:v'
    for j,(p,x,y) in enumerate(TX[i]):
        a+=['-loop',1,'-framerate',60,'-i',p]; fc+=f"[{ant}][{j+1}]overlay=shortest=1:enable='gte(t,{x:.3f})*lt(t,{y:.3f})'[o{j}];"; ant=f'o{j}'
    r('-i',s,*a,'-filter_complex',fc[:-1],'-map',f'[{ant}]','-map','0:a',*V,'m/tx.mkv'); os.replace('m/tx.mkv',s)
t=0; lista=[]
for i,(n,q,d,v,z) in enumerate(C):
    s=f'm/{i:02d}.mkv'; k=round(d*60)
    if n=='fim': break
    if SO and i not in SO: lista.append(s); t+=d; continue
    if n=='preto': r('-f','lavfi','-i',f'color=black:s=1920x1080:r=60:d={d}','-f','lavfi','-i',f'anullsrc=r=48000:cl=stereo','-t',d,*V,s)
    elif n[0]=='#':
        quadrinho(n[1:]); r('-loop',1,'-framerate',60,'-i',f'm/{n[1:]}.png','-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-frames:v',k,'-t',d,'-vf',f"scale=3840:-1,zoompan=z='1.02+{z-1.0:.3f}*on/{k}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=60",*V,s)
    else:
        f=f'setpts=(PTS-STARTPTS)/{v},fps=60,scale=1920:1080:flags=lanczos,unsharp=3:3:0.4'+(f",minterpolate=fps=60:mi_mode=blend" if v<1 else '')
        if z>1: f+=f",zoompan=z='1+{z-1:.3f}*on/{k}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=60"
        r('-ss',q/60,'-i',U+n+'.avi','-frames:v',k,'-t',d,'-vf',f,'-af',f'asetpts=PTS-STARTPTS,atempo={max(v,.5)},apad,afade=t=in:d=0.01,afade=t=out:st={d-.03}:d=0.03',*V,s)
    queima(s,i); lista.append(s); t+=d
print('acao termina em',t)
# ------ cartao final: letreiro sobre a rua do bar, escura e fora de foco
if not SO: r('-ss',5.5,'-i',U+'rua.avi','-frames:v',1,'-vf','scale=1920:1080','m/fundo.png')
fu=Image.open('m/fundo.png').convert('RGB').filter(ImageFilter.GaussianBlur(14)).point(lambda p:int(p*.30)); fu.save('m/fundo.png')
lo=Image.open('/home/claude/chumbo-grosso/assets/interface/titulo.png').convert('RGBA'); lo=lo.crop(lo.getbbox()); lo=lo.resize((1060,round(lo.height*1060/lo.width)),Image.LANCZOS)
im=Image.new('RGBA',(1920,1080),(0,0,0,0)); so=Image.new('RGBA',im.size,(0,0,0,0)); p=((1920-1060)//2,120); so.paste((0,0,0,255),p,lo.split()[3]); so=so.filter(ImageFilter.GaussianBlur(22)); so.alpha_composite(lo,p); so.save('m/logo.png'); base=708
texto('m/f1.png',['DE GRAÇA, PRA PC'],fonte('bebas',78),base+62,None,8,(214,40,34)); texto('m/f2.png',['github.com/TavinHVM/Chumbo-Grosso'],fonte('maquina',44),base+172)
if not SO:
    dur=5.6; import math
    f1=Image.open('m/f1.png'); f2=Image.open('m/f2.png'); caixa=so.getbbox(); lg=so.crop(caixa); cx=960; cy=(caixa[1]+caixa[3])/2
    def some(im,a): return im if a>=1 else Image.merge('RGBA',(*im.split()[:3],im.split()[3].point(lambda p:int(p*a))))
    pr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-','-f','lavfi','-t',str(dur),'-i','anullsrc=r=48000:cl=stereo',*map(str,V),'m/99.mkv'],stdin=subprocess.PIPE)
    for q in range(round(dur*60)):
        x=q/60; e=1+.55*math.exp(-x*13)+.006*x; l=lg.resize((round(lg.width*e),round(lg.height*e)),Image.BILINEAR); g=fu.convert('RGBA')
        dx=22*math.exp(-x*7)*math.sin(x*95); dy=16*math.exp(-x*7)*math.cos(x*80); c=Image.new('RGBA',g.size,(0,0,0,0)); c.paste(l,(round(cx-l.width/2+dx),round(cy-l.height/2+dy))); g.alpha_composite(c)
        if x>1.5: g.alpha_composite(some(f1,(x-1.5)*4))
        if x>2.0: g.alpha_composite(some(f2,(x-2.0)*4))
        g=g.convert('RGB')
        if x<.12: g=Image.blend(g,Image.new('RGB',g.size,(255,240,225)),1-x/.12)
        if x>dur-.9: k=(dur-x)/.9; g=g.point(lambda p:int(p*k))
        pr.stdin.write(g.tobytes())
    pr.stdin.close(); pr.wait()
lista.append('m/99.mkv')
open('m/lista.txt','w').write(''.join(f"file '{os.path.basename(x)}'\n" for x in lista))
r('-f','concat','-safe',0,'-i','m/lista.txt','-c','copy','m/corte.mkv')
# ------ textos por cima e som
a=[]; m=1; fc=''; ant='0:v'
fc+=f"[{ant}]format=yuv420p[v];[0:a]highpass=f=60,volume='if(lt(t,7.75),0.9,if(between(t,20,22),0.95,0.5))':eval=frame[j];[{m}:a]volume=1[mu];[j][mu]amix=inputs=2:normalize=0,alimiter=limit=0.93:level=0,loudnorm=I=-14:TP=-1.2:LRA=11[s]"
r('-i','m/corte.mkv',*a,'-i','musica.wav','-filter_complex',fc,'-map','[v]','-map','[s]','-c:v','libx264','-preset','medium','-crf',21,'-maxrate','11M','-bufsize','18M','-r',60,'-c:a','aac','-b:a','224k','-ar',48000,'-movflags','+faststart','Chumbo_Grosso_trailer.mp4')
