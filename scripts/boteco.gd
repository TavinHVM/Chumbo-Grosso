extends Fase
## Fase 1: Bar do Tonho, Setor Central, dezembro de 1994.

const ALT := 3.5
const ULTIMA_ONDA := 4
const FALAS := [
	"Eles iam mandar mais gente. Sempre mandam.",
	"Silêncio. Só a chuva e a geladeira.",
	"Tonho nem saiu de trás do balcão. Passou mais um café.",
	"O pastel já tinha esfriado. Eu também.",
]

func nascimento() -> Array:
	return [Vector3(0.6, 0.05, 12.2), -0.12]

func montar() -> void:
	clima(3.2, 6.33)
	Cenario.montar(self, "bar")
	_chao()
	_solidos()
	_vidros()
	_moveis()
	_luzes()
	_samambaias()
	travado(Vector3(-0.9, 0, -4.75), 8, 0, Travado.Jeito.NORMAL, "tonho",
		"O Tonho era o único que sabia por que me chamou.\nVinte anos de café fiado, pagos do jeito errado.")
	_pensamentos()
	chuva(Vector3(0, 0, 12.0), Vector3(16, 0, 3.9))
	sonda(Vector3(0, 1.7, 0), Vector3(16.4, 3.6, 12.4), true)
	sonda(Vector3(0, 2.6, 11.0), Vector3(27, 6.0, 9.6), false)

func camera_do_menu() -> Array:
	return [Vector3(1.75, 0.72, 14.9), Vector3(-0.75, 2.3, 8.0), 50.0]

func abertura() -> void:
	tela.narrar("Duas e meia da manhã, o telefone tocou.\nEra o Tonho, me chamando pra tomar um café.")

## O que passa na cabeca do Guto enquanto ele anda pelo bar
func _pensamentos() -> void:
	gatilho(Vector3(3.7, 1, 7.2), Vector3(5.4, 3, 1.8), func() -> void:
		if onda == 1 and abates == 0:
			tela.narrar("Vinte anos de bar e o Tonho nunca me ligou.\nVim armado.", 2.4))
	gatilho(Vector3(-2.6, 1, -2.4), Vector3(7.6, 3, 1.4), func() -> void:
		if abates > 0:
			tela.narrar("Três homens e quatro cafés.\nO Tonho já tinha passado o meu. Achei gentil.", 3.0))

func soltar_onda() -> void:
	if onda == 1:
		# Lourival, Tiao e Quirino: ninguem ali veio brigar
		por_capanga(Vector3(2.7, 0, 1.6), 2.0, 0, true)
		por_capanga(Vector3(6.4, 0, 0.6), -1.7, 1, true)
		por_capanga(Vector3(-1.6, 0, -2.45), 0.4, 2, true)
		return
	chegando([Vector3(6.0, 0, -8.0), Vector3(-14.6, 0, 10.2), Vector3(5.4, 0, -8.8), Vector3(14.6, 0, 10.2)], mini(2 + onda, 8))

func onda_limpa() -> void:
	if onda >= ULTIMA_ONDA and not sem_fim:
		_sair_do_bar()
		return
	tela.narrar(FALAS[(onda - 1) % FALAS.size()], 2.0)
	depois(4.0, nova_onda)

## Acabou o bar: o carro do Guto esta na rua e leva pra fase 2
func _sair_do_bar() -> void:
	tela.narrar("No bolso do primeiro que eu derrubei tinha um lacre de chumbo.\nNúmero 4471. Eu mesmo fechei esse lacre, em 1988.", 4.4)
	depois(8.8, func() -> void:
		tela.onda("Ir até o carro, na rua")
		tela.narrar("E um canhoto de carga: ESTAÇÃO, ARMAZÉM 2.\nMeu carro estava do outro lado da rua, na chuva.", 4.0)
		var farol := halo_no(Vector3(4.6, 0.75, 14.55), Color(1.0, 0.85, 0.6, 0.5))
		gatilho(Vector3(4.6, 1, 13.4), Vector3(6.4, 3, 3.4), func() -> void:
			farol.queue_free()
			ir_para_fase("quadrinho:lacre")))

