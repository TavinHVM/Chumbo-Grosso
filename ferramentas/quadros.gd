extends SceneTree
## Fotografa os quadros do quadrinho dentro do proprio jogo. Uso: QUAIS=a1,l3 SAIDA=/pasta godot --path . --fixed-fps 30 -s ferramentas/quadros.gd
## Cada quadro: c cena, de camera, pra alvo, f lente, g gente, l luzes, e exposicao, x extras
## gente: [modelo, lugar, giro, gesto, arma, mira]; gesto "caido" deita. luz: [lugar, cor, forca, alcance]
## extras: ["papel", lugar, giro, largura, titulo, corpo] | ["obj", nome, lugar, giro, escala, arquivo] | ["caixa", tamanho, lugar, cor, giro] | ["farol", lugar, dir]
const B := "res://cenas/boteco.tscn"
const E := "res://cenas/estacao.tscn"
const H := "res://cenas/hotel.tscn"
const F := "res://cenas/frigorifico.tscn"
const S := "res://cenas/secretaria.tscn"
const P := "res://cenas/praca.tscn"
const Y := 3.36
const QUENTE := "ffc98a"
const FRIA := "9fc0ff"
var Q := {
	# ---- o posto, 1988
	"a1": {"c": B, "de": Vector3(-39.5, 1.3, 13.6), "pra": Vector3(-28.0, 1.9, 10.6), "f": 46.0, "g": [["guarda2", Vector3(-34.2, 0, 11.6), -70, "anota"]], "x": [["obj", "caminhao_t", Vector3(-30.0, 0, 11.4), 180, 1.0, "pecas"], ["obj", "caminhao_t", Vector3(-18.0, 0, 11.4), 180, 1.0, "pecas"], ["farol", Vector3(-32.4, 1.15, 11.4), Vector3(-1, -0.12, 0.05)]], "l": [[Vector3(-34.5, 3.0, 13.0), QUENTE, 2.6, 6.0]]},
	"a2": {"c": B, "de": Vector3(-1.02, 1.17, -3.46), "pra": Vector3(-1.2, 1.085, -3.62), "f": 34.0, "x": [["obj", "lacre", Vector3(-1.2, 1.083, -3.62), 70, 0.34, "objetos"]], "l": [[Vector3(-0.9, 1.35, -3.9), "ffbf70", 0.7, 1.2]]},
	"a3": {"c": B, "de": Vector3(-23.9, 1.55, 13.0), "pra": Vector3(-26.4, 1.45, 11.4), "f": 40.0, "g": [["cido", Vector3(-25.4, 0, 12.4), -125, "ouve"], ["guarda2", Vector3(-26.7, 0, 11.2), 60, "fala1"]], "x": [["obj", "caminhao_t", Vector3(-33.6, 0, 10.2), 180, 1.0, "pecas"]], "l": [[Vector3(-25.4, 2.6, 10.4), QUENTE, 2.4, 5.0], [Vector3(-24.4, 1.9, 13.6), FRIA, 0.8, 4.0]]},
	"a4": {"c": B, "de": Vector3(-13.35, 1.16, 9.76), "pra": Vector3(-13.62, 0.96, 9.42), "f": 40.0, "x": [["obj", "lacre", Vector3(-13.62, 0.93, 9.44), 20, 0.5, "objetos"], ["farol", Vector3(-20.0, 1.0, 6.9), Vector3(1, 0.0, 0.4)]], "l": [[Vector3(-13.3, 1.5, 9.1), "ffbf70", 0.8, 1.6]]},
	"a5": {"c": B, "de": Vector3(-9.0, 1.25, 11.6), "pra": Vector3(-18.0, 1.35, 11.0), "f": 40.0, "g": [["heroi", Vector3(-13.6, 0, 11.4), -95, "espera1"]], "x": [["rabeira", Vector3(-38.0, 0.9, 10.6)]], "l": [[Vector3(-12.0, 2.8, 12.6), FRIA, 1.4, 5.0]]},
	# ---- seis anos
	"a6": {"c": B, "de": Vector3(-1.070, 1.5, -3.25), "pra": Vector3(-1.220, 1.09, -3.6), "f": 36.0, "x": [["papel", Vector3(-1.220, 1.086, -3.62), 8, 0.36, "FOLHA DO CERRADO", "CAMINHÃO É ACHADO\\nEM PEDREIRA.\\nMOTORISTA MORRE."]], "l": [[Vector3(-0.920, 1.7, -4.1), QUENTE, 0.8, 1.8]]},
	"a7": {"c": B, "de": Vector3(-9.0, Y + 1.5, 0.2), "pra": Vector3(-11.6, Y + 1.05, -2.4), "f": 56.0, "g": [["heroi", Vector3(-12.3, Y, -3.0), 40, "espera1"], ["carimbo", Vector3(-10.6, Y, -1.6), -150, "anota"]], "x": [["caixa", Vector3(0.62, 0.42, 1.95), Vector3(-11.6, Y + 0.68, -2.1), "2a1a10", 0], ["caixa", Vector3(0.5, 0.06, 1.8), Vector3(-11.6, Y + 0.92, -2.1), "3a2517", 0], ["caixa", Vector3(0.05, 0.02, 0.5), Vector3(-11.6, Y + 0.96, -2.0), "c9a24a", 0], ["caixa", Vector3(0.26, 0.02, 0.05), Vector3(-11.6, Y + 0.961, -1.9), "c9a24a", 0]], "l": [[Vector3(-11.4, Y + 2.2, -1.0), QUENTE, 1.2, 3.5]]},
	"a8": {"c": B, "de": Vector3(-34.2, 1.35, 11.2), "pra": Vector3(-29.8, 1.25, 7.0), "f": 46.0, "g": [["trava1", Vector3(-31.6, 0, 7.8), 25, "TRAVA"], ["trava4", Vector3(-30.2, 0, 7.7), -5, "TRAVA"], ["trava2", Vector3(-28.4, 0, 7.5), -30, "TRAVA"]], "l": [[Vector3(-31.0, 2.3, 9.4), FRIA, 1.6, 5.0]]},
	"a9": {"c": B, "de": Vector3(3.9, 1.3, -1.2), "pra": Vector3(7.4, 0.75, -4.4), "f": 48.0, "l": [[Vector3(6.2, 1.9, -3.2), FRIA, 1.6, 4.0]]},
	"a10": {"c": B, "de": Vector3(-24.0, 1.5, 11.6), "pra": Vector3(-20.7, 0.3, 7.6), "f": 44.0, "g": [["capanga3", Vector3(-21.6, 0, 8.6), 70, "caido"], ["capanga6", Vector3(-19.9, 0, 8.9), 110, "caido"]], "l": [[Vector3(-22.0, 2.6, 9.6), QUENTE, 3.2, 6.0]]},
	# ---- o telefonema
	"a11": {"c": B, "de": Vector3(-8.75, Y + 1.35, -8.9), "pra": Vector3(-10.1, Y + 0.95, -7.4), "f": 50.0, "g": [["heroi", Vector3(-10.2, Y, -7.5), 90, "mesa"]], "l": [[Vector3(-9.3, Y + 1.8, -7.6), QUENTE, 1.6, 3.0]], "x": [["caixa", Vector3(0.1, 0.27, 0.1), Vector3(-9.5, Y + 0.9, -7.05), "7a1c14", 10]]},
	"a12": {"c": E, "de": Vector3(-8.52, 1.06, -7.98), "pra": Vector3(-8.80, 0.87, -7.10), "f": 40.0, "e": 0.75, "l": [[Vector3(-8.2, 1.9, -6.4), "ffcf96", 0.22, 3.0]]},
	"a13": {"c": B, "de": Vector3(-4.3, 1.68, 0.36), "pra": Vector3(-4.62, 1.64, -0.6), "f": 20.0, "g": [["heroi", Vector3(-4.6, 0, -0.7), 14, "telefone"]], "l": [[Vector3(-3.5, 1.9, -0.3), QUENTE, 0.5, 2.4], [Vector3(-5.6, 1.9, -1.3), FRIA, 0.6, 2.4]]},
	"a14": {"c": B, "de": Vector3(1.2, 1.5, 15.4), "pra": Vector3(0.9, 2.5, 6.2), "f": 60.0, "g": [["capanga1", Vector3(2.9, 0, 3.6), 5, "espera1"], ["capanga2", Vector3(4.6, 0, 3.4), -10, "espera2"], ["capanga3", Vector3(-3.6, 0, 3.6), 15, "olha"]], "l": [[Vector3(3.6, 2.6, 4.6), QUENTE, 1.5, 4.0]]},
	# ---- fase 1 pra 2
	"l1": {"c": B, "de": Vector3(-1.12, 1.2, -3.5), "pra": Vector3(-1.195, 1.082, -3.62), "f": 34.0, "x": [["obj", "lacre", Vector3(-1.2, 1.083, -3.62), 25, 0.3, "objetos"]], "l": [[Vector3(-0.95, 1.32, -3.75), "ffd9a8", 0.9, 1.0]]},
	"l2": {"c": B, "de": Vector3(1.9, 1.55, -5.1), "pra": Vector3(-1.0, 1.4, -3.4), "f": 48.0, "g": [["heroi", Vector3(-1.5, 0, -2.75), 150, "ouve"]], "l": [[Vector3(0.2, 2.5, -3.2), QUENTE, 1.6, 4.0]]},
	"l3": {"c": B, "de": Vector3(-23.0, 1.0, 13.4), "pra": Vector3(-14.0, 1.8, 8.6), "f": 56.0, "l": [[Vector3(-15.5, 1.8, 12.6), "ff2020", 6.0, 9.0], [Vector3(-11.8, 1.8, 12.8), "2050ff", 6.0, 9.0]], "x": [["obj", "caminhao_t", Vector3(-9.0, 0, 11.9), 175, 1.0, "pecas"]]},
	"l4": {"c": B, "de": Vector3(-1.1, 1.31, -3.40), "pra": Vector3(-1.2, 1.082, -3.62), "f": 40.0, "x": [["obj", "canhoto", Vector3(-1.23, 1.082, -3.64), 12, 0.2, "objetos"], ["papel", Vector3(-1.08, 1.083, -3.56), -16, 0.11, "", "FINADO"]], "l": [[Vector3(-0.6, 1.6, -4.0), "ffd9a8", 0.3, 1.8]]},
	"l5": {"c": B, "de": Vector3(-36.6, 1.45, 12.3), "pra": Vector3(-38.9, 1.35, 13.3), "f": 38.0, "g": [["heroi", Vector3(-38.6, 0, 13.0), 75, "nervoso"]], "l": [[Vector3(-37.4, 2.2, 13.6), QUENTE, 1.6, 4.0], [Vector3(-39.6, 2.0, 11.4), FRIA, 1.6, 4.0]]},
	# ---- fase 2 pra 3
	"f1": {"c": E, "de": Vector3(22.95, 1.3, 1.25), "pra": Vector3(22.7, 0.6, 1.98), "f": 46.0, "l": [[Vector3(22.2, 1.7, 1.4), "dfeaf2", 1.3, 2.6]], "x": [["sacos"]]},
	"f2": {"c": E, "de": Vector3(23.0, 1.42, 1.78), "pra": Vector3(22.68, 1.65, 0.9), "f": 28.0, "g": [["heroi", Vector3(22.66, 0, 0.85), 14, "sentado_pensa_pe"]], "l": [[Vector3(22.7, 0.9, 1.7), "dfeaf2", 1.6, 2.4], [Vector3(21.9, 2.0, 0.3), "ff9a50", 1.4, 2.2]]},
	"f3": {"c": E, "de": Vector3(-9.02, 1.13, -7.62), "pra": Vector3(-9.1, 0.825, -7.34), "f": 34.0, "e": 0.42, "l": [[Vector3(-8.7, 1.2, -7.1), "ffcf96", 0.07, 1.6]], "x": [["nome"]]},
	"f4": {"c": E, "de": Vector3(3.9, 1.15, -15.3), "pra": Vector3(12.0, 1.75, -14.2), "f": 46.0, "g": [["heroi", Vector3(7.2, 0, -14.9), 82, "anda"]]},
	"c1": {"c": B, "de": Vector3(-35.6, 1.5, 11.0), "pra": Vector3(-39.6, 1.5, 13.4), "f": 40.0, "g": [["celine", Vector3(-39.9, 0, 12.6), 70, "espera1", "pistola"]], "l": [[Vector3(-38.6, 2.6, 11.6), FRIA, 3.4, 6.0], [Vector3(-37.0, 2.4, 13.6), QUENTE, 2.6, 6.0]]},
	"c2": {"c": B, "de": Vector3(-3.3, 1.62, 0.6), "pra": Vector3(-4.55, 1.58, -0.75), "f": 36.0, "g": [["heroi", Vector3(-4.1, 0, -0.45), 42, "espera1"], ["celine", Vector3(-5.15, 0, -1.0), 48, "MIRA", "pistola", Vector3(-4.1, 1.68, -0.45)]], "l": [[Vector3(-3.4, 1.9, -0.6), QUENTE, 0.7, 2.6], [Vector3(-5.4, 2.0, 0.0), FRIA, 1.2, 2.6]]},
	"c3": {"c": B, "de": Vector3(-4.4, 1.63, 0.2), "pra": Vector3(-4.6, 1.595, -0.7), "f": 12.0, "g": [["celine", Vector3(-4.6, 0, -0.75), 12, "espera1"]], "l": [[Vector3(-3.7, 1.9, -0.2), FRIA, 0.5, 2.4], [Vector3(-5.4, 1.7, -0.9), QUENTE, 0.4, 2.2]]},
	"c4": {"c": B, "de": Vector3(-1.05, 1.24, -3.46), "pra": Vector3(-1.2, 1.085, -3.62), "f": 26.0, "x": [["obj", "lacre", Vector3(-1.2, 1.083, -3.62), 100, 0.34, "objetos"]], "l": [[Vector3(-1.5, 1.4, -3.4), FRIA, 0.9, 1.2]]},
	"c5": {"c": B, "de": Vector3(-24.6, 1.4, 12.6), "pra": Vector3(-31.6, 1.75, 9.2), "f": 50.0, "g": [["celine", Vector3(-28.0, 0, 11.2), -110, "anda"], ["trava1", Vector3(-30.6, 0, 8.4), 60, "TRAVA"], ["trava3", Vector3(-29.0, 0, 7.8), 20, "TRAVA"], ["trava2", Vector3(-32.6, 0, 9.8), 90, "TRAVA"]], "l": [[Vector3(-27.6, 2.8, 12.6), FRIA, 1.6, 5.0], [Vector3(-31.6, 2.6, 10.6), QUENTE, 1.4, 5.0]]},
	"c6": {"c": B, "de": Vector3(-1.08, 1.25, -3.44), "pra": Vector3(-1.2, 1.09, -3.62), "f": 28.0, "x": [["caixa", Vector3(0.1, 0.022, 0.062), Vector3(-1.2, 1.095, -3.62), "8c1f18", 16], ["papel", Vector3(-1.2, 1.107, -3.62), 16, 0.092, "HOTEL", "BEIRA-MAR"]], "l": [[Vector3(-0.9, 1.4, -3.85), QUENTE, 0.8, 1.2]]},
	# ---- fase 3 pra 4
	"o1": {"c": H, "de": Vector3(-11.4, 1.15, 10.9), "pra": Vector3(-13.4, 1.35, 13.6), "f": 44.0, "l": [[Vector3(-12.6, 2.4, 12.2), QUENTE, 1.6, 4.0]]},
	"o2": {"c": H, "de": Vector3(-8.0, 1.0, 10.8), "pra": Vector3(2.0, 1.9, 7.6), "f": 50.0, "x": [["obj", "caminhao", Vector3(5.5, 0, 7.6), 0, 1.0, "hotel_pecas"]], "l": [[Vector3(-0.5, 1.2, 7.4), "ff3020", 2.4, 5.0]]},
	"o3": {"c": H, "de": Vector3(-6.6, 5.2, 9.6), "pra": Vector3(-7.6, 0.2, 7.9), "f": 46.0, "g": [["heroi", Vector3(-7.4, 0, 8.6), 150, "caido"]], "l": [[Vector3(-9.6, 2.6, 9.6), QUENTE, 2.2, 6.0]]},
	"o4": {"c": H, "de": Vector3(-6.0, 0.3, 11.2), "pra": Vector3(-7.3, 0.95, 8.0), "f": 50.0, "g": [["heroi", Vector3(-7.4, 0, 8.6), 150, "caido"], ["celine", Vector3(-7.0, 0, 7.4), 20, "espera1"]], "l": [[Vector3(-5.8, 1.8, 7.2), FRIA, 1.8, 4.0], [Vector3(-9.4, 1.8, 9.4), QUENTE, 1.2, 4.0]]},
	"d1": {"c": B, "de": Vector3(-9.2, Y + 1.5, 4.9), "pra": Vector3(-12.2, Y + 0.75, 3.1), "f": 50.0, "g": [["heroi", Vector3(-11.45, Y, 3.2), 70, "sentado"]], "l": [[Vector3(-10.0, Y + 2.2, 5.2), "fff0d0", 3.2, 5.0]]},
	"d2": {"c": B, "de": Vector3(-8.75, Y + 1.4, -8.6), "pra": Vector3(-10.1, Y + 0.95, -7.3), "f": 52.0, "g": [["celine", Vector3(-10.2, Y, -7.5), 90, "sentado"]], "x": [["arma", "pistola", Vector3(-9.5, Y + 0.79, -7.4), 40]], "l": [[Vector3(-9.2, Y + 2.0, -8.0), "fff0d0", 2.2, 4.0]]},
	"d3": {"c": B, "de": Vector3(-9.42, Y + 1.22, -7.32), "pra": Vector3(-9.5, Y + 0.77, -7.25), "f": 40.0, "x": [["papel", Vector3(-9.5, Y + 0.765, -7.25), 80, 0.3, "NOTA FISCAL", "SANTOS, 12/88\\nLACRE 4471\\nG. MARTINS"]], "l": [[Vector3(-9.1, Y + 1.5, -7.6), "fff0d0", 0.8, 2.0]]},
	"d4": {"c": B, "de": Vector3(-11.5, Y + 0.95, -1.75), "pra": Vector3(-11.6, Y + 0.43, -1.95), "f": 40.0, "x": [["papel", Vector3(-11.6, Y + 0.452, -1.95), 6, 0.36, "FOLHA DO CERRADO", "CHACINA EM BAR\\nDO CENTRO.\\nPOLÍCIA PROCURA\\nHOMEM DE SOBRETUDO."]], "l": [[Vector3(-11.2, Y + 1.2, -2.4), "fff0d0", 0.8, 2.0]]},
	"d5": {"c": B, "de": Vector3(-8.9, Y + 1.55, -9.3), "pra": Vector3(-9.9, Y + 1.25, -7.0), "f": 56.0, "g": [["celine", Vector3(-9.05, Y, -8.0), -20, "fala2"], ["heroi", Vector3(-10.9, Y, -6.6), 130, "ouve"]], "l": [[Vector3(-10.6, Y + 2.2, -8.0), "fff0d0", 2.4, 4.0]]},
	"d6": {"c": B, "de": Vector3(-4.2, 1.6, 0.45), "pra": Vector3(-4.62, 1.5, -0.6), "f": 30.0, "g": [["celine", Vector3(-4.6, 0, -0.7), 18, "MIRA", "pistola", Vector3(-2.4, 1.5, 2.6)]], "l": [[Vector3(-3.4, 2.0, 0.0), "fff0d0", 0.9, 2.6], [Vector3(-5.6, 1.9, -1.0), FRIA, 0.6, 2.4]]},
	# ---- fase 4 pra 5
	"e1": {"c": F, "de": Vector3(20.4, 5.35, -16.6), "pra": Vector3(18.6, 4.65, -19.6), "f": 44.0, "x": [["obj", "cadeira_valdivio", Vector3(18.6, 4.02, -19.6), 25, 1.0, "frigorifico_pecas"]], "l": [[Vector3(19.6, 6.4, -18.2), QUENTE, 1.8, 4.0]]},
	"e2": {"c": B, "de": Vector3(-1.080, 1.52, -3.25), "pra": Vector3(-1.220, 1.09, -3.6), "f": 38.0, "x": [["papel", Vector3(-1.220, 1.086, -3.6), -5, 0.34, "SECRETARIA DO FRIO", "AUTORIZO A ENTRADA,\\nÀ 0H, DE CINCO\\nSERVIDORES E UM\\nDETIDO."]], "l": [[Vector3(-0.920, 1.7, -4.1), "e6f0ff", 0.8, 1.8]]},
	"e3": {"c": B, "de": Vector3(-18.2, 1.25, 12.2), "pra": Vector3(-20.5, 1.0, 14.3), "f": 48.0, "g": [["celine", Vector3(-20.3, 0, 13.8), 200, "espera1"]], "l": [[Vector3(-19.6, 2.0, 13.2), FRIA, 1.6, 4.0]]},
	"e4": {"c": B, "de": Vector3(-20.62, 1.25, 14.5), "pra": Vector3(-20.9, 0.92, 14.9), "f": 32.0, "x": [["corda", Vector3(-20.9, 0.93, 14.9)]], "l": [[Vector3(-20.4, 1.5, 14.6), QUENTE, 0.9, 1.6]]},
	"e5": {"c": B, "de": Vector3(-28.6, 1.1, 11.6), "pra": Vector3(-24.4, 1.0, 10.0), "f": 54.0, "l": [[Vector3(-27.0, 0.7, 9.8), "ff3020", 1.6, 3.0], [Vector3(-20.0, 1.0, 10.2), QUENTE, 5.0, 9.0]]},
	# ---- fase 5 pra 6
	"g1": {"c": B, "de": Vector3(-8.0, 1.62, 0.6), "pra": Vector3(-4.6, 1.5, -0.7), "f": 17.0, "g": [["cido", Vector3(-4.6, 0, -0.7), 20, "nervoso"]], "l": [[Vector3(-5.4, 2.0, 0.2), QUENTE, 1.0, 2.6]], "x": [["luneta"]]},
	"g2": {"c": B, "de": Vector3(-4.0, 1.64, 0.35), "pra": Vector3(-4.6, 1.58, -0.7), "f": 24.0, "g": [["celine", Vector3(-4.6, 0, -0.7), -20, "telefone_m"]], "l": [[Vector3(-3.6, 2.0, -0.4), FRIA, 0.9, 2.6], [Vector3(-5.6, 1.8, -0.6), QUENTE, 0.4, 2.4]]},
	"g3": {"c": B, "de": Vector3(-1.080, 1.5, -3.25), "pra": Vector3(-1.220, 1.09, -3.6), "f": 36.0, "x": [["caixa", Vector3(0.34, 0.012, 0.26), Vector3(-1.220, 1.09, -3.62), "23415c", 7], ["papel", Vector3(-1.220, 1.099, -3.62), 7, 0.24, "HARLAN BAY", "SANTOS 12/88"], ["caixa", Vector3(0.04, 0.025, 0.04), Vector3(-1.020, 1.1, -3.5), "b8862b", 20], ["caixa", Vector3(0.04, 0.025, 0.04), Vector3(-0.990, 1.1, -3.58), "a01c1c", 50]], "l": [[Vector3(-0.920, 1.6, -4.0), QUENTE, 0.8, 1.6]]},
	"g4": {"c": B, "e": 0.75, "de": Vector3(-1.120, 1.46, -3.28), "pra": Vector3(-1.220, 1.09, -3.58), "f": 36.0, "x": [["papel", Vector3(-1.220, 1.086, -3.58), -4, 0.32, "TRIPULAÇÃO", "3. A. REYES\\n4. E. VILLA FLORES\\n5. J. SANTOS"], ["carimbos", Vector3(-1.220, 1.09, -3.58)]], "l": [[Vector3(-0.920, 1.7, -4.0), "e6f0ff", 0.35, 1.8]]},
	"g5": {"c": P, "de": Vector3(-3.4, 1.5, -11.0), "pra": Vector3(0.6, 3.0, -30.0), "f": 56.0, "g": [["heroi", Vector3(-0.8, 0, -15.4), 184, "anda", "ak"]], "l": [[Vector3(-2.4, 2.6, -14.0), FRIA, 2.0, 5.0]]},
	# ---- fase 6 pra 7
	"h1": {"c": B, "de": Vector3(-13.0, 1.5, 10.2), "pra": Vector3(-13.6, 0.95, 9.4), "f": 42.0, "x": [["papel", Vector3(-13.6, 0.93, 9.45), 14, 0.42, "FINADOS", "PONTO FACULTATIVO\\n1988"]], "e": 1.1, "l": [[Vector3(-13.2, 2.0, 9.0), QUENTE, 0.5, 2.4]]},
	"h2": {"c": E, "de": Vector3(-10.3, 1.55, -8.9), "pra": Vector3(-8.3, 1.25, -6.3), "f": 52.0, "g": [["heroi", Vector3(-8.0, 0, -5.9), 200, "anota"]], "l": [[Vector3(-7.8, 2.2, -6.6), QUENTE, 1.0, 3.0]]},
	"h3": {"c": S, "de": Vector3(0.2, -1.7, -9.6), "pra": Vector3(-1.4, -4.2, -7.1), "f": 46.0, "l": [[Vector3(-0.2, -2.6, -8.8), FRIA, 1.6, 4.0]]},
	"h4": {"c": S, "de": Vector3(-1.4, -4.05, -7.1), "pra": Vector3(-1.4, -2.75, -8.5), "f": 52.0, "g": [["heroi", Vector3(-1.4, -4.2, -8.75), 0, "espera1"]], "l": [[Vector3(-0.6, -3.4, -7.4), FRIA, 1.2, 3.0]]},
	# ---- fim da primeira hora
	"z1": {"c": E, "de": Vector3(4.8, 1.2, -16.0), "pra": Vector3(6.6, 0.95, -14.6), "f": 48.0, "g": [["heroi", Vector3(6.6, 0, -14.5), 215, "sentado"]], "l": [[Vector3(5.4, 1.9, -15.2), FRIA, 1.4, 3.5]]},
	"z2": {"c": B, "de": Vector3(-24.9, 1.72, 13.5), "pra": Vector3(-28.0, 1.5, 11.2), "f": 42.0, "g": [["celine", Vector3(-25.6, 0, 12.75), -125, "MIRA", "pistola", Vector3(-28.0, 1.5, 11.0)], ["heroi", Vector3(-28.1, 0, 11.0), 55, "espera1"]], "l": [[Vector3(-26.8, 2.6, 10.6), FRIA, 2.0, 5.0], [Vector3(-29.4, 2.2, 12.6), QUENTE, 1.4, 4.0]]},
	"z3": {"c": B, "de": Vector3(-4.35, 1.62, 0.3), "pra": Vector3(-4.6, 1.58, -0.7), "f": 22.0, "g": [["celine", Vector3(-4.6, 0, -0.7), 5, "fala1"]], "l": [[Vector3(-5.4, 1.4, 0.0), FRIA, 0.7, 2.4]]},
	"z4": {"c": B, "de": Vector3(-27.6, 0.55, 12.3), "pra": Vector3(-28.0, 0.05, 11.7), "f": 40.0, "x": [["obj", "lacre", Vector3(-28.0, 0.03, 11.7), 30, 0.7, "objetos"]], "l": [[Vector3(-28.4, 1.0, 11.2), FRIA, 1.6, 2.6]]},
	"z5": {"c": B, "de": Vector3(-20.6, 1.7, 13.4), "pra": Vector3(-29.0, 1.0, 10.6), "f": 50.0, "g": [["trava1", Vector3(-24.4, 0, 12.0), 75, "manca"], ["trava2", Vector3(-25.6, 0, 11.8), 75, "anda_bebado"], ["trava3", Vector3(-26.7, 0, 11.7), 75, "anda"], ["trava4", Vector3(-27.9, 0, 11.4), 75, "anda"], ["trava1", Vector3(-29.0, 0, 11.2), 75, "anda_bebado"], ["trava2", Vector3(-30.2, 0, 11.1), 75, "manca"], ["heroi", Vector3(-32.6, 0, 10.8), 75, "anda"]], "l": [[Vector3(-26.0, 3.4, 13.6), "e8eefc", 4.0, 9.0], [Vector3(-32.0, 3.4, 12.6), "e8eefc", 3.0, 8.0]]},
	"z6": {"c": B, "e": 0.9, "de": Vector3(-23.1, 1.55, 10.6), "pra": Vector3(-23.2, 0.95, 9.85), "f": 44.0, "x": [["papel", Vector3(-23.2, 0.97, 9.8), 6, 0.46, "FOLHA DO CERRADO", "IDENTIFICADOS OS\\nMORTOS DO BAR"]], "l": [[Vector3(-22.6, 2.2, 10.0), "f4f2ea", 0.7, 3.0]]},
	"z7": {"c": B, "de": Vector3(-4.6, 1.62, 1.5), "pra": Vector3(-4.6, 1.56, -0.7), "f": 18.0, "g": [["capanga1", Vector3(-5.05, 0, -0.7), 0, "espera1"], ["capanga2", Vector3(-4.6, 0, -0.72), 0, "espera2"], ["capanga3", Vector3(-4.15, 0, -0.7), 0, "ri"]], "l": [[Vector3(-4.6, 2.0, 0.8), "f4f2ea", 1.8, 3.0]]},
	"z8": {"c": B, "de": Vector3(0.6, 1.5, -1.0), "pra": Vector3(-1.4, 1.3, -2.9), "f": 40.0, "g": [["capanga3", Vector3(-1.5, 0, -2.6), 60, "bebe"]], "l": [[Vector3(-0.4, 2.2, -1.8), QUENTE, 1.6, 3.5]]},
	"z9": {"c": B, "de": Vector3(-36.0, 1.5, 13.4), "pra": Vector3(-26.0, 1.7, 6.6), "f": 52.0, "g": [["heroi", Vector3(-33.4, 0, 12.2), 130, "espera1"], ["tonho", Vector3(-23.4, 0, 7.4), -60, "fala1"], ["trava3", Vector3(-22.2, 0, 7.6), -80, "ouve"], ["trava4", Vector3(-24.6, 0, 7.6), 40, "espera1"], ["capanga8", Vector3(-20.8, 0, 7.4), -30, "espera2"]], "l": [[Vector3(-24.0, 4.0, 10.0), "f4f2ea", 6.0, 10.0], [Vector3(-33.0, 4.0, 13.8), "f4f2ea", 5.0, 8.0]]},
	"z10": {"c": B, "de": Vector3(-0.98, 1.34, -3.40), "pra": Vector3(-1.2, 1.09, -3.62), "f": 42.0, "x": [["arma", "pistola", Vector3(-1.2, 1.1, -3.62), 30]], "l": [[Vector3(-1.5, 1.5, -3.3), FRIA, 0.9, 1.4]]},
}
var lista: Array = []
var i := 0
var q := 0
var cena_de := ""
var postos: Array = []

