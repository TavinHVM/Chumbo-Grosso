"""Fotografo rapido: desenha a cabeca em um segundo, sem Blender, com lente de perspectiva, sombra, recorte de fio e luz de estudio ou noir.
Serve pra comparar com foto na mesma pose e lente. Eixos do jogo: metros, Y pra cima, rosto pra +Z."""
import ctypes, os, subprocess, tempfile, hashlib
import numpy as np, cv2
C_ = r'''
#include <math.h>
/* P: n*9 (x,y na tela em pixel, q = 1/distancia). Guarda o mais perto. alfa opcional recorta */
void rast(const float*P,const float*UV,int n,int W,int H,const unsigned char*A,int aw,int ah,int corte,int base,int*id,float*bc,float*zb){
 for(int t=0;t<n;t++){const float*a=P+t*9;float x0=a[0],y0=a[1],q0=a[2],x1=a[3],y1=a[4],q1=a[5],x2=a[6],y2=a[7],q2=a[8];if(q0<=0||q1<=0||q2<=0)continue;
  float d=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);if(fabsf(d)<1e-9f)continue;
  int u0=floorf(fminf(x0,fminf(x1,x2))),u1=ceilf(fmaxf(x0,fmaxf(x1,x2))),v0=floorf(fminf(y0,fminf(y1,y2))),v1=ceilf(fmaxf(y0,fmaxf(y1,y2)));if(u0<0)u0=0;if(v0<0)v0=0;if(u1>=W)u1=W-1;if(v1>=H)v1=H-1;
  for(int v=v0;v<=v1;v++)for(int u=u0;u<=u1;u++){float px=u+.5f,py=v+.5f;float b1=((px-x0)*(y2-y0)-(x2-x0)*(py-y0))/d,b2=((x1-x0)*(py-y0)-(px-x0)*(y1-y0))/d,b0=1-b1-b2;if(b0<-1e-5f||b1<-1e-5f||b2<-1e-5f)continue;
   float q=b0*q0+b1*q1+b2*q2;int i=v*W+u;if(q<=zb[i])continue;float c0=b0*q0/q,c1=b1*q1/q,c2=b2*q2/q;
   if(A){const float*k=UV+t*6;float s=c0*k[0]+c1*k[2]+c2*k[4],r=c0*k[1]+c1*k[3]+c2*k[5];int m=(int)(s*aw)%aw,l=(int)(r*ah)%ah;if(m<0)m+=aw;if(l<0)l+=ah;if(A[l*aw+m]<corte)continue;}
   zb[i]=q;id[i]=base+t;bc[i*3]=c0;bc[i*3+1]=c1;bc[i*3+2]=c2;}}}
'''
def _lib():
    p = os.path.join(tempfile.gettempdir(), "tela_" + hashlib.md5(C_.encode()).hexdigest()[:8] + ".so")
    if not os.path.exists(p):
        f = p[:-3] + ".c"; open(f, "w").write(C_); subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-shared", "-fPIC", f, "-o", p, "-lm"], check=True)
    return ctypes.CDLL(p)
LIB = _lib()
_f = lambda a, t=ctypes.c_float: a.ctypes.data_as(ctypes.POINTER(t))
nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)
def limpo(W, H): return np.full(W * H, -1, np.int32), np.zeros((W * H, 3), np.float32), np.zeros(W * H, np.float32)
def desenha(buf, S3, UV3, W, H, base=0, alfa=None, corte=90):
    """S3 = (n,3,3) tela + 1/z"""
    S3 = np.ascontiguousarray(S3, np.float32); U = np.ascontiguousarray(UV3, np.float32); A = None if alfa is None else np.ascontiguousarray(alfa)
    LIB.rast(_f(S3), _f(U), len(S3), W, H, None if A is None else _f(A, ctypes.c_ubyte), 0 if A is None else A.shape[1], 0 if A is None else A.shape[0], corte, base, _f(buf[0], ctypes.c_int), _f(buf[1]), _f(buf[2]))
class Camera:
    """x_cam = R x + t (y pra baixo, z pra frente); pixel = f x/z + c"""
    def __init__(s, R, t, f, c, W, H): s.R, s.t, s.f, s.c, s.W, s.H = np.asarray(R, float), np.asarray(t, float), float(f), np.asarray(c, float), int(W), int(H)
    def proj(s, P): Q = P @ s.R.T + s.t; return np.stack([s.f * Q[..., 0] / Q[..., 2] + s.c[0], s.f * Q[..., 1] / Q[..., 2] + s.c[1], 1 / Q[..., 2]], -1)
    def olho(s): return -s.R.T @ s.t
    def escala(s, k): return Camera(s.R, s.t, s.f * k, s.c * k, round(s.W * k), round(s.H * k))
    def recorta(s, x, y, w, h): return Camera(s.R, s.t, s.f, s.c - [x, y], w, h)
def olhando(de, para, f, W, H, rola=0.):
    z = nrm(np.asarray(para, float) - de); x = nrm(np.cross(z, [0, 1., 0])); y = np.cross(z, x); R = np.stack([x, y, z])
    if rola: c, s_ = np.cos(rola), np.sin(rola); R = np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1]]) @ R
    return Camera(R, -R @ np.asarray(de, float), f, (W / 2, H / 2), W, H)
