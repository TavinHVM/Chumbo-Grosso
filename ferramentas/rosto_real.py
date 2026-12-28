"""Poe o rosto de uma foto num modelo: mexe no formato da cabeca e pinta a pele a partir da foto.
Usa os 468 pontos de marcos_rosto.py na foto e no proprio modelo (fotografado de frente), e liga um no outro."""
import numpy as np, cv2, ctypes, subprocess, os, tempfile
from scipy.interpolate import RBFInterpolator
from marcos_rosto import marcos
FOTOS = os.environ.get("FOTOS_ROSTO", ""); LAB = os.environ.get("RASCUNHO_ROSTO", tempfile.gettempdir()) + "/"
C_ = r'''
#include <math.h>
void raster(const float*p,const float*z,int n,int W,int H,int*id,float*bc,float*zb){
 for(int i=0;i<W*H;i++){id[i]=-1;zb[i]=-1e9f;}
 for(int t=0;t<n;t++){const float*a=p+t*6;float x0=a[0],y0=a[1],x1=a[2],y1=a[3],x2=a[4],y2=a[5];float d=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);if(fabsf(d)<1e-9f)continue;
  int u0=floorf(fminf(x0,fminf(x1,x2))),u1=ceilf(fmaxf(x0,fmaxf(x1,x2))),v0=floorf(fminf(y0,fminf(y1,y2))),v1=ceilf(fmaxf(y0,fmaxf(y1,y2)));if(u0<0)u0=0;if(v0<0)v0=0;if(u1>=W)u1=W-1;if(v1>=H)v1=H-1;
  for(int v=v0;v<=v1;v++)for(int u=u0;u<=u1;u++){float px=u+.5f,py=v+.5f;float b1=((px-x0)*(y2-y0)-(x2-x0)*(py-y0))/d,b2=((x1-x0)*(py-y0)-(px-x0)*(y1-y0))/d,b0=1-b1-b2;if(b0<-1e-4f||b1<-1e-4f||b2<-1e-4f)continue;
   float q=z?b0*z[t*3]+b1*z[t*3+1]+b2*z[t*3+2]:0;int i=v*W+u;if(id[i]<0||q>zb[i]){zb[i]=q;id[i]=t;bc[i*3]=b0;bc[i*3+1]=b1;bc[i*3+2]=b2;}}}}
'''
d_ = tempfile.mkdtemp(); open(d_ + "/r.c", "w").write(C_); subprocess.run(["gcc", "-O3", "-march=native", "-shared", "-fPIC", d_ + "/r.c", "-o", d_ + "/r.so", "-lm"], check=True); LIB = ctypes.CDLL(d_ + "/r.so")
def raster(P, Z, W, H):
    P = np.ascontiguousarray(P, np.float32); n = len(P); id_ = np.empty(W * H, np.int32); bc = np.zeros((W * H, 3), np.float32); zb = np.empty(W * H, np.float32); f = lambda a, t=ctypes.c_float: a.ctypes.data_as(ctypes.POINTER(t))
    Zc = None if Z is None else np.ascontiguousarray(Z, np.float32); LIB.raster(f(P), None if Z is None else f(Zc), n, W, H, f(id_, ctypes.c_int), f(bc), f(zb)); return id_.reshape(H, W), bc.reshape(H, W, 3), zb.reshape(H, W)