func _initialize() -> void:
	var fase := load("res://scripts/fase.gd")
	fase.set("pular_menu", false)
	for n in OS.get_environment("QUAIS").split(",", false):
		if Q.has(n) and ResourceLoader.exists(Q[n]["c"]):
			lista.append(n)
	lista.sort_custom(func(a: String, b: String) -> bool: return Q[a]["c"] < Q[b]["c"])
	_abre()

func _abre() -> void:
	cena_de = Q[lista[i]]["c"]
	change_scene_to_file(cena_de)
	q = 0

const PASSO := 44

func _process(_d: float) -> bool:
	q += 1
	if q == 2:
		root.get_node("Ajustes").desfoque = false
		root.get_node("Efeitos").quente = true
	if q == 16:
		current_scene.tela.visible = false
		for c in current_scene.tela.get_children():
			if c is CanvasLayer:
				c.visible = false
		current_scene.jogador.set_process(false)
		current_scene.jogador.set_physics_process(false)
		# o hotel apaga os andares longe do jogador: la ele fica na rua, so que escondido
		current_scene.jogador.position = Vector3(-2, 0.05, 14.2) if cena_de == H else Vector3(0, -30, 0)
		current_scene.jogador.visible = false
	if q < 18:
		RenderingServer.render_loop_enabled = q > 14
		return false
	var k := (q - 18) % PASSO
	# desenhar aqui custa caro: so os ultimos quadros de cada foto (precisa de --fixed-fps)
	RenderingServer.render_loop_enabled = k >= PASSO - 4 and k <= PASSO - 2
	if k == 0:
		_arma(Q[lista[i]])
	elif k == PASSO - 2:
		_foto(lista[i])
	elif k == PASSO - 1:
		for p: Node in postos:
			if is_instance_valid(p):
				p.queue_free()
		postos.clear()
		i += 1
		if i >= lista.size():
			OS.kill(OS.get_process_id())
			return true
		if Q[lista[i]]["c"] != cena_de:
			_abre()
	return false

