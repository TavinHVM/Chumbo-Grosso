class_name Armas
## A ficha de cada arma. Tudo que muda de uma pra outra mora aqui.
## jeito = como recarrega: pente, tambor, tubo (cartucho por cartucho, da pra interromper atirando). anda = o que a peca movel faz no tiro.
## Pontos em metros a partir do alto do cabo (X pro cano, Y pra cima, Z pra direita): boca, janela, mao_e (onde a esquerda segura), pente_em (onde ela pega o pente), puxa (ferrolho).

const T := {
	"pistola": {"nome": "pistola .45", "pente": 15, "reserva": -1, "cadencia": 0.26, "dano": 34.0, "vel": 280.0, "erro": 0.006, "chumbos": 1, "recarga": 1.25, "jeito": "pente", "anda": "recuo", "curso": 0.034,
		"som": "tiro", "coice": 0.005, "tremor": 0.12, "dupla": true, "longa": false, "auto": true,
		"boca": Vector3(0.166, 0.044, 0), "janela": Vector3(0.045, 0.056, 0.012), "pente_em": Vector3(-0.022, -0.09, 0), "puxa": Vector3(-0.03, 0.047, 0), "sai": Vector3(-0.25, -0.97, 0)},
	"revolver": {"nome": "revólver .38", "pente": 6, "reserva": 18, "cadencia": 0.46, "dano": 72.0, "vel": 260.0, "erro": 0.004, "chumbos": 1, "recarga": 1.9, "jeito": "tambor", "anda": "tambor",
		"som": "tiro_revolver", "coice": 0.013, "tremor": 0.24, "dupla": true, "longa": false,
		"boca": Vector3(0.184, 0.0475, 0), "pente_em": Vector3(0.005, 0.035, -0.035), "sai": Vector3(-1, 0, 0)},
	"aguia": {"nome": "Águia .50", "pente": 7, "reserva": 14, "cadencia": 0.48, "dano": 95.0, "vel": 300.0, "erro": 0.005, "chumbos": 1, "recarga": 1.45, "jeito": "pente", "anda": "recuo", "curso": 0.045,
		"som": "tiro_aguia", "coice": 0.021, "tremor": 0.36, "dupla": true, "longa": false,
		"boca": Vector3(0.212, 0.0475, 0), "janela": Vector3(0.035, 0.05, 0.015), "pente_em": Vector3(-0.022, -0.11, 0), "puxa": Vector3(-0.05, 0.054, 0), "sai": Vector3(-0.22, -0.97, 0)},
	"doze": {"nome": "escopeta 12", "pente": 7, "reserva": 14, "cadencia": 0.86, "dano": 17.0, "vel": 210.0, "erro": 0.052, "chumbos": 9, "recarga": 0.46, "jeito": "tubo", "anda": "bomba", "curso": 0.075,
		"som": "tiro_12", "coice": 0.03, "tremor": 0.5, "dupla": false, "longa": true,
		"boca": Vector3(0.495, 0.05, 0), "janela": Vector3(0.09, 0.055, 0.02), "mao_e": Vector3(0.30, 0.012, 0), "pente_em": Vector3(0.10, 0.02, 0), "sai": Vector3(-0.45, -0.9, 0)},
	"spas": {"nome": "SPAS-12", "pente": 8, "reserva": 16, "cadencia": 0.62, "dano": 17.0, "vel": 210.0, "erro": 0.058, "chumbos": 9, "recarga": 0.42, "jeito": "tubo", "anda": "ferrolho", "curso": 0.075,
		"som": "tiro_spas", "coice": 0.028, "tremor": 0.46, "dupla": false, "longa": true,
		"boca": Vector3(0.71, 0.065, 0), "janela": Vector3(0.086, 0.0635, 0.019), "mao_e": Vector3(0.315, 0.012, 0), "pente_em": Vector3(0.10, 0.02, 0), "sai": Vector3(-0.45, -0.9, 0)},
	"metralha": {"nome": "metralhadora 9 mm", "pente": 32, "reserva": 64, "cadencia": 0.078, "dano": 17.0, "vel": 260.0, "erro": 0.017, "chumbos": 1, "recarga": 1.55, "jeito": "pente", "anda": "recuo", "curso": 0.035,
		"som": "tiro_metralha", "coice": 0.0036, "tremor": 0.09, "dupla": false, "longa": true, "auto": true,
		"boca": Vector3(0.242, 0.047, 0), "janela": Vector3(0.08, 0.055, 0.02), "mao_e": Vector3(0.082, -0.075, 0), "abraca": true, "pente_em": Vector3(0.08, -0.11, 0), "puxa": Vector3(0.05, 0.085, 0), "sai": Vector3(0.0, -1, 0)},
	"thompson": {"nome": "Thompson .45", "pente": 50, "reserva": 100, "cadencia": 0.088, "dano": 23.0, "vel": 260.0, "erro": 0.018, "chumbos": 1, "recarga": 1.8, "jeito": "pente", "anda": "recuo", "curso": 0.06,
		"som": "tiro_thompson", "coice": 0.0046, "tremor": 0.12, "dupla": false, "longa": true, "auto": true,
		"boca": Vector3(0.48, 0.055, 0), "janela": Vector3(0.107, 0.058, 0.017), "mao_e": Vector3(0.276, -0.03, 0), "pente_em": Vector3(0.123, -0.12, 0), "puxa": Vector3(0.12, 0.085, 0), "sai": Vector3(0.0, -1, 0)},
	"ak": {"nome": "AK-47", "pente": 30, "reserva": 60, "cadencia": 0.105, "dano": 34.0, "vel": 330.0, "erro": 0.013, "chumbos": 1, "recarga": 1.95, "jeito": "pente", "anda": "recuo", "curso": 0.065,
		"som": "tiro_ak", "coice": 0.0075, "tremor": 0.19, "dupla": false, "longa": true, "auto": true,
		"boca": Vector3(0.57, 0.057, 0), "janela": Vector3(0.076, 0.064, 0.016), "mao_e": Vector3(0.235, 0.026, 0), "pente_em": Vector3(0.15, -0.09, 0), "puxa": Vector3(0.09, 0.06, 0.03), "sai": Vector3(0.45, -0.89, 0)},
	"m4": {"nome": "fuzil M4", "pente": 30, "reserva": 60, "cadencia": 0.080, "dano": 28.0, "vel": 350.0, "erro": 0.008, "chumbos": 1, "recarga": 1.75, "jeito": "pente", "anda": "recuo", "curso": 0.055,
		"som": "tiro_m4", "coice": 0.0052, "tremor": 0.14, "dupla": false, "longa": true, "auto": true,
		"boca": Vector3(0.53, 0.062, 0), "janela": Vector3(0.093, 0.0625, 0.015), "mao_e": Vector3(0.24, 0.037, 0), "pente_em": Vector3(0.112, -0.09, 0), "puxa": Vector3(-0.03, 0.075, 0), "sai": Vector3(0.0, -1, 0)},
	"scar": {"nome": "fuzil SCAR", "pente": 20, "reserva": 40, "cadencia": 0.10, "dano": 44.0, "vel": 360.0, "erro": 0.007, "chumbos": 1, "recarga": 1.75, "jeito": "pente", "anda": "recuo", "curso": 0.042,
		"som": "tiro_ak", "coice": 0.008, "tremor": 0.2, "dupla": false, "longa": true, "auto": true,
		"boca": Vector3(0.57, 0.063, 0), "janela": Vector3(0.087, 0.0635, 0.019), "mao_e": Vector3(0.25, 0.034, 0), "pente_em": Vector3(0.112, -0.09, 0), "puxa": Vector3(0.13, 0.07, -0.03), "sai": Vector3(0.0, -1, 0)},
	"awm": {"nome": "fuzil de precisão", "pente": 5, "reserva": 10, "cadencia": 1.35, "dano": 260.0, "vel": 420.0, "erro": 0.0, "chumbos": 1, "recarga": 2.3, "jeito": "pente", "anda": "ferrolho", "curso": 0.075, "luneta": true,
		"som": "tiro_awm", "coice": 0.034, "tremor": 0.6, "dupla": false, "longa": true,
		"boca": Vector3(0.93, 0.061, 0), "janela": Vector3(0.10, 0.07, 0.015), "mao_e": Vector3(0.30, 0.022, 0), "pente_em": Vector3(0.126, -0.03, 0), "puxa": Vector3(0.085, 0.045, 0.045), "sai": Vector3(0.0, -1, 0)},
	"machete": {"nome": "facão", "pente": 0, "reserva": 0, "cadencia": 0.4, "dano": 135.0, "vel": 0.0, "erro": 0.0, "chumbos": 0, "recarga": 0.0, "jeito": "", "lamina": true,
		"som": "vento", "coice": 0.0, "tremor": 0.0, "dupla": false, "longa": false, "boca": Vector3(0.53, -0.007, 0)},
}
const ORDEM := ["", "pistola", "revolver", "aguia", "doze", "spas", "metralha", "thompson", "ak", "m4", "scar", "awm", "machete"]
## numero do teclado: cada um guarda uma familia, apertar de novo passa pra proxima dela
const LUGAR := {"pistola": 1, "revolver": 1, "aguia": 1, "doze": 2, "spas": 2, "metralha": 3, "thompson": 3, "ak": 4, "m4": 4, "scar": 4, "awm": 5, "machete": 6}