func halo_no(p: Vector3, cor: Color) -> Node3D:
	var n := Node3D.new()
	n.position = p
	add_child(n)
	for z: float in [-0.55, 0.55]:
		var o := OmniLight3D.new()
		o.position = Vector3(-2.4, 0, z)
		o.light_color = cor
		o.light_energy = 2.2
		o.omni_range = 5.0
		n.add_child(o)
	return n

# ------------------------------------------------------------------ chao e colisao

func _chao() -> void:
	var piso := Obra.chao("caquinho", 2.6, Color(0.62, 0.6, 0.6), 0.0, 0.62)
	Obra.bloco(self, Vector3(16.6, 0.4, 12.6), piso, Vector3(0, -0.2, 0), 8.0, Espelho.CAMADA_CHAO)
	Obra.bloco(self, Vector3(3.6, 0.4, 4.4), piso, Vector3(5.9, -0.2, -8.4), 8.0, Espelho.CAMADA_CHAO)
	var asf := Obra.chao("asfalto", 3.0, Color(0.7, 0.72, 0.78), 1.0, 0.95, 0.9)
	var calc := Obra.chao("concreto", 2.2, Color("77787c"), 0.75, 0.6, 0.8)
	Obra.bloco(self, Vector3(36, 0.4, 7.2), asf, Vector3(0, -0.2, 12.2), 12.0, Espelho.CAMADA_CHAO)
	Obra.bloco(self, Vector3(36, 0.4, 2.3), calc, Vector3(0, -0.195, 7.45), 12.0, Espelho.CAMADA_CHAO)