func _arma(f: Dictionary) -> void:
	var cam: Camera3D = current_scene.jogador.camera
	cam.near = 0.02
	var we: WorldEnvironment = current_scene.find_children("*", "WorldEnvironment", true, false)[0]
	# natureza-morta de perto estoura facil: luz fraca e exposicao menor
	var perto: bool = not f.has("g") and (f["de"] as Vector3).distance_to(f["pra"]) < 1.0
	var forca := 0.13 if perto else 0.62
	we.environment.tonemap_exposure = f.get("e", 1.5 if perto else 1.75)
	cam.fov = f["f"]
	cam.global_transform = Transform3D(Basis.looking_at((f["pra"] - f["de"]).normalized()), f["de"])
	for a: Array in f.get("g", []):
		_ator(a)
	for l: Array in f.get("l", []):
		var o: OmniLight3D = current_scene.luz(l[0], Color(l[1] as String), l[2] * forca, l[3], false, true)
		o.omni_shadow_mode = OmniLight3D.SHADOW_CUBE
		postos.append(o)
	for x: Array in f.get("x", []):
		_extra(x)

func _ator(a: Array) -> void:
	var g: String = a[3]
	if g == "TRAVA" or g == "caido":
		var t: Node3D = current_scene.travado(a[1], a[2], 0, 0 if g == "TRAVA" else 2, a[0])
		postos.append(t)
		return
	var no := Node3D.new()
	no.position = a[1]
	no.rotation_degrees.y = a[2]
	current_scene.add_child(no)
	var b: Node3D = load("res://scripts/boneco.gd").new()
	no.add_child(b)
	b.montar(a[0], no, 0)
	b.empunhar(a[4] if a.size() > 4 else "")
	b.mira.peso_braco = 1.0 if g == "MIRA" else 0.0
	b.mira.peso_tronco = 0.35 if g == "MIRA" else 0.0
	b.mira.peso_apoio = 1.0
	if a.size() > 5:
		b.mira.alvo = a[5]
	b.locomover(Vector2.ZERO, 1.0)
	if g != "MIRA":
		b.gesto({"sentado_pensa_pe": "espera2", "telefone_m": "fala1"}.get(g, g), 0.05)
	postos.append(no)

