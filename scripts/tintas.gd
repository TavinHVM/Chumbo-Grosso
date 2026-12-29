class_name Tintas
## As tintas de cada fase. Chumbo, papel e o vermelho de sangue sao iguais no jogo inteiro; o meio e de cada lugar.
## rampa = [claridade, cor] da sombra pra luz. sobra = quanto da cor de verdade do objeto passa. claro = quanto abre a sombra

const SANGUE := ["2a080b", "6d0f14", "b31d18", "e5432a"]
const FASES := {
	"boteco": {"rampa": [[0.0, "08070b"], [0.2, "23101a"], [0.45, "5c2422"], [0.68, "b4602a"], [0.87, "eab766"], [1.0, "f6e8c6"]],
		"tintas": ["08070b", "170c14", "2b131c", "4a1d20", "7a3322", "b05a28", "dc9546", "efc67e", "f6e8c6", "1c3234", "3c6060", "6f9078"], "sobra": 0.80, "claro": 1.18},
	"estacao": {"rampa": [[0.0, "08070d"], [0.2, "171429"], [0.45, "3a3058"], [0.68, "9a5f4a"], [0.87, "e9a557"], [1.0, "f8e6bf"]],
		"tintas": ["08070d", "12101f", "201b38", "372e56", "5b4668", "96604f", "d08a4c", "eeb972", "f8e6bf", "1a2c30", "35544e"], "sobra": 0.45, "claro": 1.23},
	"hotel": {"rampa": [[0.0, "0a070b"], [0.2, "24111f"], [0.45, "5d2b42"], [0.68, "b8655c"], [0.87, "eeb48c"], [1.0, "f8e8cc"]],
		"tintas": ["0a070b", "190d18", "2e1527", "512640", "85405a", "b9685f", "e09a78", "f1c6a0", "f8e8cc", "10231f", "22443a", "4c7259"], "sobra": 0.34, "claro": 1.18},
	"frigorifico": {"rampa": [[0.0, "07090c"], [0.2, "0f1f26"], [0.45, "2c4a4a"], [0.7, "8f8558"], [0.88, "dcc894"], [1.0, "f3ecd2"]],
		"tintas": ["07090c", "0f1a20", "17303a", "2c4a4a", "55695a", "8c8058", "bfa468", "e2cf9e", "f6efd6"], "sobra": 0.60, "claro": 1.08},
	"praca": {"rampa": [[0.0, "06080f"], [0.2, "0d1830"], [0.45, "22386a"], [0.68, "6f7a8a"], [0.86, "f0a848"], [1.0, "fbe9bd"]],
		"tintas": ["06080f", "0a1122", "111f3e", "1f3462", "3d5682", "77808a", "c98a4a", "f3b45c", "fbe9bd", "12302a", "28523c", "5b7a48"], "sobra": 0.72, "claro": 1.18},
	"secretaria": {"rampa": [[0.0, "080a08"], [0.2, "141f18"], [0.45, "344a30"], [0.68, "8a8a48"], [0.87, "d9cb84"], [1.0, "f4edc8"]],
		"tintas": ["080a08", "101812", "1b2a1f", "31462e", "57693a", "8c8a48", "bfb066", "e0d394", "f4edc8"], "sobra": 0.60, "claro": 1.13},
	"galeria": {"rampa": [[0.0, "090807"], [0.2, "1d1a12"], [0.45, "4a4422"], [0.68, "9a8a22"], [0.87, "e6d03c"], [1.0, "fbf3b4"]],
		"tintas": ["090807", "15130d", "262216", "433d20", "6e6524", "a08f22", "d2bb2c", "efdc58", "fbf3b4", "12282c", "27494c", "4f7a72"], "sobra": 0.45, "claro": 1.13},
}

static func oklab(c: Color) -> Vector3:
	var s := c.srgb_to_linear()
	var l := pow(0.41222147 * s.r + 0.53633254 * s.g + 0.05144599 * s.b, 1.0 / 3.0)
	var m := pow(0.21190350 * s.r + 0.68069955 * s.g + 0.10739696 * s.b, 1.0 / 3.0)
	var n := pow(0.08830246 * s.r + 0.28171884 * s.g + 0.62997870 * s.b, 1.0 / 3.0)
	return Vector3(0.21045426 * l + 0.79361779 * m - 0.00407205 * n, 1.97799850 * l - 2.42859221 * m + 0.45059371 * n, 0.02590404 * l + 0.78277177 * m - 0.80867577 * n)

static func aplicar(m: ShaderMaterial, fase: String) -> void:
	var f: Dictionary = FASES.get(fase, FASES["boteco"])
	var lab := PackedVector3Array()
	var cor := PackedVector3Array()
	for h: String in (f["tintas"] as Array) + SANGUE:
		var c := Color(h)
		lab.append(oklab(c))
		cor.append(Vector3(c.r, c.g, c.b))
	m.set_shader_parameter("quantas", lab.size())
	while lab.size() < 16:
		lab.append(lab[0])
		cor.append(cor[0])
	var rampa := PackedVector4Array()
	for p: Array in f["rampa"]:
		var k := oklab(Color(p[1]))
		rampa.append(Vector4(p[0], k.x, k.y, k.z))
	m.set_shader_parameter("tintas", lab)
	m.set_shader_parameter("tintas_cor", cor)
	m.set_shader_parameter("rampa", rampa)
	m.set_shader_parameter("cor_viva", f["sobra"])
	m.set_shader_parameter("claro", f["claro"])
