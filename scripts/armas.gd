class_name Armas
## A ficha de cada arma. Tudo que muda de uma pra outra mora aqui.

const T := {
	"pistola": {"nome": "pistola .45", "pente": 15, "reserva": -1, "cadencia": 0.155, "dano": 34.0, "vel": 280.0, "erro": 0.006, "chumbos": 1, "recarga": 1.05, "som_recarga": "recarga",
		"som": "tiro", "coice": 0.005, "tremor": 0.12, "dupla": true, "longa": false, "solta": false, "boca": Vector3(0.197, 0.047, 0)},
	"revolver": {"nome": "revólver .38", "pente": 6, "reserva": 18, "cadencia": 0.34, "dano": 72.0, "vel": 260.0, "erro": 0.004, "chumbos": 1, "recarga": 1.55, "som_recarga": "tambor",
		"som": "tiro_revolver", "coice": 0.013, "tremor": 0.24, "dupla": true, "longa": false, "solta": false, "boca": Vector3(0.184, 0.0475, 0)},
	"doze": {"nome": "escopeta 12", "pente": 7, "reserva": 14, "cadencia": 0.86, "dano": 17.0, "vel": 210.0, "erro": 0.052, "chumbos": 9, "recarga": 2.2, "som_recarga": "tambor",
		"som": "tiro_12", "coice": 0.03, "tremor": 0.5, "dupla": false, "longa": true, "solta": false, "boca": Vector3(0.495, 0.05, 0)},
	"metralha": {"nome": "metralhadora 9 mm", "pente": 32, "reserva": 64, "cadencia": 0.078, "dano": 17.0, "vel": 260.0, "erro": 0.017, "chumbos": 1, "recarga": 1.45, "som_recarga": "recarga",
		"som": "tiro_metralha", "coice": 0.0036, "tremor": 0.09, "dupla": false, "longa": true, "solta": true, "boca": Vector3(0.242, 0.047, 0)},
}
const ORDEM := ["", "pistola", "revolver", "doze", "metralha"]