func _extra(x: Array) -> void:
	match x[0]:
		"obj":
			_objeto(x[1], x[2], x[3], x[4], x[5])
		"arma":
			var a := Node3D.new()
			current_scene.add_child(a)
			a.add_child(load("res://scripts/arma.gd").nova(x[1]))
			a.position = x[2]
			a.rotation_degrees = Vector3(90, x[3], 0)
			postos.append(a)
		"farol":
			for d: float in [-0.8, 0.8]:
				var lado: Vector3 = (x[2] as Vector3).cross(Vector3.UP).normalized() * d
				var s: SpotLight3D = current_scene.holofote(x[1] + lado, Vector3.ZERO, Color("ffe6b8"), 10.0, 18.0, 30.0, 3.0)
				s.basis = Basis.looking_at(x[2])
				postos.append(s)
				_halo(x[1] + lado, 1.1, Color(1.0, 0.85, 0.6, 0.9))
		"rabeira":
			for d: float in [-0.75, 0.75]:
				_halo(x[1] + Vector3(0, 0, d), 1.0, Color(1.0, 0.08, 0.05, 1.0))
		"caixa":
			var n := Node3D.new()
			current_scene.add_child(n)
			n.position = x[2]
			n.rotation_degrees.y = x[4]
			var mat: StandardMaterial3D = load("res://scripts/obra.gd").liso(Color(x[3] as String), 0.6)
			if x[3] == "000000":
				mat = StandardMaterial3D.new()
				mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				mat.albedo_color = Color.BLACK
			load("res://scripts/obra.gd").caixa(n, x[1], mat, Vector3.ZERO, Vector3.ZERO, false)
			postos.append(n)
		"papel":
			_papel(x)
		"sacos":
			for n in 5:
				_objeto("lacre", Vector3(22.42 + n * 0.14, 0.655, 1.92 + 0.07 * sin(n * 2.0)), n * 67.0, 0.3, "objetos")
		"nome":
			_letra("Finado", Vector3(-9.10, 0.8285, -7.36), 192, 160, 0.0004, "letrista", Color("141a30"))
		"carimbos":
			for n in 3:
				_letra("DESERTOR", x[1] + Vector3(0.075, 0.002, -0.005 + n * 0.062), -4 + n * 5 + 0.0, 90, 0.0004, "cartaz", Color("8c0606"))
		"corda":
			for n in 5:
				var t := TorusMesh.new()
				t.inner_radius = 0.045 + n * 0.004
				t.outer_radius = 0.066 + n * 0.004
				var m := MeshInstance3D.new()
				m.mesh = t
				m.material_override = load("res://scripts/obra.gd").liso(Color("a08a60"), 0.95)
				current_scene.add_child(m)
				m.position = x[1] + Vector3(0.03 * sin(n * 2.4), 0.03 + n * 0.012, 0.03 * cos(n * 2.4))
				m.rotation = Vector3(n * 0.9, n * 1.7, n * 0.6)
				postos.append(m)

