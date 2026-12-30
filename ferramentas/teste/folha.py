"""Junta as fotos que o robo tirou numa folha so: python folha.py <pasta> <saida.jpg> [quantas] [colunas] [de] [ate]"""
import sys, glob
from PIL import Image, ImageDraw
def folha(pasta, saida, n=60, col=6, de=0, ate=10**9, larg=340):
    f = [x for x in sorted(glob.glob(pasta + "/[0-9]*.jpg")) if de <= int(x[-8:-4]) <= ate]
    if not f: return 0
    p = f[::max(1, -(-len(f) // n))]; a = larg * 9 // 16; o = Image.new("RGB", (larg * col, a * -(-len(p) // col)))
    for i, x in enumerate(p):
        m = Image.open(x).resize((larg, a)); ImageDraw.Draw(m).text((4, 2), x[-8:-4], fill=(255, 220, 90)); o.paste(m, (i % col * larg, i // col * a))
    o.save(saida, quality=84); return len(f)
if __name__ == "__main__": print(folha(sys.argv[1], sys.argv[2], *map(int, sys.argv[3:])))