func _solidos() -> void:
	# casca
	solido(Vector3(0.3, ALT, 12.6), Vector3(-8.15, ALT * 0.5, 0))
	solido(Vector3(0.3, ALT, 12.6), Vector3(8.15, ALT * 0.5, 0))
	solido(Vector3(13.0, ALT, 0.3), Vector3(-1.5, ALT * 0.5, -6.15))
	solido(Vector3(1.2, ALT, 0.3), Vector3(7.4, ALT * 0.5, -6.15))
	solido(Vector3(1.8, 1.2, 0.3), Vector3(5.9, 2.9, -6.15))
	solido(Vector3(16.6, 0.2, 12.6), Vector3(0, ALT + 0.1, 0))
	solido(Vector3(1.7, 2.7, 0.3), Vector3(-7.45, 1.35, 6.15))
	solido(Vector3(3.1, 2.7, 0.3), Vector3(-0.25, 1.35, 6.15))
	solido(Vector3(2.1, 2.7, 0.3), Vector3(7.25, 1.35, 6.15))
	solido(Vector3(16.6, 3.5, 0.4), Vector3(0, 4.45, 6.2))
	solido(Vector3(4.9, 0.46, 0.4), Vector3(-4.2, 0.23, 6.15))
	solido(Vector3(15.2, 0.3, 1.7), Vector3(0, 3.18, 7.15))
	# corredor
	for x: float in [4.2, 7.6]:
		solido(Vector3(0.3, 2.7, 4.2), Vector3(x, 1.35, -8.4))
	solido(Vector3(3.6, 2.7, 0.3), Vector3(5.9, 1.35, -10.5))
	solido(Vector3(3.6, 0.2, 4.4), Vector3(5.9, 2.7, -8.4))
	# dentro
	solido_redondo(0.34, ALT, Vector3(-2.4, 0, 1.9))
	solido_redondo(0.34, ALT, Vector3(1.9, 0, -0.9))
	solido(Vector3(8.5, 1.08, 0.72), Vector3(-2.7, 0.54, -3.7))
	solido(Vector3(8.7, 1.05, 0.6), Vector3(-2.7, 0.52, -5.7))
	solido(Vector3(0.96, 2.05, 0.8), Vector3(3.0, 1.03, -5.55))
	solido(Vector3(0.68, 0.93, 1.52), Vector3(7.55, 0.46, -4.2))
	solido(Vector3(0.85, 0.6, 0.45), Vector3(7.2, 0.3, -5.4))
	solido(Vector3(1.56, 0.92, 2.76), Vector3(4.5, 0.46, 2.2))
	solido(Vector3(0.94, 1.9, 0.7), Vector3(7.45, 0.95, 4.9))
	solido(Vector3(0.56, 1.48, 0.86), Vector3(-7.52, 0.74, 1.15))
	solido_redondo(0.19, 0.6, Vector3(-7.5, 0, -5.4))
	for e: Array in [[-7.4, 4.9, 3], [-7.4, 4.42, 2], [6.1, -5.55, 4], [5.35, -9.7, 3], [1.6, 7.0, 2], [-6.95, 3.95, 1]]:
		solido(Vector3(0.52, 0.302 * e[2], 0.42), Vector3(e[0], 0.151 * e[2], e[1]))
	solido(Vector3(0.42, 0.62, 1.0), Vector3(7.08, 0.31, -9.2))
	# rua
	for l: float in [-1.0, 1.0]:
		solido(Vector3(5.6, 6.2, 0.4), Vector3(l * 11.1, 3.1, 6.15))
		solido(Vector3(0.36, 4.6, 2.8), Vector3(l * 13.2, 2.3, 7.7))
		solido(Vector3(0.36, 4.6, 4.4), Vector3(l * 13.2, 2.3, 13.6))
		solido(Vector3(0.36, 4.6, 4.0), Vector3(l * 16.4, 2.3, 10.2))
		solido(Vector3(3.4, 4.6, 0.36), Vector3(l * 14.8, 2.3, 8.4))
		solido(Vector3(3.4, 4.6, 0.36), Vector3(l * 14.8, 2.3, 12.2))
	solido(Vector3(28.4, 3.9, 0.5), Vector3(0, 1.95, 15.88))
	solido_redondo(0.18, 6.0, Vector3(-6.4, 0, 8.3))
	solido_redondo(0.2, 4.0, Vector3(-11.2, 0, 7.95))
	solido(Vector3(4.3, 0.95, 1.68), Vector3(-9.4, 0.48, 14.45), 2.0)
	solido(Vector3(1.9, 0.5, 1.3), Vector3(-9.6, 1.15, 14.45), 2.0)
	solido(Vector3(4.3, 0.95, 1.68), Vector3(4.6, 0.48, 14.55))
	solido(Vector3(1.9, 0.5, 1.3), Vector3(4.8, 1.15, 14.55))
	solido(Vector3(3.6, 1.3, 1.56), Vector3(9.6, 0.65, 14.7))
	solido(Vector3(0.82, 2.1, 0.45), Vector3(8.2, 1.05, 8.24))
	solido(Vector3(1.2, 0.9, 0.7), Vector3(12.1, 0.45, 15.0))
	solido(Vector3(0.9, 0.5, 0.9), Vector3(-7.25, 0.25, 7.25))

# ------------------------------------------------------------------ o que quebra e o que tomba

func _vidros() -> void:
	for i in 2:
		var v := Quebravel.new()
		v.collision_layer = 1 << 7
		v.cor = Color(0.65, 0.8, 0.85)
		v.cacos = 9
		var tam := Vector3(2.34, 2.22, 0.03)
		v.area = tam
		v.position = Vector3(-5.38 + i * 2.36, 1.58, 6.15)
		add_child(v)
		Obra.colisor(v, tam, Vector3.ZERO)
		Obra.caixa(v, tam, Obra.vidro(Color(0.5, 0.58, 0.6, 0.12)), Vector3.ZERO, Vector3.ZERO, false)
		Obra.texto(v, ["Salgados\ne caldos", "Sinuca\ne cerveja"][i], 0.36, Color("cbb98c"), Vector3(0, -0.18, 0.03), Vector3.ZERO, "letrista")
	var e := Quebravel.new()
	e.cor = Color(0.8, 0.8, 0.75)
	e.cacos = 4
	e.area = Vector3(1.1, 0.4, 0.4)
	e.position = Vector3(-5.0, 1.082, -3.7)
	add_child(e)
	Obra.colisor(e, Vector3(1.17, 0.46, 0.46), Vector3(0, 0.27, 0))
	Cenario.por_peca(e, "estufa_vidro")
	var no := Node3D.new()
	no.position = e.position
	add_child(no)
	Cenario.por_peca(no, "estufa")
	e.luz = luz(e.position + Vector3(0, 0.42, 0.1), Color("ffb04a"), 1.2, 2.6, false)

	var g := Garrafas.new()
	add_child(g)
	for n: Array in [[-6.95, -4.55], [-4.35, -1.95], [-1.75, 0.05]]:
		for y: float in [1.345, 1.965, 2.585]:
			var a: float = n[0] + (0.2 if y < 2.5 else 0.42)
			var b: float = n[1] - (0.2 if y < 2.5 else 0.42)
			var x := a
			while x < b:
				if randf() > 0.1 and not (y > 2.5 and x < -5.5):
					var t: String = ["cachaca", "cerveja", "conhaque", "bojuda", "cachaca", "garrafao"].pick_random()
					g.por(t, Vector3(x, y, -5.79 + randf_range(-0.05, 0.05)))
				x += randf_range(0.13, 0.2)
	for p: Vector3 in [Vector3(-6.0, 1.082, -3.62), Vector3(-3.0, 1.082, -3.5), Vector3(-1.5, 1.082, -3.75), Vector3(0.75, 1.082, -3.8), Vector3(-3.15, 1.082, -3.62)]:
		g.por("cerveja", p)
	g.fechar()