FN = 1400; MEIA = .165           # tamanho da foto de frente e meia largura dela em metros
def tela(pos, c): return np.stack([(pos[..., 0] - c[0]) / MEIA * FN / 2 + FN / 2, -(pos[..., 1] - c[1]) / MEIA * FN / 2 + FN / 2], -1)
def baixa(im, s, m):
    """media em volta, so com o que esta dentro da mascara"""
    k = max(1, int(s / 6)); g = lambda a: cv2.resize(cv2.GaussianBlur(cv2.resize(a, (FN // k, FN // k), interpolation=cv2.INTER_AREA), (0, 0), s / k), (FN, FN)); w = g(m); return g(im * m[..., None]) / np.maximum(w, 1e-4)[..., None]

def rosto(nome, m, fio, h, cfg):
    """m = malha da cabeca; h = textura dela (0..1). Devolve a textura nova; m.pos e fio.pos saem mexidos"""
    px = len(h); P3 = m.pos[m.tri]; c = np.array(cfg["centro"]); T2 = tela(P3, c); id_, bc, zb = raster(T2.reshape(-1, 6), P3[..., 2], FN, FN); tem = id_ >= 0
    uvi = (m.uv[id_] * bc[..., None]).sum(2); frente = cv2.remap(h, (uvi[..., 0] * px - .5).astype(np.float32), (uvi[..., 1] * px - .5).astype(np.float32), cv2.INTER_LINEAR); frente[~tem] = .5
    p3i = (P3[id_] * bc[..., None]).sum(2)
    # marcos do modelo; os olhos dele estao mais ou menos aqui
    PA, na = marcos((np.clip(frente * cfg.get("luz_modelo", 1.6), 0, 1) * 255).astype(np.uint8), *cfg["olhos_modelo"]); cv2.imwrite(LAB + f"modelo_{nome}.jpg", cv2.cvtColor((np.clip(np.where(np.zeros((FN, FN, 1), bool), 0, frente * 1.6), 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
    foto = cv2.cvtColor(cv2.imread(LAB + cfg["foto"] + ".png"), cv2.COLOR_BGR2RGB).astype(np.float32) / 255; PF = np.load(LAB + cfg["foto"] + ".npy"); print(nome, "nota do modelo", round(na, 1))
    if "limpa" in cfg: foto = cfg["limpa"](foto)
    # posicao 3D dos marcos no modelo
    q = np.clip(PA[:, :2].round().astype(int), 0, FN - 1); dt, lab_ = cv2.distanceTransformWithLabels((~tem).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); ys, xs = np.nonzero(tem); L = np.zeros(lab_.max() + 1, int); L[lab_[ys, xs]] = np.arange(len(ys)); k = L[lab_[q[:, 1], q[:, 0]]]; A3 = p3i[ys[k], xs[k]].copy()
    esc = 2 * MEIA / FN; A3[:, 0] = (PA[:, 0] - FN / 2) * esc + c[0]; A3[:, 1] = -(PA[:, 1] - FN / 2) * esc + c[1]
    # foto -> espaco do modelo: semelhanca (gira, escala, move) pelos 468 pontos
    F3 = PF * [1, -1, -1]; a, b = F3 - F3.mean(0), A3 - A3.mean(0); U, S, Vt = np.linalg.svd(a.T @ b); D = np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))]); R = U @ D @ Vt; s = (S * np.diag(D)).sum() / (a ** 2).sum(); F3 = a @ R * s + A3.mean(0)
    par = np.argmin(np.linalg.norm((A3 * [-1, 1, 1] + [2 * c[0], 0, 0])[:, None] - A3[None], axis=2), 1); sim = (F3 + (F3[par] * [-1, 1, 1] + [2 * c[0], 0, 0])) / 2; simA = (A3 + (A3[par] * [-1, 1, 1] + [2 * c[0], 0, 0])) / 2
    d = (sim - simA) * cfg.get("forma", (.85, .85, .35)); d = np.clip(d, -.022, .022); print("  mexida media mm", (np.abs(d).mean(0) * 1000).round(1), "max", (np.abs(d).max(0) * 1000).round(1))
    # campo de deformacao: zero atras da cabeca, no pescoco e no alto
    anc = [i for i in range(0, len(m.pos), 7) if m.pos[i, 2] < A3[:, 2].min() - .035 or m.pos[i, 1] < A3[:, 1].min() - .035 or m.pos[i, 1] > A3[:, 1].max() + .05]; X = np.vstack([A3, m.pos[anc]]); Y = np.vstack([d, np.zeros((len(anc), 3))]); X, i_ = np.unique(X.round(5), axis=0, return_index=True); campo = RBFInterpolator(X, Y[i_], neighbors=60, smoothing=2e-3, kernel="linear")
    orig = m.pos.copy(); m.pos += campo(orig).astype(m.pos.dtype)
    if fio is not None: fio.pos += campo(fio.pos).astype(fio.pos.dtype)
    m.marcos = A3 + d
    # ---- pele: a foto entortada pra cair em cima do modelo de frente
    _, iu = np.unique(PA[:, :2].round(1), axis=0, return_index=True); g = 24; yy, xx = np.mgrid[0:FN + 1:g, 0:FN + 1:g]; W_ = RBFInterpolator(PA[iu, :2], PF[iu, :2], kernel="thin_plate_spline", smoothing=.5)(np.column_stack([xx.ravel(), yy.ravel()]).astype(float)).reshape(*xx.shape, 2).astype(np.float32); n_ = FN + g; mx, my = (cv2.resize(W_[..., e], (xx.shape[1] * g, xx.shape[0] * g), interpolation=cv2.INTER_CUBIC) for e in (0, 1)); de = (g - 1) // 2; mx, my = (np.roll(np.roll(q_, -de, 0), -de, 1)[:FN, :FN] for q_ in (mx, my))
    nova = np.clip(cv2.remap(foto, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), 0, 1)
    if "arruma" in cfg: nova = cfg["arruma"](nova, PA)
    cv2.imwrite(LAB + f"entortada_{nome}.jpg", cv2.cvtColor((nova * 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
    oval = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]
    mk = np.zeros((FN, FN), np.uint8); cen = PA[oval, :2].mean(0); cv2.fillPoly(mk, [np.int32(cen + (PA[oval, :2] - cen) * cfg.get("ate", .96))], 255); pel = cfg.get("pena", 46); mk = np.clip(cv2.GaussianBlur(cv2.erode(mk, np.ones((pel, pel), np.uint8)).astype(np.float32) / 255, (0, 0), pel * .55) * 1.15, 0, 1); mk *= tem
    if cfg.get("testa"): ys_, yt = PA[[105, 334], 1].min(), PA[10, 1]; mk *= np.clip((np.arange(FN)[:, None] - (ys_ - (ys_ - yt) * .50)) / ((ys_ - yt) * .38), 0, 1).astype(np.float32)     # tem mecha caida na foto: a testa fica com a pele do modelo
    dentro = (mk > .5).astype(np.float32)
    # tom de pele: o modelo inteiro vai pro tom da foto; a luz da foto (sombra larga, flash) e trocada pela do modelo
    Lm = frente @ np.array([.3, .59, .11]); Ln = nova @ np.array([.3, .59, .11]); boa = dentro * (Ln > np.percentile(Ln[dentro > 0], 25)) * (Lm > np.percentile(Lm[dentro > 0], 25)); pf = np.array([np.median(nova[..., e][boa > 0]) for e in range(3)]); pm = np.array([np.median(frente[..., e][boa > 0]) for e in range(3)]); alvo = pf * cfg.get("tom", np.array([1, 1, 1.])); alvo = alvo * cfg.get("claro", .50) / max(alvo @ [.3, .59, .11], .05) * 1.0; ganho = alvo / pm
    bn, bm = baixa(nova, 95, boa + 1e-3), baixa(frente * ganho, 95, boa + 1e-3); lisa = nova * np.clip(bm / np.maximum(bn, .03), .3, 3) ** cfg.get("tira_luz", .85)
    med = np.array([np.median(lisa[..., e][boa > 0]) for e in range(3)]); lisa *= alvo / med; lisa = np.clip(lisa, 0, 1)
    cv2.imwrite(LAB + f"lisa_{nome}.jpg", cv2.cvtColor((np.clip(lisa * mk[..., None] + frente * ganho * (1 - mk[..., None]), 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
    # ---- leva pra textura: cada ponto dela sabe onde cai de frente
    it, bt, _ = raster((m.uv * px).reshape(-1, 6), None, px, px); ok = it >= 0; pt = (orig[m.tri][it] * bt[..., None]).sum(2); nt = np.cross(P3[:, 1] - P3[:, 0], P3[:, 2] - P3[:, 0]); nt /= np.maximum(np.linalg.norm(nt, axis=1, keepdims=True), 1e-9); sg = np.sign(np.median(nt[id_[tem]][:, 2])); nz = nt[it][..., 2] * sg
    t2 = tela(pt, c).astype(np.float32); z_ = cv2.remap(np.where(tem, zb, -9).astype(np.float32), t2[..., 0], t2[..., 1], cv2.INTER_NEAREST); ve = (pt[..., 2] > z_ - .012) & (nz > .05) & ok; peso = cv2.remap(mk.astype(np.float32), t2[..., 0], t2[..., 1], cv2.INTER_LINEAR) * ve; peso = np.minimum(peso, np.clip((nz - .05) / .30, 0, 1)); kf = np.ones((px // 34 | 1, px // 34 | 1), np.uint8); peso = np.maximum(peso, np.where(ok & (nz > -.05), cv2.morphologyEx(peso.astype(np.float32), cv2.MORPH_CLOSE, kf), 0)); peso = cv2.GaussianBlur(peso.astype(np.float32), (0, 0), px / 700)
    amo = cv2.remap(lisa.astype(np.float32), t2[..., 0], t2[..., 1], cv2.INTER_CUBIC)
    Lh = h @ np.array([.3, .59, .11], np.float32); croma = (h[..., 0] - h[..., 2]) / np.maximum(Lh, .05); pel_m = np.clip((Lh - .16) * 9, 0, 1) * np.clip((croma - .12) * 9, 0, 1); pel_m = cv2.GaussianBlur(pel_m.astype(np.float32), (0, 0), px / 500); olho_ = np.zeros((px, px), np.float32); olho_[int(px * .62):] = 1; colo = ok & (pt[..., 1] < c[1] - .125); olho_[cv2.dilate(colo.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0] = 0     # dente, boca e olho ficam na parte de baixo da folha
    pel_m *= 1 - olho_; base = h * (1 - pel_m[..., None]) + np.clip(h * ganho, 0, 1) * pel_m[..., None]
    if "cabelo" in cfg: cb = (1 - pel_m) * (1 - olho_) * (Lh < .30); cb = cv2.GaussianBlur(cb.astype(np.float32), (0, 0), 2); base = base * (1 - cb[..., None]) + (Lh[..., None] / max(np.median(Lh[cb > .5]), .02) * np.array(cfg["cabelo"])) * cb[..., None]
    fino = h - cv2.GaussianBlur(h, (0, 0), px / 260); out = base * (1 - peso[..., None]) + np.clip(amo + fino * .35, 0, 1) * peso[..., None]
    return np.clip(out, 0, 1).astype(np.float32), alvo
