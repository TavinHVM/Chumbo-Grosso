class_name DetalhesFrio
## Faixas e tubulação em volta da câmara. Deixa livre o curso da porta.

static func _defensa(m: Miudezas, x: float, z: float, h: float) -> void:
	m.lata(Vector3(x, 0.032, z), 0.13, 0.064, "393935")
	m.lata(Vector3(x, h*0.5, z), 0.071, h, "bb7223")
	for i in 4:
		m.lata(Vector3(x, h-0.12-i*0.21, z), 0.073, 0.097, "242525")
	m.lata(Vector3(x, h, z), 0.072, 0.036, "a9a592", 0.063)

static func _registro(m: Miudezas, x: float, z: float) -> void:
	var giro := Vector3(90, 0, 0)
	m.lata(Vector3(x, 1.47, z), 0.046, 2.94, "6d8387")
	for y: float in [0.16, 0.38, 1.05, 1.47, 2.79]:
		m.lata(Vector3(x, y, z), 0.066, 0.07, "574334")
		m.lata(Vector3(x, y+0.027, z), 0.068, 0.011, "aaa797")
	m.lata(Vector3(x, 1.26, z), 0.093, 0.3, "616863")
	m.lata(Vector3(x, 1.26, z+0.072), 0.031, 0.19, "968c76", -1, 0.27, giro)
	m.lata(Vector3(x, 1.26, z+0.17), 0.042, 0.034, "872515", -1, 0.35, giro)
	for i in 12:
		var a := TAU * i / 12.0
		m.lata(Vector3(x+cos(a)*0.152, 1.26+sin(a)*0.152, z+0.169), 0.016, 0.085, "9e351c", -1, 0.4, Vector3(0, 0, rad_to_deg(a)), 6)
		if i % 3 == 0:
			m.lata(Vector3(x+cos(a)*0.076, 1.26+sin(a)*0.076, z+0.169), 0.013, 0.146, "7f291b", -1, 0.4, Vector3(0, 0, rad_to_deg(a)+90), 6)
	m.lata(Vector3(x, 1.87, z+0.068), 0.137, 0.16, "454b48", -1, 0.29, giro, 24)
	m.lata(Vector3(x, 1.87, z+0.15), 0.117, 0.015, "d8d0aa", -1, 0.29, giro, 24)
	for i in 15:
		var a := deg_to_rad(i*18.0-36)
		m.caixa(Vector3(x+cos(a)*0.094, 1.87+sin(a)*0.094, z+0.159), Vector3(0.018, 0.008, 0.004), "2a2927", Vector3(0, 0, rad_to_deg(a)))
	m.caixa(Vector3(x-0.022, 1.90, z+0.16), Vector3(0.011, 0.099, 0.004), "a3240e", Vector3(0, 0, 36))

static func montar(fase: Node3D) -> void:
	var m := Miudezas.new()
	m.quadro(13, Vector3(-17.70, 1.57, 0.331), 0.65)
	m.quadro(13, Vector3(10.92, 2.21, 0.331), 0.89)
	for x: float in [12.99, 16.61, 18.19, 21.81]:
		_defensa(m, x, 0.53, 2.18)
	m.fechar(fase)
	m = Miudezas.new()
	m.quadro(13, Vector3(-18.4, 1.84, -10.958), 0.69)
	for i in 7:
		m.folha(4, Vector3(-17.84, 1.32+i*0.135, -10.952), 0.08, Vector3(0, 0, sin(i*78.1)*5))
	m.quadro(13, Vector3(-7.39, 1.93, -27.947), 0.78)
	m.fechar(fase)
	m = Miudezas.new()
	_registro(m, 2.35, -31.912)
	m.quadro(13, Vector3(3.49, 1.63, -31.963), 0.689)
	for j in 3:
		m.caixa(Vector3(3.5, 0.71-j*0.107, -31.975), Vector3(0.89, 0.042, 0.014), "77352b")
	for x: float in [4.74, 9.81]:
		_defensa(m, x, -31.76, 1.02)
	# Gelo nas juntas verticais e no cotovelo do cano.
	for i in 36:
		var h := 0.046 + (1.0+cos(i*17.12))*0.087
		m.lata(Vector3(1.92+i*0.061, 2.98-h*0.5, -31.71), 0.002, h, "a3bfca", 0.013+sin(i*3.65)*0.01, 0.21, Vector3.ZERO, 6)
	m.fechar(fase)