func _mesa(pos: Vector3, giro: float, cor: String) -> void:
	var m := movel(pos + Vector3.UP * 0.02, giro, 9.0)
	Cenario.por_peca(m, "mesa_" + cor)
	Obra.colisor(m, Vector3(0.72, 0.04, 0.72), Vector3(0, 0.72, 0))
	Obra.colisor(m, Vector3(0.62, 0.68, 0.5), Vector3(0, 0.35, 0))

func _cadeira(pos: Vector3, giro: float, cor: String) -> void:
	var c := movel(pos + Vector3.UP * 0.02, giro, 4.0)
	Cenario.por_peca(c, "cadeira_" + cor)
	Obra.colisor(c, Vector3(0.4, 0.45, 0.42), Vector3(0, 0.225, 0))
	Obra.colisor(c, Vector3(0.4, 0.4, 0.05), Vector3(0, 0.67, -0.25))

func _moveis() -> void:
	for m: Array in [[Vector3(-5.4, 0, 2.9), 12.0, "a"], [Vector3(-5.2, 0, -0.6), -8.0, "v"], [Vector3(-0.6, 0, 3.6), 30.0, "a"], [Vector3(-3.6, 0, 7.5), 5.0, "v"]]:
		_mesa(m[0], m[1], m[2])
		for i in 3:
			var a: float = m[1] + i * 90.0 + randf_range(-14, 14)
			var d := Vector3(sin(deg_to_rad(a)), 0, cos(deg_to_rad(a)))
			_cadeira(m[0] + d * randf_range(0.62, 0.78), a + 180.0, m[2])
	for i in 4:
		var b := movel(Vector3(-3.6 + i * 1.35, 0.02, -2.85), 0, 5.0)
		Cenario.por_peca(b, "banqueta")
		Obra.colisor(b, Vector3(0.3, 0.76, 0.3), Vector3(0, 0.38, 0))

# ------------------------------------------------------------------ luz

