class_name DetalhesBar
## Bar do Tonho. Papelaria de dezembro, a mesa que deixaram e a ultima rodada.

static func fachada(pai: Node3D) -> void:
	var m := Miudezas.new()
	m.quadro(1, Vector3(0.48, 1.72, 6.34), 0.61, Vector3(0, 0, -1.8))
	m.quadro(5, Vector3(-0.91, 2.31, 6.33), 0.32)
	m.folha(0, Vector3(-1.09, 1.51, 6.308), 0.53, Vector3(0, 0, 4.7))
	m.folha(3, Vector3(-7.19, 1.59, 6.309), 0.62, Vector3(0, 0, -4))
	m.folha(2, Vector3(-7.36, 1.10, 6.314), 0.29, Vector3(0, 0, 7))
	m.quadro(6, Vector3(7.08, 1.96, 6.337), 0.69)
	# Calha, abracadeiras e a emenda que vaza junto do rodape.
	for x: float in [-7.69, 7.64]:
		m.lata(Vector3(x, 1.7, 6.47), 0.061, 3.18, "65503a", -1, 0.30)
		for y: float in [0.26, 0.93, 2.39, 2.96]:
			m.lata(Vector3(x, y, 6.47), 0.075, 0.062, "938975", -1.0, 0.24)
			m.caixa(Vector3(x, y, 6.36), Vector3(0.17, 0.04, 0.15), "433b32")
		m.lata(Vector3(x, 0.129, 6.54), 0.063, 0.24, "53483c", -1, 0.28, Vector3(-53, 0, 0))
	# Papel molhado agarrado a guia e folhas debaixo das arvores.
	var rng := RandomNumberGenerator.new()
	rng.seed = 151294
	for i in 84:
		var x := rng.randf_range(-13.8, 9.3)
		var z := 8.78 + rng.randf() ** 3 * 0.86
		var t := rng.randf_range(0.045, 0.135)
		m.caixa(Vector3(x, 0.006, z), Vector3(t, 0.007, t * 0.43), ["72512c", "523c20", "92824c", "493726"][i % 4], Vector3(0, rng.randf_range(0, 180), 0))
	for p: Vector3 in [Vector3(2.3, 0.009, 8.95), Vector3(-6.5, 0.015, 7.25), Vector3(-1.7, 0.009, 9.62)]:
		m.folha(2, p, 0.278, Vector3(-90, rng.randf_range(0, 180), 0), "998b74")
	m.fechar(pai)

static func salao(pai: Node3D) -> void:
	var m := Miudezas.new()
	m.quadro(0, Vector3(7.958, 2.03, 2.46), 0.61, Vector3(0, -90, -2))
	m.quadro(6, Vector3(-7.958, 2.04, 3.5), 0.62, Vector3(0, 90, 0))
	m.folha(3, Vector3(-7.986, 1.95, -0.48), 0.45, Vector3(0, 90, 4))
	m.quadro(7, Vector3(-2.398, 2.015, 2.21), 0.405, Vector3(0, 6, -3))
	m.quadro(0, Vector3(1.893, 2.036, -0.59), 0.39, Vector3(0, -5, 2))
	# Cordao de comandas, dois prendedores por canto junto da caixa.
	m.caixa(Vector3(-5.85, 1.93, -4.04), Vector3(2.7, 0.009, 0.009), "916040", Vector3(0, 0, -1), 0.27)
	for lado: float in [-1.0, 1.0]:
		m.lata(Vector3(-5.85 + lado * 1.35, 2.66, -4.04), 0.007, 1.52, "332d27")
	for i in [0, 1, 2, 5, 6, 9, 10, 11]:
		var x: float = -7.03 + i * 0.201
		var y := 1.93 - (x + 5.85) * 0.01745
		m.folha(4, Vector3(x, y - 0.084, -4.035), 0.136, Vector3(0, 0, sin(i * 5.3) * 6))
		m.caixa(Vector3(x, y, -4.015), Vector3(0.022, 0.066, 0.02), "af8246")
	# Lata furada de guardanapos, pimenta e conta ainda aberta.
	for x: float in [-4.03, -1.91, 1.48]:
		m.caixa(Vector3(x, 1.141, -3.51), Vector3(0.128, 0.115, 0.078), "a49b82", Vector3.ZERO, 0.25)
		m.caixa(Vector3(x, 1.222, -3.51), Vector3(0.105, 0.059, 0.021), "e4d4b6", Vector3(4, 0, -9))
		m.lata(Vector3(x + 0.135, 1.153, -3.62), 0.033, 0.14, "8e210d", 0.024, 0.42)
		m.lata(Vector3(x + 0.135, 1.244, -3.62), 0.021, 0.048, "c3a760", 0.009)
	m.folha(4, Vector3(-2.47, 1.086, -3.54), 0.146, Vector3(-90, 32, 0))
	m.folha(2, Vector3(-2.09, 1.087, -3.76), 0.26, Vector3(-90, -13, 0))
	# Marcador de pontos da sinuca, com miçangas de duas cores.
	m.caixa(Vector3(7.94, 1.90, 3.57), Vector3(0.08, 0.42, 1.36), "3e2d20")
	for fileira in 2:
		var altura := 1.81 + fileira * 0.18
		m.lata(Vector3(7.85, altura, 3.57), 0.008, 1.25, "908671", -1.0, 0.23, Vector3(90, 0, 0))
		for i in 15:
			var z := 3.02 + i * 0.049 + (0.40 if i > 5 - fileira * 2 else 0.0)
			m.lata(Vector3(7.85, altura, z), 0.048, 0.04, "ac3521" if fileira else "d8bb80", 0.042, 0.48, Vector3(90, 0, 0))
	m.fechar(pai)

static func mesa(pai: Node3D, x: float) -> void:
	var m := Miudezas.new()
	if x < -5.3:
		m.folha(2, Vector3(-0.069, 0.741, 0.029), 0.32, Vector3(-90, -11, 0))
	elif x < -5:
		m.folha(4, Vector3(0.12, 0.741, -0.132), 0.13, Vector3(-90, 32, 0))
	else:
		for i in 8:
			var pos := Vector3(-0.18 + i * 0.052, 0.746, 0.06 * sin(i * 0.8))
			m.eixo = Transform3D(Basis(Vector3.UP, 0.7 * cos(i * 0.8)), pos)
			m.caixa(Vector3.ZERO, Vector3(0.046, 0.012, 0.023), "d9cdb1")
			m.caixa(Vector3(0, 0.0065, 0), Vector3(0.0013, 0.001, 0.023), "221913")
			for lado in 2:
				var valor: int = [2, 4, 3, 0, 1, 3, 2, 4, 1][i + lado]
				for j in valor:
					var d := 0.0 if valor % 2 == 1 and j == valor - 1 else 0.005
					var p := Vector3((lado - 0.5) * 0.023 + d * (1 if j % 2 else -1), 0.007, d * (1 if j in [0, 3] else -1))
					m.lata(p, 0.0019, 0.0013, "20160e", -1, 0.7, Vector3.ZERO, 6)
	m.fechar(pai)
