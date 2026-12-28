class_name DetalhesPraca
## Material de trabalho da Celine e bandeirolas da festa de dezembro.

static func _carretel(m: Miudezas, p: Vector3, cor: String, h: float) -> void:
	m.lata(p+Vector3.UP*h*0.5, 0.033, h, cor, 0.023, 0.88)
	m.lata(p+Vector3.UP*0.004, 0.037, 0.008, "ceb481")
	m.lata(p+Vector3.UP*h, 0.027, 0.008, "c8ad7c")
	m.lata(p+Vector3.UP*(h+0.005), 0.01, 0.006, "3c291b")

static func montar(fase: Node3D) -> void:
	var m := Miudezas.new()
	# A luminária fica à esquerda do tampo da máquina.
	m.caixa(Vector3(18.276, 0.751, 72.371), Vector3(0.35, 0.058, 0.44), "5f3721")
	for lado: float in [-1, 1]:
		for fundo: float in [-1, 1]:
			m.caixa(Vector3(18.276+lado*0.133, 0.362, 72.371+fundo*0.182), Vector3(0.032, 0.724, 0.032), "422818")
	m.quadro(7, Vector3(17.68, 1.68, 72.129), 0.37, Vector3(0, 0, -2))
	m.caixa(Vector3(19, 1.61, 72.218), Vector3(1.3, 0.043, 0.23), "694427")
	for a: float in [18.49, 19.51]:
		m.caixa(Vector3(a, 1.512, 72.203), Vector3(0.028, 0.25, 0.028), "39261a", Vector3(46, 0, 0))
	var linhas := ["77292a", "c08c42", "42344a", "d9cb9d", "354e4a", "28241f", "6d282e"]
	for j in 7:
		_carretel(m, Vector3(18.45+j*0.091, 1.632, 72.234+0.033*cos(j)), linhas[j], 0.102+0.032*sin(j*1.8))
	for j in 4:
		m.caixa(Vector3(19.35+0.024*sin(j), 1.661+0.06*j, 72.228), Vector3(0.43, 0.059, 0.202), linhas[j], Vector3(0, cos(j)*3.5, 0))
	_carretel(m, Vector3(19.37, 0.776, 72.56), "872e24", 0.086)
	_carretel(m, Vector3(19.45, 0.776, 72.5), "2f2520", 0.114)
	# Rolos de tecido sob as amostras pregadas na parede.
	for i in 5:
		var h := 0.86+sin(1.29*i)*0.152
		var p := Vector3(15.52+i*0.19, h*0.5, 72.289)
		m.lata(p, 0.094, h, linhas[i], -1, 0.88, Vector3.ZERO, 18)
		m.lata(p+Vector3.UP*h*0.5, 0.034, 0.04, "b78a56")
		m.lata(p+Vector3.UP*(h*0.5+0.021), 0.025, 0.004, "392316")
		m.lata(p, 0.095, 0.046, "bd9b66")
		m.caixa(Vector3(p.x, 1.74+0.04*sin(i*1.1), 72.112), Vector3(0.17, 0.36, 0.008), linhas[i], Vector3(0, 0, sin(i)*5))
		m.lata(Vector3(p.x, 1.884+0.04*sin(i*1.1), 72.122), 0.012, 0.015, "c39d56", -1, 0.25, Vector3(90, 0, 0))
	m.caixa(Vector3(15.91, 1.934, 72.109), Vector3(1.02, 0.18, 0.018), "74492c")
	m.fechar(fase)
	for i in 16:
		var r := 14.0 if i%2 else 30.0
		var a := i*PI/8.0 + (0.0 if i%2 else 0.12) + (0.24 if i%4 == 0 else 0.0)
		m = Miudezas.new()
		m.eixo = Transform3D(Basis(Vector3.UP, PI*0.5-a), Vector3(r*cos(a), 0, r*sin(a)))
		for y: float in [0.68, 0.87, 3.43]:
			m.lata(Vector3(0, y, 0), 0.108 if y < 1 else 0.073, 0.044, "8e6532")
		if i%2 == 0:
			for y: float in [2.05, 3.32]:
				m.lata(Vector3(0.418, y, 0), 0.023, 1.03, "8d6a3b", -1, 0.35, Vector3(0, 0, 90))
			m.caixa(Vector3(0.498, 2.685, 0), Vector3(0.81, 1.27, 0.015), "893129")
			m.folha(14, Vector3(0.498, 2.685, 0.011), 0.794)
			m.folha(14, Vector3(0.498, 2.685, -0.011), 0.794, Vector3(0, 180, 0))
		m.fechar(fase)
