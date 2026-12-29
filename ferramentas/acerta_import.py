"""Textura nova entra sem compressao nem mipmap: isto acerta o .import de uma pasta (VRAM, mipmap, relevo). Uso: python acerta_import.py <pasta>... e depois rodar.py importa"""
import sys, glob, re
for p in sys.argv[1:]:
    for f in glob.glob(p + "/**/*.import", recursive=True):
        s = open(f, encoding="utf8").read()
        if 'importer="texture"' not in s: continue
        t = s
        for a, b in (("compress/mode", 2), ("mipmaps/generate", "true"), ("detect_3d/compress_to", 0), ("compress/normal_map", 1 if re.search(r"_n\.(jpg|png)\.import$", f) else 2)): t = re.sub(rf"^{a}=.*$", f"{a}={b}", t, flags=re.M)
        if t != s: open(f, "w", encoding="utf8", newline="\n").write(t); print("acertado", f)
