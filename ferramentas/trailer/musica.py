# Trilha do trailer: 120 bpm, meio tempo. 4 compassos de tensao, pancada no 8 s, respiro no 20 s, volta no 22 s, batida final no 28 s.
import numpy as np, wave
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000; DUR=34.0; N=int(SR*DUR); BPM=120; B=60/BPM
rng=np.random.default_rng(4)
mix=np.zeros((N,2)); S='/home/claude/chumbo-grosso/assets/sons/'
def filt(x,tipo,f,ordem=2): return sosfilt(butter(ordem,f,tipo,fs=SR,output='sos'),x)
def poe(x,t,g=1.0,pan=0.0,bus=None):
    d=mix if bus is None else bus; i=int(t*SR); x=x[:max(0,N-i)]
    if x.ndim==1: x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.2
    d[i:i+len(x)]+=x*g
def som(n):
    w=wave.open(S+n+'.wav'); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768
    if w.getnchannels()==2: a=a.reshape(-1,2).mean(1)
    t=np.arange(0,len(a),w.getframerate()/SR); return np.interp(t,np.arange(len(a)),a)
def env(n,a,d): t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/d)
def kick(f=48,d=.32,p=1.0):
    n=int(SR*.7); t=np.arange(n)/SR; fr=f+170*np.exp(-t*38)
    x=np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-t/d); x+=filt(rng.normal(0,1,n),'high',2500)*np.exp(-t*260)*.35
    return np.tanh(x*2.4*p)*.9
def caixa():
    n=int(SR*.6); t=np.arange(n)/SR
    x=filt(rng.normal(0,1,n),'band',[900,8500])*np.exp(-t/.13)*1.1+np.sin(2*np.pi*(185+60*np.exp(-t*40))*t)*np.exp(-t/.09)*.9
    return np.tanh(x*1.8)*.8
def chimbal(d=.03):
    n=int(SR*.15); t=np.arange(n)/SR; return filt(rng.normal(0,1,n),'high',7500)*np.exp(-t/d)*.4
def corda(f,dur,abafa=.996,brilho=.5):
    # Karplus-Strong
    p=int(SR/f); b=rng.uniform(-1,1,p); b=filt(b,'low',min(9000,SR/2.2*brilho+800),1); n=int(SR*dur); y=np.empty(n); buf=b.copy(); ult=0.0
    for i in range(0,n,p):
        m=min(p,n-i); y[i:i+m]=buf[:m]; nb=.5*(buf+np.roll(buf,1))*abafa; buf=nb
    return y*np.minimum(1,np.arange(n)/60)
def guitarra(f,dur,abafado=True):
    x=sum(corda(f*r*(1+dt),dur,.965 if abafado else .9985,.35 if abafado else .7) for r in (1,1.4983,2) for dt in (0,.0022))
    x=filt(x,'high',90); x=np.tanh(x*(9 if abafado else 7)); x=filt(filt(x,'low',4300,3),'high',75)
    n=len(x); f_=np.minimum(1,(n-np.arange(n))/(SR*.03)); return x*f_*.42
def baixo(f,dur):
    n=int(SR*dur); t=np.arange(n)/SR; s=2*((f*t)%1)-1; s2=2*((f*1.006*t)%1)-1
    x=filt(s+s2,'low',420,3)+np.sin(2*np.pi*f*t)*.9; x=np.tanh(x*2.2)
    return x*np.minimum(1,t/.006)*np.minimum(1,(dur-t)/.03)*.5
def nota(m): return 440*2**((m-69)/12)
def sala(x,dur=2.6,escuro=3200):
    n=int(SR*dur); t=np.arange(n)/SR; r=np.stack([filt(rng.normal(0,1,n),'low',escuro)*np.exp(-t/(dur/5)) for _ in 2*[0]],1); r/=np.sqrt((r**2).sum(0))
    return np.stack([fftconvolve(x[:,k],r[:,k])[:len(x)] for k in (0,1)],1)
molhado=np.zeros((N,2))
# ---------- 0 a 8: tensao
n=int(SR*8.0); t=np.arange(n)/SR
dr=sum(np.sin(2*np.pi*f*t+ph)*a for f,a,ph in ((36.7,.5,0),(73.4,.25,1),(73.9,.2,2),(110.0,.10,.5)))
dr+=filt(rng.normal(0,1,n),'low',240)*.5
dr*=np.minimum(1,t/2.5)*(.55+.45*(t/8)); poe(dr,0,.34)
# motivo: re, fa, mi, la grave; cordas limpas e uma oitava acima, molhadas
for q,(tt,m,g) in enumerate([(0.5,62,.5),(1.0,65,.42),(1.5,64,.45),(2.5,57,.5),(4.0,62,.5),(4.5,65,.45),(5.0,68,.5),(6.0,67,.5),(6.5,64,.4)]):
    c=filt(corda(nota(m),3.0,.9992,.35),'low',2600); poe(c,tt,g*.8,(-.35,.35)[q%2]); poe(c,tt,g*1.1,(.4,-.4)[q%2],molhado)