func _luzes() -> void:
	fluorescente(Vector3(-4.2, ALT - 0.335, 0.6), Color("d9e6dc"), 4.4, 10.0)
	fluorescente(Vector3(0.2, ALT - 0.335, -2.2), Color("d9e6dc"), 4.4, 10.0, 0.25)
	# ventilador logo embaixo da luz: a sombra das pas roda pelo bar
	var v := Node3D.new()
	v.position = Vector3(-4.2, ALT - 0.78, 0.6)
	v.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(v)
	Cenario.por_peca(v, "ventilador")
	_ventiladores.append(v)
	# lustre da sinuca
	var lamp := Quebravel.new()
	lamp.cor = Color(1, 0.9, 0.7)
	lamp.position = Vector3(4.5, 1.99, 2.2)
	add_child(lamp)
	Obra.colisor(lamp, Vector3(0.4, 0.2, 0.4), Vector3(0, 0.08, 0))
	var bulbo := SphereMesh.new()
	bulbo.radius = 0.05
	bulbo.height = 0.1
	Obra.malha(lamp, bulbo, Obra.liso(Color("ffdca0"), 0.4, 0.0, 9.0), Vector3.ZERO, Vector3.ZERO, false)
	lamp.luz = holofote(Vector3(4.5, 1.97, 2.2), Vector3(-90, 0, 0), Color("ffd094"), 11.0, 7.0, 62.0)
	# letreiro e poste
	var neon := luz(Vector3(0.1, 4.3, 7.9), Color("ff2a36"), 2.4, 8.5, false, true)
	neon.light_volumetric_fog_energy = 1.5
	piscar(neon, 0.02)
	halo(Vector3(0.1, 4.45, 7.05), Vector2(8.6, 3.4), Color(1.0, 0.1, 0.14, 0.14 if Grafico.forte else 0.45))
	halo(Vector3(-6.4, 5.6, 9.95), Vector2(1.8, 1.8), Color(1.0, 0.7, 0.4, 0.35))
	holofote(Vector3(-6.4, 5.5, 9.95), Vector3(-82, 200, 0), Color("ffb060"), 16.0, 15.0, 68.0, 0.8)
	luz(Vector3(5.9, 2.3, -8.4), Color("ffb060"), 1.6, 4.5, false)
	# luz de apoio, so pra gente nao virar silhueta preta
	luz(Vector3(3.6, 2.7, 7.2), Color("ffd9a0"), 1.0, 5.0)
	luz(Vector3(-4.2, 2.7, 7.2), Color("ffd9a0"), 1.0, 5.0)
	luz(Vector3(5.6, 2.9, -2.6), Color("d5dcd0"), 1.1, 6.5)
	luz(Vector3(9.5, 3.4, 11.0), Color("8fa6cc"), 1.4, 8.0)

func _samambaias() -> void:
	var folha := Obra.recorte("samambaia", 1.0)
	folha.backlight_enabled = true
	folha.backlight = Color(0.12, 0.2, 0.05)
	for p: Vector3 in [Vector3(-6.9, 2.75, 5.2), Vector3(0.2, 2.75, 5.3), Vector3(7.1, 2.7, -0.7)]:
		var vaso := Node3D.new()
		vaso.position = p
		add_child(vaso)
		Obra.tubo(vaso, 0.11, 0.17, Obra.liso(Color("7b3a22"), 0.8), Vector3.ZERO, Vector3.ZERO, 0.15)
		Obra.tubo(vaso, 0.004, 0.72, Obra.liso(Color("222222"), 0.8), Vector3(0, 0.42, 0), Vector3.ZERO, -1.0, 4)
		for i in 15:
			var braco := Node3D.new()
			braco.rotation_degrees = Vector3(0, i * 24.0 * 2.4, 0)
			vaso.add_child(braco)
			_fronde(braco, folha, randf_range(0.5, 0.72), randf_range(0.2, 1.0))

## Uma folha de samambaia que sobe e cai, em cinco dobras
func _fronde(pai: Node3D, mat: Material, tam: float, sobe: float) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 5
	var pts := []
	for i in n + 1:
		var u := i / float(n)
		pts.append(Vector3(0, 0.08 + sobe * 0.35 * sin(u * 2.0) * tam - u * u * 0.75 * tam, u * tam))
	for i in n:
		var a: Vector3 = pts[i]
		var b: Vector3 = pts[i + 1]
		var nn := (b - a).cross(Vector3.RIGHT).normalized()
		var u0 := i / float(n)
		var u1 := (i + 1) / float(n)
		var w := Vector3(tam * 0.24, 0, 0)
		var v := [[a - w, Vector2(0, u0)], [a + w, Vector2(1, u0)], [b + w, Vector2(1, u1)], [b - w, Vector2(0, u1)]]
		for k: int in [0, 1, 2, 0, 2, 3]:
			st.set_normal(nn)
			st.set_uv(v[k][1])
			st.add_vertex(v[k][0])
	Obra.malha(pai, st.commit(), mat, Vector3.ZERO)
