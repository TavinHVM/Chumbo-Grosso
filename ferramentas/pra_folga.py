# ---------------------------------------------------------------- depois da regua (regua.py): o corredor do Alencastro abriu 1 m
_instala_tudo(); _regua()
for k in (1, 2): y = k * AH; cx("parede", (53.5, y + AH / 2 - .15, EZ), (.94, AH - .3, .2), 0); sol((53.5, y + AH / 2, EZ), (.96, AH, .2)); cx("madeira_escura", (53.5, y + .07, EZ - .11), (.94, .14, .03), .006)
_porq, _solq, _cilq = por, sol, cil; acima(AH, banco_c, 55.75, -4.3, -90); acima(AH, arquivo, 52.86, 1.2, 90, "lata_cinza", 1); acima(2 * AH, arquivo, 55.86, -1.0, 270, "lata_verde", 2); acima(2 * AH, arquivo, 55.86, -.4, 270, "lata_cinza", -1); acima(2 * AH, mesa_esc, 55.6, 4.0, 90)
json.dump(RP, open(f"{SAI}/praca_mapa.json", "w"), default=float) if "confere" not in sys.argv else None
