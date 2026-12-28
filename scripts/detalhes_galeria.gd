class_name DetalhesGaleria
## Ferragens da galeria. Cada trecho pode sumir por inteiro atras da curva.

static func _luminaria(m: Miudezas, p: Vector3, cor: String) -> void:
	m.lata(p, 0.071, 0.26, cor, -1.0, 0.0)
	for sinal: float in [-1, 1]:
		m.lata(p + Vector3.UP * sinal * 0.135, 0.106, 0.047, "493627", -1, 0.34)
		m.lata(p + Vector3.UP * sinal * 0.074, 0.084, 0.01, "302c21", -1, 0.33)
	for i in 6:
		var a := TAU * i / 6.0
		m.lata(p + Vector3(cos(a), 0.0, sin(a)) * 0.083, 0.005, 0.25, "352b20", -1, 0.32, Vector3.ZERO, 5)

static func _tubo(m: Miudezas, x: float, inicio: float, fim: float, y: float) -> void:
	var deitado := Vector3(90, 0, 0)
	m.lata(Vector3(x, y, (inicio + fim) * 0.5), 0.088, absf(inicio - fim), "81432c", -1.0, 0.51, deitado)
	var z := inicio
	while z > fim:
		m.lata(Vector3(x, y, z), 0.132, 0.10, "524637", -1, 0.29, deitado)
		for i in 6:
			var a := TAU * i / 6.0
			m.lata(Vector3(x + cos(a) * 0.106, y + sin(a) * 0.106, z), 0.013, 0.134, "a39775", -1, 0.26, deitado, 6)
		z -= 4.45

static func montar(fase: Node3D) -> void:
	var m := Miudezas.new()
	_tubo(m, -2.10, -1.5, -27.7, 1.48)
	for z: float in [-7.0, -19.0]:
		m.caixa(Vector3(1.99, 2.04, z), Vector3(0.28, 0.23, 0.20), "37291e")
		_luminaria(m, Vector3(1.79, 2.07, z), "ffba63")
		m.caixa(Vector3(-2.12, 1.02, z - 0.25), Vector3(0.17, 1.83, 0.47), "4b4035")
		for j in 12:
			m.caixa(Vector3(-2.023, 0.26 + j * 0.12, z - 0.25), Vector3(0.012, 0.045, 0.32 if j % 3 == 0 else 0.16), "d3b477")
	_luminaria(m, Vector3(0, 2.77, -13), "b7d8eb")
	m.lata(Vector3(0, 2.99, -13), 0.026, 0.23, "25231e")
	m.quadro(15, Vector3(-2.16, 1.01, -5), 0.50, Vector3(0, 90, 1))
	m.fechar(fase)
	m = Miudezas.new()
	_tubo(m, -3.73, -28.3, -65.75, 1.98)
	for z: float in [-31.0, -46.5, -58.5]:
		m.lata(Vector3(1.4, 3.58, z), 0.027, 0.72, "171716")
		_luminaria(m, Vector3(1.4, 3.14, z), "ff4e2f")
	for z: float in [-38.0, -52.0]:
		m.lata(Vector3(-3, 3.17, z), 0.027, 0.70, "171716")
		_luminaria(m, Vector3(-3, 2.72, z), "bddcf2")
	for z: float in [-33, -38.5, -44, -49.5, -60.5]:
		for y: float in [0.40, 0.58, 2.28]:
			m.caixa(Vector3(0, y, z), Vector3(0.74, 0.094, 0.74), "8a6237" if y < 1 else "3c372d", Vector3.ZERO, 0.35)
		if z == -33 or z == -49.5:
			m.quadro(15 if z == -33 else 10, Vector3(0, 1.42, z + 0.373), 0.496, Vector3(0, 0, 1.4))
	m.fechar(fase)
	m = Miudezas.new()
	for x: float in [-5.6, 5.6]:
		for z: float in [-108, -122]:
			for y: float in [0.05, 0.20, 1.26]:
				m.lata(Vector3(x, y, z), 1.14 if y < 1 else 1.278, 0.084, "665543", -1, 0.28, Vector3.ZERO, 32)
			for i in 24:
				var a := TAU * i / 24.0
				m.lata(Vector3(x + cos(a) * 1.262, 1.26, z + sin(a) * 1.262), 0.032, 0.078, "b19867", -1, 0.32, Vector3(90, 90 - rad_to_deg(a), 0), 6)
			m.lata(Vector3(x, 2.12, z), 0.54, 0.11, "42352b", -1, 0.26, Vector3.ZERO, 24)
		# Dois quadros de comando com quatro portas, venezianas e sinaleiros.
		var centro := signf(x) * 6.55
		var lateral := signf(x) * 5.16
		m.caixa(Vector3(lateral, 1.2, -128.96), Vector3(0.34, 2.4, 1.46), "35423d")
		for y: float in [0.25, 1.98, 2.3]:
			m.caixa(Vector3(lateral, y, -128.96), Vector3(0.36, 0.06, 1.50), "635445")
		m.caixa(Vector3(centro, 1.2, -128.02), Vector3(3.12, 2.4, 0.51), "232c2a")
		m.caixa(Vector3(centro, 2.38, -128.02), Vector3(3.18, 0.08, 0.59), "585248")
		for i in 4:
			var coluna := centro + (i - 1.5) * 0.77
			m.caixa(Vector3(coluna, 1.24, -127.75), Vector3(0.745, 2.18, 0.05), "485952", Vector3.ZERO, 0.4)
			for k in 5:
				m.caixa(Vector3(coluna, 0.46 + k * 0.05, -127.71), Vector3(0.48, 0.024, 0.04), "242b26")
			m.caixa(Vector3(coluna + 0.26, 1.18, -127.70), Vector3(0.04, 0.23, 0.045), "c5bda0")
			m.lata(Vector3(coluna - 0.08, 1.86, -127.7), 0.044, 0.035, "b83b20", -1, 0.26, Vector3(90, 0, 0))
			m.lata(Vector3(coluna + 0.08, 1.86, -127.7), 0.044, 0.035, "e0bf61", -1, 0.26, Vector3(90, 0, 0))
		m.quadro(10, Vector3(centro - 0.385, 1.5, -127.68), 0.43)
	m.fechar(fase)
