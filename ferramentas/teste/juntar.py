"""Junta fotos numa folha so pra olhar de uma vez. python juntar.py saida.jpg colunas largura foto1 foto2 ... (aceita curinga)"""
import sys, glob
from PIL import Image
s, col, larg = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
fs = [f for a in sys.argv[4:] for f in (sorted(glob.glob(a)) or [a])]
ims = [Image.open(f).convert("RGB") for f in fs]
ims = [i.resize((larg, round(i.height * larg / i.width)), Image.LANCZOS) for i in ims]
linhas = [ims[i:i + col] for i in range(0, len(ims), col)]
alt = [max(i.height for i in l) for l in linhas]
m = Image.new("RGB", (larg * col, sum(alt)))
y = 0
for l, a in zip(linhas, alt):
    for k, i in enumerate(l): m.paste(i, (k * larg, y))
    y += a
m.save(s, quality=88); print(s, m.size, len(fs))