static func lamina(t: String) -> bool:
	return T.get(t, {}).get("lamina", false)

## O que a bala faz na carne. sangue = quanto espirra; estoura = chance de levar a cabeca embora de perto; perto e longe = ate onde bate cheio e onde ja bateu o minimo; resto = o que sobra do dano la
const ESTRAGO := {
	"pistola": {"sangue": 1.0, "estoura": 0.0, "perto": 16.0, "longe": 48.0, "resto": 0.62},
	"revolver": {"sangue": 1.25, "estoura": 0.0, "perto": 18.0, "longe": 50.0, "resto": 0.62},
	"aguia": {"sangue": 1.7, "estoura": 0.0, "perto": 22.0, "longe": 60.0, "resto": 0.65},
	"doze": {"sangue": 1.3, "estoura": 1.0, "perto": 7.0, "longe": 26.0, "resto": 0.22},
	"spas": {"sangue": 1.3, "estoura": 1.0, "perto": 6.5, "longe": 24.0, "resto": 0.22},
	"metralha": {"sangue": 1.1, "estoura": 0.0, "perto": 14.0, "longe": 42.0, "resto": 0.55},
	"thompson": {"sangue": 1.3, "estoura": 0.0, "perto": 15.0, "longe": 44.0, "resto": 0.55},
	"ak": {"sangue": 1.6, "estoura": 0.6, "perto": 32.0, "longe": 90.0, "resto": 0.7},
	"m4": {"sangue": 1.45, "estoura": 0.45, "perto": 34.0, "longe": 95.0, "resto": 0.7},
	"scar": {"sangue": 1.75, "estoura": 0.65, "perto": 34.0, "longe": 95.0, "resto": 0.72},
	"awm": {"sangue": 2.2, "estoura": 0.95, "perto": 90.0, "longe": 220.0, "resto": 0.85},
}

## 0 = a queima-roupa, 1 = longe demais pra essa arma
static func cansada(t: String, andou: float) -> float:
	var e: Dictionary = ESTRAGO.get(t, ESTRAGO["pistola"])
	return clampf((andou - e["perto"]) / (e["longe"] - e["perto"]), 0.0, 1.0)

static func quanto_doi(t: String, andou: float) -> float:
	return lerpf(1.0, ESTRAGO.get(t, ESTRAGO["pistola"])["resto"], cansada(t, andou))

static func quanto_sangra(t: String, andou: float) -> float:
	return ESTRAGO.get(t, ESTRAGO["pistola"])["sangue"] * lerpf(1.0, 0.6, cansada(t, andou))

## Tiro na cabeca que mata: a cabeca vai embora?
static func estoura(t: String, andou: float) -> bool:
	return randf() < ESTRAGO.get(t, ESTRAGO["pistola"])["estoura"] * (1.0 - cansada(t, andou))