func _papel(x: Array) -> void:
	var larg: float = x[3]
	var n := Node3D.new()
	current_scene.add_child(n)
	n.position = x[1]
	n.rotation_degrees.y = x[2]
	var obra := load("res://scripts/obra.gd")
	obra.caixa(n, Vector3(larg, 0.001, larg * (1.3 if x[4] != "" and larg > 0.15 else 0.62)), obra.liso(Color("cfc6ab"), 0.92), Vector3.ZERO, Vector3.ZERO, false)
	postos.append(n)
	var alto := larg * (1.3 if x[4] != "" and larg > 0.15 else 0.62)
	if x[4] != "":
		_letra(x[4], Vector3(0, 0.0015, -alto * (0.40 if larg > 0.15 else 0.2)), 0, 64, larg * 0.9 / (64.0 * 0.5 * (x[4] as String).length()), "bebas", Color("16130f"), n)
	var linhas := (x[5] as String).replace("\\n", "\n").split("\n")
	var maior := 6
	for l in linhas:
		maior = maxi(maior, l.length())
	var px := larg * 0.88 / (64.0 * 0.5 * maior)
	for k in linhas.size():
		_letra(linhas[k], Vector3(0, 0.0015, alto * (-0.24 if x[4] != "" and larg > 0.15 else 0.14 if x[4] != "" else 0.0) + k * px * 72.0), 0, 64, px, "bebas", Color("16130f"), n)
	if larg > 0.3:
		for k in 9:
			obra.caixa(n, Vector3(larg * (0.8 - 0.1 * (k % 3)), 0.0004, 0.0022), obra.liso(Color("57503f"), 0.9), Vector3(-larg * 0.04, 0.001, alto * 0.2 + k * alto * 0.028), Vector3.ZERO, false)

