class_name DetalhesSecretaria
## A papelada que a reparticao nao conseguiu guardar.

static func _pasta(m: Miudezas, p: Vector3, angulo: float, altura: float, capa: String) -> void:
	var giro := Vector3(0, angulo, 0)
	m.caixa(p + Vector3.UP * altura * 0.5, Vector3(0.246, altura, 0.317), "c5b895", giro)
	m.caixa(p + Vector3.UP * (altura + 0.003), Vector3(0.266, 0.005, 0.337), capa, giro)
	m.caixa(p + Vector3.UP * (altura + 0.006), Vector3(0.031, 0.002, 0.339), "695239", giro)

static func _mural(m: Miudezas, p: Vector3, a: float) -> void:
	m.eixo = Transform3D(Basis(Vector3.UP, a), p)
	m.caixa(Vector3.ZERO, Vector3(1.82, 1.18, 0.035), "543520")
	for x: float in [-0.928, 0.928]:
		m.caixa(Vector3(x, 0, 0.015), Vector3(0.055, 1.26, 0.062), "89613d")
	for y: float in [-0.609, 0.609]:
		m.caixa(Vector3(0, y, 0.015), Vector3(1.91, 0.052, 0.062), "926f48")
	for i in 10:
		var x := -0.69 + (i % 5) * 0.341
		var y := (0.26 if i < 5 else -0.27) + 0.046 * sin(i * 13.2)
		var z := 0.021 + 0.001 * i
		m.folha([9, 9, 2, 9, 7, 8, 3, 9, 9, 2][i], Vector3(x, y, z), 0.304, Vector3(0, 0, 7 * cos(i * 3.5)), "e6dcc4" if i % 3 else "faf8f1")
		m.lata(Vector3(x, y + 0.185, z + 0.008), 0.011, 0.012, "8e1916", -1.0, 0.57, Vector3(90, 0, 0), 6)
	m.eixo = Transform3D.IDENTITY

static func montar(fase: Node3D) -> void:
	var m := Miudezas.new()
	_mural(m, Vector3(19.74, 1.6, -5), -PI * 0.5)
	_mural(m, Vector3(8.796, 1.78, -7.85), -PI * 0.5)
	m.quadro(8, Vector3(8.806, 1.79, -2.48), 0.82, Vector3(0, -90, -1))
	m.quadro(8, Vector3(19.783, 1.85, -9.4), 0.84, Vector3(0, -90, 2))
	m.quadro(7, Vector3(9.208, 1.97, -8.53), 0.58, Vector3(0, 90, -2))
	# Trilho e tres filas de fichas penduradas nos guiches.
	for i in 4:
		var x := 10.2 + i * 2.05
		m.caixa(Vector3(x, 1.16, -12.76), Vector3(0.39, 0.049, 0.18), "655447", Vector3.ZERO, 0.24)
		for k in 4:
			m.folha(9, Vector3(x - 0.43 + k * 0.255, 0.68 + 0.036 * sin(i * k), -12.93 + k * 0.001), 0.206, Vector3(0, 0, cos(k * 2.4) * 8))
		if i % 2 == 0:
			_pasta(m, Vector3(x + 0.55, 1.13, -12.905), 7.0, 0.123, "8e3d30")
	# Tracos do expediente: senhas, jornais e pastas nas cadeiras.
	for p: Vector3 in [Vector3(11.83, 0.472, -3.04), Vector3(17.14, 0.472, -5.21), Vector3(12.37, 0.472, -7.40), Vector3(16.23, 0.472, -9.65)]:
		m.folha(2 if p.x < 12 else 9, p, 0.254, Vector3(-90, 15.0 * sin(p.z), 0))
	_pasta(m, Vector3(17.38, 0.468, -3.0), 9.0, 0.16, "62342d")
	_pasta(m, Vector3(17.34, 0.636, -3.01), -11.0, 0.118, "4e6655")
	for i in 47:
		var p := Vector3(14.55 + 0.64 * sin(i * 2.7), 0.008 + 0.001 * (i % 3), -10.64 + 1.42 * cos(i * 1.5))
		m.caixa(p, Vector3(0.091, 0.003, 0.056), "caba91" if i % 4 else "bf7e5b", Vector3(0, i * 70, 0))
	m.fechar(fase)
	m = Miudezas.new()
	_mural(m, Vector3(-4.49, 5.85, -35.76), 0.0)
	_mural(m, Vector3(6.16, 5.85, -35.76), 0.0)
	# Uma via ficou no chao entre as mesas.
	for i in 28:
		var p := Vector3(-15.8 + (i % 7) * 3.2 + sin(i * 3.1) * 0.26, 4.208 + 0.001 * (i % 3), -16 - floorf(i / 7.0) * 5.3 + cos(i * 2.1))
		if i % 3 == 0:
			_pasta(m, p, i * 13.0, 0.093, "80542f")
		else:
			m.folha(9, p, 0.237, Vector3(-90, i * 31.0, 0))
	m.fechar(fase)