lin = lambda c: np.where(c <= .04045, c / 12.92, ((np.maximum(c, 0) + .055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055)
class Peca:
    """malha pronta pra desenhar. V, T, UV por canto (n,3,2); cor = textura rgb 0..1 ou cor lisa; tipo pele, fio, metal, vidro, pano"""
    def __init__(s, V, T, UV=None, cor=(.5, .5, .5), tipo="pano", alfa=None, relevo=None, orm=None, asp=.6, N=None):
        s.V, s.T = np.asarray(V, np.float32), np.asarray(T); s.UV = np.zeros((len(s.T), 3, 2), np.float32) if UV is None else np.asarray(UV, np.float32); s.UV = s.UV[s.T] if s.UV.ndim == 2 else s.UV
        s.cor, s.tipo, s.alfa, s.relevo, s.orm, s.asp = cor, tipo, alfa, relevo, orm, asp; s.N = N if N is not None else normais(s.V, s.T)
def normais(V, T):
    """normal macia, com ponto repetido na emenda soldado"""
    _, k = np.unique(np.round(V, 5), axis=0, return_inverse=True); k = k.ravel(); n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); A = np.zeros((k.max() + 1, 3))
    for i in range(3): np.add.at(A, k[T[:, i]], n)
    return nrm(A)[k].astype(np.float32)
def amostra(im, u, v):
    """cor da textura em u, v (qualquer formato)"""
    h, w = im.shape[:2]; f = u.shape; u, v = np.ravel(u), np.ravel(v); n = len(u); L = 4096; m = -(-n // L) * L if n else L; x, y = np.zeros(m, np.float32), np.zeros(m, np.float32); x[:n], y[:n] = u * w - .5, v * h - .5; r = cv2.remap(im.astype(np.float32), x.reshape(-1, L), y.reshape(-1, L), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); return r.reshape(m, -1)[:n].reshape(*f, -1)
ESTUDIO = dict(luzes=[((-.8, .9, 1.2), (1.75, 1.7, 1.62)), ((1.3, .3, .8), (.42, .45, .50))], amb=(.40, .42, .45), chao=(.26, .24, .22), fundo=(.78, .80, .82))
CHAPADA = dict(luzes=[], amb=(1., 1., 1.), chao=(1., 1., 1.), fundo=(.8, .8, .8))
NOIR = dict(luzes=[((-1.0, .75, .55), (2.1, 1.95, 1.7)), ((1.1, .7, -.9), (1.1, 1.3, 1.7))], amb=(.045, .052, .065), chao=(.02, .02, .022), fundo=(.012, .014, .018))
def foto(pecas, cam, luz=ESTUDIO, ss=2, sombra=True, expo=1., devolve=False):
    """devolve imagem RGB 0..1"""
    K = cam.escala(ss); W, H = K.W, K.H; buf = limpo(W, H); base = 0; faixa = []
    solidas = [p for p in pecas if p.tipo != "vidro"]
    for p in solidas:
        P3 = K.proj(p.V)[p.T]; desenha(buf, P3, p.UV, W, H, base, None if p.alfa is None else p.alfa); faixa.append((base, base + len(p.T))); base += len(p.T)
    id_, bc = buf[0], buf[1]; ok = np.nonzero(id_ >= 0)[0]; ti = id_[ok]; b = bc[ok]; n_ = len(ok); X = np.zeros((n_, 3), np.float32); N = np.zeros((n_, 3), np.float32); A = np.zeros((n_, 3), np.float32); asp = np.zeros(n_, np.float32); ao = np.ones(n_, np.float32); pel = np.zeros(n_, bool); met = np.zeros(n_, bool); fio = np.zeros(n_, bool); eye = K.olho()
    for p, (a0, a1) in zip(solidas, faixa):
        m = np.nonzero((ti >= a0) & (ti < a1))[0]
        if not len(m): continue
        t = ti[m] - a0; bb = b[m][:, :, None]; X[m] = (p.V[p.T[t]] * bb).sum(1); nn = nrm((p.N[p.T[t]] * bb).sum(1)); uv = (p.UV[t] * bb).sum(1); A[m] = lin(amostra(p.cor, uv[:, 0], uv[:, 1]).reshape(-1, 3)) if isinstance(p.cor, np.ndarray) and p.cor.ndim == 3 else np.array(p.cor)
        vista = nrm(eye - X[m])
        if p.tipo in ("fio", "pano", "metal"): nn = np.where((nn * vista).sum(1, keepdims=True) < 0, -nn, nn)
        if p.relevo is not None:
            e1, e2 = p.V[p.T[t, 1]] - p.V[p.T[t, 0]], p.V[p.T[t, 2]] - p.V[p.T[t, 0]]; d1, d2 = p.UV[t, 1] - p.UV[t, 0], p.UV[t, 2] - p.UV[t, 0]; de = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; de = np.where(np.abs(de) < 1e-12, 1e-12, de)[:, None]; Tg = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) / de; Bt = -(e2 * d1[:, :1] - e1 * d2[:, :1]) / de; Tg = nrm(Tg - nn * (Tg * nn).sum(1, keepdims=True)); Bt = nrm(Bt - nn * (Bt * nn).sum(1, keepdims=True)); r = amostra(p.relevo, uv[:, 0], uv[:, 1]).reshape(-1, 3) * 2 - 1; nn = nrm(Tg * r[:, :1] + Bt * r[:, 1:2] + nn * np.maximum(r[:, 2:], .1))
        N[m] = nn; asp[m] = p.asp; pel[m] = p.tipo == "pele"; met[m] = p.tipo == "metal"; fio[m] = p.tipo == "fio"
        if p.orm is not None: o = amostra(p.orm, uv[:, 0], uv[:, 1]).reshape(-1, 3); ao[m] = o[:, 0]; asp[m] = np.clip(o[:, 1], .08, 1)
    vista = nrm(eye - X); cima = np.clip(N[:, 1:2] * .5 + .5, 0, 1); am, ch = np.array(luz["amb"]), np.array(luz["chao"]); C = A * (am * cima + ch * (1 - cima)) * np.where(met, .5, ao)[:, None]
    F0 = np.where(met[:, None], A, .028 * np.where(ao < .3, ao / .3, 1)[:, None]); C *= np.where(met, .35, 1)[:, None]
    cen = np.median(X, 0) if n_ else np.zeros(3)
    for d, e in luz["luzes"]:
        d = nrm(np.array(d, float)); e = np.array(e)
        if sombra:
            SW = 1100; u = nrm(np.cross([0, 1., 0], d)); v = np.cross(d, u); R = np.stack([u, -v, -d]); esc = SW / .62; sb = limpo(SW, SW)
            def pj(P): q = (P - cen) @ R.T; return np.stack([q[..., 0] * esc + SW / 2, q[..., 1] * esc + SW / 2, 2. - q[..., 2]], -1)
            for p in solidas: desenha(sb, pj(p.V)[p.T], p.UV, SW, SW, 0, p.alfa)
            z = sb[2].reshape(SW, SW); q = pj(X + N * .0025); vis = np.zeros(n_, np.float32)
            for dx, dy in ((0, 0), (2, 1), (-2, -1), (1, -2), (-1, 2), (4, 3), (-4, -3), (3, -4), (-3, 4)):
                a, b_ = np.clip((q[:, 0] + dx).astype(int), 0, SW - 1), np.clip((q[:, 1] + dy).astype(int), 0, SW - 1); vis += (z[b_, a] <= q[:, 2] + .0015 + .003 * fio)
            vis /= 9
        else: vis = np.ones(n_, np.float32)
        nl = N @ d; w = np.where(pel, .22, np.where(fio, .35, 0.))[:, None]; dif = np.clip((nl[:, None] + w * np.array([1., .45, .3])) / (1 + w * np.array([1., .45, .3])), 0, 1); h = nrm(vista + d); nh = np.clip((N * h).sum(1), 0, 1); a2 = np.maximum(asp, .1) ** 4; D = a2 / (np.pi * (nh * nh * (a2 - 1) + 1) ** 2); k = (asp + 1) ** 2 / 8; nv = np.clip((N * vista).sum(1), .05, 1); nl_ = np.clip(nl, 0, 1); G = 1 / ((nv * (1 - k) + k) * (nl_ * (1 - k) + k) * 4 + 1e-4); fr = F0 + (1 - F0) * ((1 - np.clip((vista * h).sum(1), 0, 1)) ** 5)[:, None] * .5; spe = (D * G * nl_)[:, None] * fr * np.where(fio, .35, 1)[:, None]
        C += ((A * dif * np.where(met, 0, 1)[:, None] + np.minimum(spe * np.pi, 6)) * e / 1.6) * vis[:, None]
    im = np.zeros((W * H, 3), np.float32); im[:] = luz["fundo"]; im[ok] = C
    im = im.reshape(H, W, 3)
    for p in pecas:
        if p.tipo != "vidro": continue
        b2 = limpo(W, H); desenha(b2, K.proj(p.V)[p.T], p.UV, W, H); q = np.nonzero((b2[2] > buf[2] * .995) & (b2[0] >= 0))[0]; t = p.T[b2[0][q]]; bb = b2[1][q][:, :, None]; c = (p.C[t] * bb).sum(1); pl = im.reshape(-1, 3); luz_ = .10 + .5 * np.array(luz["amb"]).mean() + .22 * sum(np.array(e).mean() for _, e in luz["luzes"]); pl[q] = pl[q] * (1 - c[:, 3:]) + c[:, :3] * c[:, 3:] * luz_
    im = np.clip(srgb(im * expo), 0, 1); im = cv2.resize(im.astype(np.float32), (cam.W, cam.H), interpolation=cv2.INTER_AREA); 
    if devolve: return im, (buf[2].reshape(H, W) > 0)
    return im
def grava(a, im): cv2.imwrite(a, cv2.cvtColor((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 93])
def le(a): return cv2.cvtColor(cv2.imread(a), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