func _letra(t: String, p: Vector3, giro: float, tam: int, px: float, fonte: String, cor: Color, pai: Node3D = null) -> void:
	var w := Label3D.new()
	w.text = t
	var arq := "res://assets/fontes/%s.woff2" % fonte
	if ResourceLoader.exists(arq):
		w.font = load(arq)
	w.font_size = tam
	w.pixel_size = px
	w.modulate = cor
	w.outline_size = 0
	w.shaded = true
	w.position = p
	w.rotation_degrees = Vector3(-90, giro, 0)
	(pai if pai else current_scene).add_child(w)
	if pai == null:
		postos.append(w)

func _halo(p: Vector3, tam: float, cor: Color) -> void:
	var m := MeshInstance3D.new()
	var qd := QuadMesh.new()
	qd.size = Vector2.ONE * tam
	m.mesh = qd
	var mt := StandardMaterial3D.new()
	mt.albedo_texture = load("res://assets/texturas/brilho.png")
	mt.albedo_color = cor
	mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mt.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	mt.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	mt.emission_enabled = true
	m.material_override = mt
	current_scene.add_child(m)
	m.position = p
	postos.append(m)

func _objeto(nome: String, p: Vector3, giro: float, esc: float, arq: String) -> void:
	var n := Node3D.new()
	n.position = p
	n.rotation_degrees.y = giro
	n.scale = Vector3.ONE * esc
	current_scene.add_child(n)
	load("res://scripts/cenario.gd").por_peca(n, nome, Transform3D.IDENTITY, arq)
	postos.append(n)

func _foto(n: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(OS.get_environment("SAIDA") + "/" + n + ".png")
	printerr(n)
