class_name Bagagem
## Malas de fibra com cantoneiras de lata, correia, fecho e etiqueta de despacho.

static func mala(m: Miudezas, pe: Vector3, angulo: float, tinta: String, grande := false) -> void:
	var anterior := m.eixo
	m.eixo = anterior * Transform3D(Basis(Vector3.UP, deg_to_rad(angulo)), pe)
	var x := 0.356 if grande else 0.283
	var y := 0.46 if grande else 0.384
	var z := 0.128 if grande else 0.105
	m.caixa(Vector3(0, y * 0.5, 0), Vector3(x * 2, y, z * 2), tinta, Vector3.ZERO, 0.54)
	m.caixa(Vector3(0, y * 0.5, 0.035), Vector3(2*x+0.006, y+0.005, 0.012), "372319")
	for lado: float in [-1, 1]:
		var a := lado * x * 0.65
		m.caixa(Vector3(a, y * 0.5, 0), Vector3(0.04, y+0.009, z*2+0.009), "3e271b", Vector3.ZERO, 0.52)
		m.caixa(Vector3(a, y+0.009, 0.035), Vector3(0.057, 0.014, 0.054), "ad8850", Vector3.ZERO, 0.28)
		m.caixa(Vector3(a, y*0.7, z+0.009), Vector3(0.053, 0.064, 0.008), "ad8850")
		m.caixa(Vector3(a, y*0.7, z+0.014), Vector3(0.037, 0.042, 0.006), "3f2216")
		for frente: float in [-1, 1]:
			for altura: float in [0.02, y-0.02]:
				m.caixa(Vector3(lado*(x-0.025), altura, frente*(z-0.021)), Vector3(0.058, 0.047, 0.05), "735134", Vector3.ZERO, 0.34)
		m.lata(Vector3(lado*0.08, y+0.023, 0), 0.009, 0.047, "997343")
	m.lata(Vector3(0, y+0.047, 0), 0.014, 0.175, "302115", -1, 0.54, Vector3(0, 0, 90))
	m.folha(4, Vector3(-0.068, y*0.63, z+0.002), 0.071, Vector3(0, 0, -19))
	m.eixo = anterior

static func estacao(fase: Node3D) -> void:
	var m := Miudezas.new()
	m.quadro(11, Vector3(-1.84, 1.83, 0.428), 0.82)
	m.quadro(14, Vector3(5.54, 1.87, 0.428), 0.74)
	m.folha(3, Vector3(-5.56, 1.78, 0.408), 0.52, Vector3(0, 0, 3.5))
	m.folha(6, Vector3(-5.07, 1.62, 0.409), 0.32, Vector3(0, 0, -4))
	for x: float in [-3.6, 3.6]:
		for z: float in [-3.0, -8.2]:
			for y: float in [0.5, 0.58, 2.94]:
				m.lata(Vector3(x, y, z), 0.311, 0.032 if y < 2 else 0.08, "755a39", -1, 0.29, Vector3.ZERO, 36)
	m.quadro(11, Vector3(-1.84, 1.94, -10.969), 0.79)
	m.quadro(6, Vector3(5.63, 1.95, -10.969), 0.76)
	mala(m, Vector3(-1.59, 0.458, -5.06), 86, "7d3c24")
	mala(m, Vector3(-1.59, 0.458, -5.75), 96, "51422e", true)
	mala(m, Vector3(5.33, 0.452, -5.9), 5, "463024")
	m.folha(2, Vector3(-2.21, 0.464, -5.61), 0.30, Vector3(-90, 76, 0))
	for i in 17:
		m.folha(4, Vector3(-2.2 + cos(i*13.73)*0.84, 0.013+i*0.0002, -4.2-i*0.17), 0.069, Vector3(-90, i*49.5, 0), "c9b795")
	m.fechar(fase)
	m = Miudezas.new()
	for x: float in [-10.2, -1.8, 7.4, 26.6]:
		mala(m, Vector3(x-0.56, 0.455, -12.41), 187, "4e3529", true)
		m.folha(2, Vector3(x+0.29, 0.465, -12.43), 0.31, Vector3(-90, 95, 0))
	m.quadro(11, Vector3(-13.42, 1.9, -11.338), 0.62, Vector3(0, 180, 0))
	m.fechar(fase)

static func hotel(fase: Node3D) -> void:
	var m := Miudezas.new()
	m.quadro(12, Vector3(-8.962, 1.90, -6.82), 0.74, Vector3(0, 90, 0))
	mala(m, Vector3(-6.24, 0.012, -5.52), 64, "73311c", true)
	mala(m, Vector3(-6.32, 0.01, -4.83), 96, "48382d")
	# Cavalete de balcão e bloco de diárias.
	m.caixa(Vector3(-6.9, 1.112, -4.79), Vector3(0.17, 0.024, 0.232), "604027")
	m.caixa(Vector3(-6.9, 1.258, -4.79), Vector3(0.20, 0.29, 0.021), "855c36", Vector3(-8, 90, 0))
	m.folha(12, Vector3(-6.883, 1.258, -4.79), 0.18, Vector3(-8, 90, 0))
	for i in 5:
		m.folha(4, Vector3(-6.978, 1.103+i*0.001, -1.67+i*0.012), 0.118, Vector3(-90, 74+i*5, 0))
	m.fechar(fase)
	m = Miudezas.new()
	m.quadro(12, Vector3(0.28, 13.18, -11.166), 0.52, Vector3(0, 0, -2))
	m.quadro(3, Vector3(-8.97, 13.24, -7.84), 0.47, Vector3(0, 180, 0))
	mala(m, Vector3(-5.51, 11.512, -10.96), -8, "5e291d")
	m.folha(2, Vector3(-5.08, 11.521, -10.31), 0.36, Vector3(-90, 58, 0))
	m.fechar(fase)
