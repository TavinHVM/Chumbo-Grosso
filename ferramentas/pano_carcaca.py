"""python pano_carcaca.py: morim de algodao com sangue passado e carimbo da inspecao -> assets/cenario/tex/fri_pano.jpg"""
import numpy as np, cv2, os
r=np.random.default_rng(12); W,H=1024,2048
def ru(px,py):
    a,b=max(2,round(W/px)),max(3,round(H/py)); z=r.random((b,a)).astype(np.float32); z=np.pad(z,((3,3),(3,3)),mode='wrap'); s=cv2.resize(z,None,fx=W/a,fy=H/b,interpolation=cv2.INTER_CUBIC); y,x=int(3*H/b),int(3*W/a); return s[y:y+H,x:x+W]
def fbm(p,ar=1.,n=5): return sum(ru(p/2**k,p*ar/2**k)*.5**k for k in range(n))/sum(.5**k for k in range(n))
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); v=yy/H
cor=np.array([.80,.765,.69],np.float32)*(.86+.22*fbm(420))[...,None]
trama=.5+.25*np.sin(xx*2*np.pi/4)+.25*np.sin(yy*2*np.pi/4+np.pi*(xx//4%2)); cor*=(.955+.07*trama)[...,None]; cor*=(1-.07*(ru(3,300)-.5)-.07*(ru(300,3)-.5))[...,None]
def mist(c,m): global cor; cor=cor*(1-m[...,None])+np.array(c,np.float32)*m[...,None]
mist([.66,.50,.40],np.clip((fbm(520,1.5)-.47)*3,0,1)*.55)                       # gordura amarelada passando pelo pano
s1=fbm(300,1.6,6); s2=fbm(90,2.2,6); s3=fbm(24,5.,4); baixo=np.clip((v-.35)*1.4,0,1)
m=np.clip((s1*.62+s2*.26+s3*.12-.585+baixo*.13)*6,0,1); mist([.55,.29,.23],m*.5); m2=np.clip((s1*.52+s2*.33+s3*.15-.64+baixo*.13)*8,0,1); mist([.35,.11,.08],m2*.66)
b=np.exp(-((m-.35)/.18)**2)*(m<.9); cor*=(1-.13*b)[...,None]
mist([.38,.33,.26],np.clip((fbm(200)-.55)*4,0,1)*.22)
F=cv2.FONT_HERSHEY_DUPLEX
for px,py,g in ((.2,.29,14),(.7,.62,-9)):
    car=np.zeros((H,W),np.uint8); X,Y=int(W*px),int(H*py); cv2.putText(car,'INSPECIONADO',(X-92,Y-4),F,.78,255,2,cv2.LINE_AA); cv2.putText(car,'0486',(X-44,Y+34),F,1.1,255,3,cv2.LINE_AA); cv2.ellipse(car,(X,Y),(122,66),0,0,360,255,6,cv2.LINE_AA)
    car=cv2.warpAffine(car,cv2.getRotationMatrix2D((X,Y),g,1),(W,H)).astype(np.float32)/255*np.clip(ru(40,40)*1.7,0,1); mist([.23,.16,.42],car*.62)      # carimbo roxo
cv2.imwrite(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','cenario','tex','fri_pano.jpg'),(np.clip(cor,0,1)[...,::-1]*255).astype(np.uint8),[1,92])