for b in range(4): # coracao
    for o,g in ((0,.75),(.28,.5)): poe(kick(42,.16,.7),b*2+o,g*(.6+.12*b))
for i in range(16,30): poe(chimbal(.018),i*.25,.10+.012*(i-16),.3*(-1)**i)
n=int(SR*2.0); t=np.arange(n)/SR; sobe=filt(rng.normal(0,1,n),'high',900)*(t/2)**2.6+np.sin(2*np.pi*(110*t+130*t**3))*(t/2)**2*.4; poe(sobe,5.72,.40)
poe(som('pente_entra'),7.42,1.3); poe(som('ferrolho'),7.62,1.5)
corte=int(7.74*SR); mix[corte:int(8*SR)]*=np.linspace(1,0,int(8*SR)-corte)[:,None]**3; molhado[corte:int(8*SR)]*=.25
# ---------- 8 a 20 e 22 a 28: pancada
def pancada(ini,comps,forte=1.0):
    riff=[38,38,None,38,41,None,38,None,38,38,None,44,43,None,41,None]
    for c in range(comps):
        T=ini+c*4*B
        for p in (0,.75,1.5,2.75,3.25) if c%2==0 else (0,.75,1.75,2.5,2.75,3.5): poe(kick(47,.26),T+p*B,.95)
        for p in (1,3): poe(caixa(),T+p*B,.85); poe(som('tiro_12_%d'%(1+(c+p)%3)),T+p*B,.42,(-.15,.15)[p==3]); poe(caixa(),T+p*B,.25,0,molhado)
        for i in range(16):
            if i%2==0 or rng.random()<.45: poe(chimbal(.05 if i%8==6 else .022),T+i*B/4,.34 if i%4==0 else .2,.35*(-1)**i)
        if c%4==3:
            for i in range(6): poe(caixa(),T+(3.25+i/8)*B,.25+.09*i)
        for i,m in enumerate(riff):
            if m is None: continue
            f=nota(m+(0 if c%4<3 else (1 if i<8 else -2)))
            ab=not(i in (4,12)); d=B/4*(.92 if ab else 1.9)
            for pn in (-.75,.75): poe(guitarra(f*(1+.0015*pn),d,ab),T+i*B/4,.62*forte,pn)
            poe(baixo(f/2,d),T+i*B/4,.60)
        # metal por cima: facada de cordas no comeco de cada dois compassos
        if c%2==0:
            n=int(SR*1.4); t=np.arange(n)/SR
            for m,pn in ((62,-.5),(65,0),(68,.5),(74,.2)):
                s=filt(2*((nota(m)*t)%1)-1+2*((nota(m)*1.005*t)%1)-1,'low',3000)*np.exp(-t/.42)*np.minimum(1,t/.004); poe(s,T,.13,pn); poe(s,T,.12,-pn,molhado)
pancada(8,6)
# respiro na camera lenta
n=int(SR*2); t=np.arange(n)/SR; poe(np.sin(2*np.pi*np.cumsum(92*np.exp(-t*1.6)+30)/SR)*np.exp(-t/1.1),20,.95)
for o,g in ((.0,.7),(.28,.45),(1.0,.8),(1.28,.55)): poe(kick(42,.16,.7),20+o,g)
c=filt(corda(nota(62),2.4,.9992,.35),'low',2600); poe(c,20.5,.6); poe(c,20.5,1.0,.3,molhado); c=filt(corda(nota(68),2.0,.9992,.35),'low',2600); poe(c,21.0,.6); poe(c,21.0,1.0,-.3,molhado)
n=int(SR*1.0); t=np.arange(n)/SR; poe(filt(rng.normal(0,1,n),'high',900)*t**3,21.0,.5)
pancada(22,3,1.08)
# ---------- 28: batida final e cauda
poe(kick(36,.9,1.4),28,1.25); poe(som('tiro_awm_1'),28,1.2); poe(som('tiro_awm_1'),28,.9,0,molhado)
for pn in (-.8,.8): poe(guitarra(nota(26+12)*(1+.002*pn),4.2,False)*np.exp(-np.arange(int(SR*4.2))/SR/1.6),28,.85,pn)
poe(baixo(nota(26),3.0)*np.exp(-np.arange(int(SR*3.0))/SR/1.2),28,.9)
for q,(tt,m) in enumerate([(29.5,62),(30.0,65),(30.5,64),(31.5,57)]):
    c=filt(corda(nota(m),2.6,.9992,.35),'low',2600); poe(c,tt,.55); poe(c,tt,1.0,(.4,-.4)[q%2],molhado)
mix+=sala(molhado)*.55
mix=np.stack([filt(mix[:,k],'high',28) for k in (0,1)],1)
fim=int(33.6*SR); mix[fim-int(SR*1.3):fim]*=np.linspace(1,0,int(SR*1.3))[:,None]; mix[fim:]=0
mix=np.tanh(mix*1.05/np.percentile(np.abs(mix),99.7)*.95)*.92
w=wave.open('musica.wav','w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes()); w.close()
for a in range(0,34,2): print(a, round(20*np.log10(np.sqrt((mix[a*SR:(a+2)*SR]**2).mean())+1e-9),1), end=' | ')
