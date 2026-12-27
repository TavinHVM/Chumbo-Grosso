extends Node3D
## Bar do Tonho: a sala de teste. Monta o cenario, solta os capangas em ondas e cuida do recomeco.

const ALT := 3.5

var jogador: Jogador
var tela: Tela
var onda := 0
var abates := 0
var _vivos := 0
var _corpos: Array[Capanga] = []
var _ventiladores: Array[Node3D] = []
var _piscantes: Array = []
var _relogio := 0.0
var _regiao: NavigationRegion3D
var _ambiente: Environment

func _ready() -> void:
	Tempo.zerar()
	Balas.limpar()
	Efeitos.limpar()
	_clima()
	_predio()
	_rua()
	_balcao()
	_moveis()
	_luzes()
	_chuva()
	_mapas_alfa()
	_sondas()
	Obra.fundir(self)
	for m in find_children("*", "RigidBody3D", false, false):
		Obra.fundir(m)
	_malha_de_caminho()

	jogador = Jogador.new()
	jogador.position = Vector3(0.6, 0.05, 12.2)
	jogador.guinada = -0.12
	add_child(jogador)
	var espelho := Espelho.new()
	add_child(espelho)
	espelho.ligar(jogador.camera)
	Grafico.preparar(_ambiente, jogador.camera, espelho)
	tela = Tela.new()
	tela.jogador = jogador
	add_child(tela)
	tela.comecar.connect(_comecar)
	tela.de_novo.connect(_recomecar)
	jogador.acertou.connect(tela.acerto)
	jogador.morreu.connect(func() -> void: tela.fim(onda, abates))
	Som.ambiente()
	_aquecer()

## Desenha tudo uma vez por tras da tela preta antes de liberar o menu
func _aquecer() -> void:
	tela.cortina(true)
	var cam := jogador.camera
	# na segunda rodada a placa ja conhece tudo, basta esperar a cena assentar
	var frio := not Efeitos.quente
	for i in 14 if frio else 6:
		await get_tree().process_frame
		if frio and (i == 3 or i == 7):
			var f := -cam.global_basis.z
			Efeitos.aquecer(cam.global_position + f * 2.4 + Vector3.UP * 0.2, f)
			Balas.disparar(cam.global_position + f, cam.global_position + f * 1.2, f, 40.0, 0.0, i == 3)
	Efeitos.limpar()
	Balas.limpar()
	tela.cortina(false)

func _comecar() -> void:
	jogador.ativo = true
	_nova_onda()
	tela.narrar("Duas e meia da manhã, o telefone tocou.\nEra o Tonho, me chamando pra tomar um café.")

func _recomecar() -> void:
	Tempo.zerar()
	get_tree().paused = false
	get_tree().reload_current_scene()

# ------------------------------------------------------------------ ondas

func _nova_onda() -> void:
	onda += 1
	while _corpos.size() > 6:
		(_corpos.pop_front() as Capanga).sumir()
	if onda == 1:
		_por_capanga(Vector3(2.6, 0, 1.6), 2.0, 0)
		_por_capanga(Vector3(5.9, 0, 0.3), -1.7, 1)
		_por_capanga(Vector3(-3.2, 0, -2.5), 0.4, 2)
	else:
		var n := mini(2 + onda, 8)
		var portas := [Vector3(6.0, 0, -8.6), Vector3(5.4, 0, -9.2), Vector3(-14.6, 0, 10.2), Vector3(14.6, 0, 10.2)]
		for i in n:
			var p: Vector3 = portas[i % portas.size()] + Vector3(randf_range(-0.4, 0.4), 0, randf_range(-0.4, 0.4))
			_vivos += 1
			get_tree().create_timer(0.3 + i * 0.7).timeout.connect(func() -> void:
				_vivos -= 1
				_por_capanga(p, 0.0, randi() % 4).acordar())
	tela.onda("ONDA %d" % onda)

func _por_capanga(p: Vector3, giro: float, tipo: int) -> Capanga:
	var c := Capanga.new()
	c.tipo = tipo
	c.jogador = jogador
	c.position = p + Vector3.UP * 0.05
	c.rotation.y = giro
	add_child(c)
	c.caiu.connect(_caiu)
	_vivos += 1
	return c

func _caiu(c: Capanga, texto: String) -> void:
	_vivos -= 1
	abates += 1
	_corpos.append(c)
	tela.bonus(texto)
	if _vivos > 0:
		return
	# ultimo da onda: segura a camera lenta mais um pouco pra ver o tombo
	jogador._lento_ate = maxf(jogador._lento_ate, jogador._relogio + 0.9)
	var falas := [
		"Silêncio. Só a chuva e a geladeira.",
		"Tonho nem saiu de trás do balcão. Passou mais um café.",
		"Eles iam mandar mais gente. Sempre mandam.",
		"O pastel já tinha esfriado. Eu também.",
	]
	await get_tree().create_timer(1.6, false, false, true).timeout
	if jogador.estado == Jogador.Estado.MORTO:
		return
	jogador.cafes = mini(3, jogador.cafes + 1)
	tela.narrar(falas[(onda - 1) % falas.size()], 2.0)
	await get_tree().create_timer(4.0, false, false, true).timeout
	if jogador.estado != Jogador.Estado.MORTO:
		_nova_onda()

# ------------------------------------------------------------------ cenario

func _clima() -> void:
	var e := Environment.new()
	# luz baseada em imagem: um panorama HDR da noite ilumina e reflete em tudo
	var pano := PanoramaSkyMaterial.new()
	pano.panorama = load("res://assets/texturas/noite.hdr")
	var ceu := Sky.new()
	ceu.sky_material = pano
	ceu.radiance_size = Sky.RADIANCE_SIZE_256
	e.sky = ceu
	e.background_mode = Environment.BG_SKY
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	e.ambient_light_color = Color("8fa4cc")
	e.ambient_light_sky_contribution = 0.55
	e.ambient_light_energy = 0.7
	e.ssao_radius = 0.7
	e.ssao_intensity = 2.2
	e.volumetric_fog_density = 0.015
	e.volumetric_fog_albedo = Color("c9d2e0")
	e.volumetric_fog_anisotropy = 0.45
	e.volumetric_fog_length = 26.0
	e.volumetric_fog_ambient_inject = 0.04
	e.volumetric_fog_sky_affect = 0.4
	e.tonemap_mode = Environment.TONE_MAPPER_ACES
	e.tonemap_exposure = 1.45
	e.fog_enabled = true
	e.fog_light_color = Color("141c2c")
	e.fog_density = 0.022
	e.glow_enabled = true
	e.glow_intensity = 0.8
	e.glow_bloom = 0.03
	e.glow_hdr_threshold = 1.0 if Grafico.forte else 0.9
	e.glow_hdr_scale = 2.0
	_ambiente = e
	var w := WorldEnvironment.new()
	w.environment = e
	add_child(w)
	var lua := DirectionalLight3D.new()
	lua.light_color = Color("7f9ed8")
	lua.light_energy = 0.32
	lua.rotation_degrees = Vector3(-58, 24, 0)
	lua.shadow_enabled = true
	lua.directional_shadow_max_distance = 32.0
	lua.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	add_child(lua)

func _predio() -> void:
	var piso := Obra.chao("caquinho", 2.6, Color(0.85, 0.85, 0.85), 0.0, 0.62)
	var az := Obra.textura("azulejo", 1.4, 0.3)
	var rb := Obra.textura("reboco", 3.4, 0.9)
	var teto := Obra.textura("concreto", 4.0, 0.95, Color("6d6860"))
	Obra.bloco(self, Vector3(16.6, 0.4, 12.6), piso, Vector3(0, -0.2, 0), 8.0, Espelho.CAMADA_CHAO)
	Obra.bloco(self, Vector3(16.6, 0.2, 12.6), teto, Vector3(0, ALT + 0.1, 0))

	# paredes: azulejo ate 1,5 m, reboco dali pra cima
	_parede(Vector3(-8.15, 0, 0), Vector3(0.3, ALT, 12.6), az, rb)
	_parede(Vector3(8.15, 0, 0), Vector3(0.3, ALT, 12.6), az, rb)
	_parede(Vector3(-1.5, 0, -6.15), Vector3(13.0, ALT, 0.3), az, rb)
	_parede(Vector3(7.4, 0, -6.15), Vector3(1.2, ALT, 0.3), az, rb)
	Obra.bloco(self, Vector3(1.8, ALT - 2.3, 0.3), rb, Vector3(5.9, (ALT + 2.3) * 0.5, -6.15))
	# corredor dos fundos
	Obra.bloco(self, Vector3(3.6, 0.4, 4.4), piso, Vector3(5.9, -0.2, -8.4), 8.0, Espelho.CAMADA_CHAO)
	Obra.bloco(self, Vector3(3.6, 0.2, 4.4), teto, Vector3(5.9, 2.7, -8.4))
	for x in [4.2, 7.6]:
		Obra.bloco(self, Vector3(0.3, 2.7, 4.2), rb, Vector3(x, 1.35, -8.4))
	Obra.bloco(self, Vector3(3.6, 2.7, 0.3), rb, Vector3(5.9, 1.35, -10.5))
	Obra.texto(self, "BANHEIRO", 0.16, Color("d8cfb4"), Vector3(5.9, 2.42, -5.98))

	# frente: vidraca grande de um lado, porta de aco aberta do outro
	var tij := Obra.textura("tijolo", 2.4, 0.85)
	_parede(Vector3(-7.35, 0, 6.15), Vector3(1.3, 2.7, 0.3), az, rb)
	_parede(Vector3(-0.25, 0, 6.15), Vector3(3.1, 2.7, 0.3), az, rb)
	_parede(Vector3(7.1, 0, 6.15), Vector3(1.8, 2.7, 0.3), az, rb)
	Obra.bloco(self, Vector3(16.6, ALT - 2.7, 0.3), rb, Vector3(0, (ALT + 2.7) * 0.5, 6.15))
	Obra.bloco(self, Vector3(4.9, 0.42, 0.3), az, Vector3(-4.25, 0.21, 6.15))
	Obra.bloco(self, Vector3(16.6, 3.0, 0.3), tij, Vector3(0, ALT + 1.5, 6.16))
	var aco := Obra.liso(Color("5b5f63"), 0.45, 0.6)
	for i in 5:
		Obra.tubo(self, 0.05, 4.7, aco, Vector3(3.75, 2.68 - i * 0.075, 6.02), Vector3(0, 0, 90))
	for i in 2:
		_vidraca(Vector3(-5.43 + i * 2.36, 1.56, 6.15), Vector3(2.3, 2.24, 0.04))
		Obra.caixa(self, Vector3(0.07, 2.28, 0.1), aco, Vector3(-6.62 + i * 2.37, 1.56, 6.15))
	Obra.caixa(self, Vector3(0.07, 2.28, 0.1), aco, Vector3(-1.84, 1.56, 6.15))

	# colunas: boas pra se esconder
	for p in [Vector3(-2.4, 0, 1.9), Vector3(1.9, 0, -0.9)]:
		_parede(p, Vector3(0.55, ALT, 0.55), az, rb)
	# vigas
	var viga := Obra.textura("madeira", 1.6, 0.8, Color(0.55, 0.5, 0.45))
	for z in [-3.0, 0.4, 3.8]:
		Obra.caixa(self, Vector3(16.0, 0.22, 0.2), viga, Vector3(0, ALT - 0.11, z))

func _parede(pos: Vector3, tam: Vector3, baixo: Material, alto: Material) -> void:
	Obra.bloco(self, Vector3(tam.x, 1.5, tam.z), baixo, pos + Vector3.UP * 0.75)
	Obra.bloco(self, Vector3(tam.x, tam.y - 1.5, tam.z), alto, pos + Vector3.UP * (1.5 + (tam.y - 1.5) * 0.5))
	var ex := Vector3(0.05 if tam.x < tam.z else 0.0, 0, 0.05 if tam.z <= tam.x else 0.0)
	if is_equal_approx(tam.x, tam.z):
		ex = Vector3(0.05, 0, 0.05)
	Obra.caixa(self, Vector3(tam.x, 0.06, tam.z) + ex, Obra.liso(Color("23364a"), 0.35), pos + Vector3.UP * 1.5)

func _vidraca(pos: Vector3, tam: Vector3) -> void:
	var v := Quebravel.new()
	v.collision_layer = 1 << 7
	v.cor = Color(0.65, 0.8, 0.85)
	v.cacos = 9
	v.area = tam
	v.position = pos
	add_child(v)
	Obra.colisor(v, tam, Vector3.ZERO)
	Obra.caixa(v, tam, Obra.vidro(Color(0.55, 0.7, 0.75, 0.13)), Vector3.ZERO, Vector3.ZERO, false)
	Obra.texto(v, "SALGADOS\nCALDOS" if pos.x < -4.0 else "SINUCA\nE CERVEJA", 0.34, Color("d8b13c"), Vector3(0, 0.1, 0.03))

func _rua() -> void:
	var asf := Obra.chao("asfalto", 3.0, Color(0.8, 0.84, 0.92), 1.0, 0.95, 0.7)
	var calc := Obra.chao("concreto", 2.2, Color("85878c"), 0.75, 0.6, 0.6)
	var tij := Obra.textura("tijolo", 2.6, 0.7, Color(0.7, 0.7, 0.75))
	var conc := Obra.textura("concreto", 3.2, 0.75, Color("77736c"))
	Obra.bloco(self, Vector3(36, 0.4, 7.2), asf, Vector3(0, -0.2, 12.2), 12.0, Espelho.CAMADA_CHAO)
	Obra.bloco(self, Vector3(36, 0.4, 2.3), calc, Vector3(0, -0.195, 7.45), 12.0, Espelho.CAMADA_CHAO)
	Obra.caixa(self, Vector3(36, 0.03, 0.18), Obra.liso(Color("8f8a78"), 0.5), Vector3(0, 0.005, 8.62)).layers = Espelho.CAMADA_CHAO
	# muro da frente, pichado
	Obra.bloco(self, Vector3(28, 4.6, 0.4), tij, Vector3(0, 2.3, 15.9))
	Obra.caixa(self, Vector3(28, 0.16, 0.6), conc, Vector3(0, 4.68, 15.9))
	Obra.texto(self, "O CERRADO COBRA", 0.62, Color("b9b4a6"), Vector3(-4.6, 1.9, 15.68), Vector3(0, 180, 4), "maquina")
	Obra.texto(self, "COMPRO OURO\n9 9XXX-0171", 0.3, Color("c9a53a"), Vector3(5.2, 2.0, 15.68), Vector3(0, 180, 0))
	Obra.caixa(self, Vector3(2.5, 1.1, 0.02), Obra.liso(Color("1d2a1f"), 0.6), Vector3(5.2, 2.0, 15.69))
	# vizinhos e becos nas pontas
	for l in [-1.0, 1.0]:
		Obra.bloco(self, Vector3(5.6, 6.0, 4.0), conc, Vector3(l * 11.1, 3.0, 4.3))
		Obra.bloco(self, Vector3(3.5, 2.6, 0.12), Obra.liso(Color("4b5257") if l > 0 else Color("5a3a2c"), 0.5, 0.4), Vector3(l * 10.9, 1.3, 6.35))
		for i in 12:
			Obra.caixa(self, Vector3(3.5, 0.03, 0.05), Obra.liso(Color("2a2d30"), 0.6), Vector3(l * 10.9, 0.2 + i * 0.2, 6.43), Vector3.ZERO, false)
		Obra.bloco(self, Vector3(0.4, 4.6, 2.8), conc, Vector3(l * 13.2, 2.3, 7.7))
		Obra.bloco(self, Vector3(0.4, 4.6, 4.4), conc, Vector3(l * 13.2, 2.3, 13.6))
		Obra.bloco(self, Vector3(0.4, 4.6, 4.0), conc, Vector3(l * 16.4, 2.3, 10.2))
		Obra.bloco(self, Vector3(3.4, 4.6, 0.4), conc, Vector3(l * 14.8, 2.3, 8.4))
		Obra.bloco(self, Vector3(3.4, 4.6, 0.4), conc, Vector3(l * 14.8, 2.3, 12.2))
	# poste, fiacao e lixo
	var cinza := Obra.textura("concreto", 1.5, 0.8, Color("8b8780"))
	Obra.tubo(self, 0.16, 7.0, cinza, Vector3(-6.4, 3.5, 8.2), Vector3.ZERO, 0.11)
	var s := StaticBody3D.new()
	s.position = Vector3(-6.4, 1.5, 8.2)
	s.add_to_group("chao_nav")
	add_child(s)
	Obra.colisor(s, Vector3(0.3, 3.0, 0.3), Vector3.ZERO)
	Obra.caixa(self, Vector3(1.9, 0.12, 0.12), cinza, Vector3(-6.4, 6.4, 8.2))
	Obra.caixa(self, Vector3(0.07, 0.07, 1.7), Obra.liso(Color("55585c"), 0.5, 0.5), Vector3(-6.4, 5.5, 8.9), Vector3(-10, 0, 0))
	for i in 4:
		Obra.tubo(self, 0.012, 36, Obra.liso(Color("08080a"), 0.9), Vector3(0, 6.5 - (i % 2) * 0.35, 8.1 + i * 0.16), Vector3(0, 0, 90 + (i - 1.5) * 0.7), -1.0, 4)
	for i in 4:
		var saco := SphereMesh.new()
		saco.radius = 0.32
		saco.height = 0.56
		saco.radial_segments = 9
		saco.rings = 5
		Obra.malha(self, saco, Obra.liso(Color("121316"), 0.25), Vector3(-7.4 + (i % 2) * 0.5, 0.24, 7.0 + i * 0.28), Vector3(i * 23, i * 50, 0))
	# letreiro
	Obra.caixa(self, Vector3(6.4, 1.15, 0.14), Obra.liso(Color("0d0f14"), 0.4), Vector3(0.2, 4.35, 6.42))
	Obra.texto(self, "BAR DO TONHO", 0.98, Color(3.6, 0.42, 0.6) if Grafico.forte else Color(1.0, 0.36, 0.42), Vector3(0.2, 4.33, 6.52), Vector3.ZERO, "bebas", true)
	_halo(Vector3(0.2, 4.35, 6.56), Vector2(8.6, 3.0), Color(1.0, 0.1, 0.18, 0.16 if Grafico.forte else 0.5))
	var neon := OmniLight3D.new()
	neon.light_color = Color("ff3046")
	neon.light_energy = 2.6
	neon.omni_range = 8.5
	neon.position = Vector3(0.2, 4.1, 7.5)
	neon.shadow_enabled = true
	neon.omni_shadow_mode = OmniLight3D.SHADOW_DUAL_PARABOLOID
	neon.light_volumetric_fog_energy = 1.5
	add_child(neon)
	_piscantes.append([neon, 2.6, 0.02])

func _balcao() -> void:
	var az := Obra.textura("azulejo", 1.4, 0.3)
	var mad := Obra.verniz(Obra.textura("madeira", 1.5, 0.8), 0.9, 0.14)
	Obra.bloco(self, Vector3(8.4, 1.02, 0.6), az, Vector3(-2.7, 0.51, -3.7))
	Obra.bloco(self, Vector3(8.7, 0.08, 0.82), mad, Vector3(-2.7, 1.06, -3.66))
	# prateleiras com garrafa
	var cores := [Color("3f6b2c"), Color("7a3f14"), Color("9db3a4"), Color("a8761c"), Color("5a1c1c")]
	for n in 3:
		var y := 1.35 + n * 0.62
		Obra.caixa(self, Vector3(7.4, 0.05, 0.34), mad, Vector3(-3.1, y, -5.8))
		for i in 24:
			if randf() < 0.14:
				continue
			_garrafa(Vector3(-6.6 + i * 0.3 + randf_range(-0.04, 0.04), y + 0.025, -5.8 + randf_range(-0.05, 0.06)), cores.pick_random())
	for i in 7:
		_garrafa(Vector3(-6.4 + i * 1.15 + randf_range(-0.2, 0.2), 1.1, -3.5 + randf_range(-0.15, 0.15)), cores.pick_random())
	_estufa(Vector3(-5.0, 1.1, -3.7))
	# geladeira de cerveja
	var gel := Obra.bloco(self, Vector3(0.95, 2.05, 0.75), Obra.liso(Color("b9bcc0"), 0.4), Vector3(3.0, 1.03, -5.55))
	Obra.caixa(gel, Vector3(0.78, 1.45, 0.02), Obra.liso(Color("a9d4ff"), 0.2, 0.0, 0.8), Vector3(0, -0.08, 0.385), Vector3.ZERO, false)
	Obra.texto(gel, "TAMANDUÁ\nESTUPIDAMENTE GELADA", 0.085, Color("16315a"), Vector3(0, 0.84, 0.39))
	for y in 4:
		for i in 6:
			Obra.tubo(gel, 0.036, 0.24, Obra.liso(Color("3d2207"), 0.3), Vector3(-0.3 + i * 0.12, -0.72 + y * 0.36, 0.41), Vector3.ZERO, 0.02, 7)
	# cardapio e avisos
	Obra.caixa(self, Vector3(2.0, 1.25, 0.04), Obra.liso(Color("1c1f1c"), 0.8), Vector3(1.45, 2.5, -5.97))
	Obra.texto(self, "PASTEL .... 9\nCOXINHA ... 8\nCALDO .... 12\nPF ....... 24", 0.19, Color("ded8c4"), Vector3(1.45, 2.5, -5.94), Vector3.ZERO, "maquina")
	Obra.texto(self, "FIADO SÓ AMANHÃ", 0.34, Color("c4261d"), Vector3(-7.97, 2.4, -1.5), Vector3(0, 90, 2))
	Obra.texto(self, "PROIBIDO BRIGAR\nAQUI DENTRO", 0.26, Color("1d2a3f"), Vector3(7.97, 2.35, 3.4), Vector3(0, -90, -1.5))

func _garrafa(pos: Vector3, cor: Color) -> void:
	var g := Quebravel.new()
	g.cor = cor
	g.position = pos
	add_child(g)
	Obra.malha(g, _forma_garrafa(cor.darkened(0.25)), _vidro_garrafa(), Vector3.ZERO, Vector3.ZERO, false)
	Obra.colisor(g, Vector3(0.09, 0.3, 0.09), Vector3(0, 0.15, 0))

var _garrafas := {}
var _mat_garrafa: StandardMaterial3D

func _vidro_garrafa() -> StandardMaterial3D:
	if _mat_garrafa == null:
		_mat_garrafa = StandardMaterial3D.new()
		_mat_garrafa.vertex_color_use_as_albedo = true
		_mat_garrafa.vertex_color_is_srgb = true
		_mat_garrafa.roughness = 0.25
		Obra.verniz(_mat_garrafa, 1.0, 0.05)
	return _mat_garrafa

## Corpo, gargalo e rotulo numa malha so, com a cor nos vertices
func _forma_garrafa(cor: Color) -> ArrayMesh:
	if _garrafas.has(cor):
		return _garrafas[cor]
	var nova: ArrayMesh = null
	var dados := []
	for p: Array in [[0.042, 0.042, 0.2, 0.1, cor], [0.04, 0.013, 0.1, 0.25, cor], [0.0435, 0.0435, 0.08, 0.1, Color("cfc4a0")]]:
		var c := CylinderMesh.new()
		c.bottom_radius = p[0]
		c.top_radius = p[1]
		c.height = p[2]
		c.radial_segments = 8
		c.rings = 1
		var a := c.get_mesh_arrays()
		var cores := PackedColorArray()
		cores.resize((a[Mesh.ARRAY_VERTEX] as PackedVector3Array).size())
		cores.fill(p[4])
		a[Mesh.ARRAY_COLOR] = cores
		dados.append([a, p[3]])
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for d: Array in dados:
		var t := ArrayMesh.new()
		t.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, d[0])
		st.append_from(t, 0, Transform3D(Basis.IDENTITY, Vector3(0, d[1], 0)))
	nova = st.commit()
	_garrafas[cor] = nova
	return nova

func _estufa(pos: Vector3) -> void:
	var e := Quebravel.new()
	e.cor = Color(0.8, 0.8, 0.7)
	e.cacos = 4
	e.area = Vector3(1.1, 0.4, 0.4)
	e.position = pos + Vector3.UP * 0.25
	add_child(e)
	Obra.colisor(e, Vector3(1.15, 0.46, 0.46), Vector3.ZERO)
	Obra.caixa(e, Vector3(1.15, 0.46, 0.46), Obra.vidro(Color(0.95, 0.85, 0.6, 0.12)), Vector3.ZERO, Vector3.ZERO, false)
	var inox := Obra.liso(Color("9a9da0"), 0.3, 0.8)
	Obra.caixa(self, Vector3(1.2, 0.03, 0.5), inox, pos + Vector3.UP * 0.49)
	Obra.caixa(self, Vector3(1.12, 0.02, 0.42), inox, pos + Vector3.UP * 0.25)
	for x in [-0.58, 0.58]:
		for z in [-0.23, 0.23]:
			Obra.caixa(self, Vector3(0.02, 0.48, 0.02), inox, pos + Vector3(x, 0.25, z))
	var massa := Obra.liso(Color("b8752a"), 0.75)
	for i in 14:
		var b := pos + Vector3(-0.45 + (i % 7) * 0.15, 0.06 if i < 7 else 0.31, randf_range(-0.08, 0.1))
		var s := SphereMesh.new()
		s.radius = 0.045
		s.height = 0.085
		s.radial_segments = 8
		s.rings = 5
		Obra.malha(self, s, massa, b)
		Obra.tubo(self, 0.04, 0.07, massa, b + Vector3.UP * 0.045, Vector3.ZERO, 0.004, 8)
	var l := OmniLight3D.new()
	l.light_color = Color("ffb04a")
	l.light_energy = 1.6
	l.omni_range = 3.2
	l.position = pos + Vector3(0, 0.42, 0.1)
	add_child(l)
	e.luz = l

func _movel(pos: Vector3, giro: float, massa: float) -> RigidBody3D:
	var r := RigidBody3D.new()
	r.mass = massa
	r.position = pos
	r.rotation_degrees.y = giro
	r.angular_damp = 1.2
	r.linear_damp = 0.4
	var f := PhysicsMaterial.new()
	f.friction = 0.7
	r.physics_material_override = f
	add_child(r)
	return r

func _mesa(pos: Vector3, giro: float, cor: Color) -> void:
	var m := _movel(pos + Vector3.UP * 0.02, giro, 9.0)
	var lata := Obra.verniz(Obra.liso(cor, 0.5, 0.15), 0.7, 0.2)
	Obra.caixa(m, Vector3(0.72, 0.03, 0.72), lata, Vector3(0, 0.72, 0))
	Obra.caixa(m, Vector3(0.74, 0.05, 0.03), lata, Vector3(0, 0.71, 0.36))
	Obra.caixa(m, Vector3(0.74, 0.05, 0.03), lata, Vector3(0, 0.71, -0.36))
	for x in [-0.32, 0.32]:
		for a in [-24.0, 24.0]:
			Obra.caixa(m, Vector3(0.03, 0.78, 0.03), lata, Vector3(x, 0.35, 0), Vector3(a, 0, 0))
	var logo := Obra.texto(m, "TAMANDUÁ", 0.15, Color("7d1410"), Vector3(0, 0.737, 0), Vector3(-90, 0, 0))
	logo.shaded = true
	Obra.colisor(m, Vector3(0.72, 0.04, 0.72), Vector3(0, 0.72, 0))
	Obra.colisor(m, Vector3(0.62, 0.68, 0.5), Vector3(0, 0.35, 0))

func _cadeira(pos: Vector3, giro: float, cor: Color) -> void:
	var c := _movel(pos + Vector3.UP * 0.02, giro, 4.0)
	var lata := Obra.verniz(Obra.liso(cor, 0.5, 0.15), 0.7, 0.2)
	Obra.caixa(c, Vector3(0.4, 0.025, 0.38), lata, Vector3(0, 0.44, 0))
	Obra.caixa(c, Vector3(0.4, 0.22, 0.02), lata, Vector3(0, 0.76, -0.23), Vector3(-10, 0, 0))
	for x in [-0.19, 0.19]:
		Obra.caixa(c, Vector3(0.025, 0.92, 0.025), lata, Vector3(x, 0.44, -0.08), Vector3(-20, 0, 0))
		Obra.caixa(c, Vector3(0.025, 0.52, 0.025), lata, Vector3(x, 0.22, -0.02), Vector3(32, 0, 0))
	Obra.colisor(c, Vector3(0.4, 0.45, 0.42), Vector3(0, 0.225, 0))
	Obra.colisor(c, Vector3(0.4, 0.4, 0.05), Vector3(0, 0.67, -0.22))

func _moveis() -> void:
	var am := Color("b8860f")
	var vm := Color("8c1a14")
	for m: Array in [[Vector3(-5.4, 0, 2.9), 12.0, am], [Vector3(-5.2, 0, -0.6), -8.0, vm], [Vector3(-0.6, 0, 3.6), 30.0, am], [Vector3(-9.0, 0, 7.6), 5.0, vm]]:
		var p: Vector3 = m[0]
		if p.x < -8.5:
			p = Vector3(-3.6, 0, 7.6)
		_mesa(p, m[1], m[2])
		_garrafa_solta(p + Vector3(0.12, 0.78, 0.1))
		for i in 3:
			var a: float = m[1] + i * 90.0 + randf_range(-14, 14)
			var d := Vector3(sin(deg_to_rad(a)), 0, cos(deg_to_rad(a)))
			_cadeira(p + d * randf_range(0.62, 0.78), a + 180.0, m[2])
	for i in 4:
		var b := _movel(Vector3(-3.6 + i * 1.35, 0.02, -2.95), 0, 5.0)
		Obra.tubo(b, 0.17, 0.06, Obra.liso(Color("6b1712"), 0.5), Vector3(0, 0.72, 0))
		Obra.tubo(b, 0.025, 0.7, Obra.liso(Color("85888c"), 0.3, 0.8), Vector3(0, 0.36, 0))
		Obra.tubo(b, 0.18, 0.03, Obra.liso(Color("85888c"), 0.3, 0.8), Vector3(0, 0.015, 0))
		Obra.colisor(b, Vector3(0.3, 0.74, 0.3), Vector3(0, 0.37, 0))
	_sinuca(Vector3(4.5, 0, 2.2))
	# engradados
	for e: Array in [[Vector3(-7.4, 0, 4.9), 3], [Vector3(-7.4, 0, 4.4), 2], [Vector3(7.3, 0, -4.6), 4], [Vector3(6.75, 0, -4.9), 2], [Vector3(1.6, 0, 7.0), 2]]:
		for i: int in e[1]:
			_engradado((e[0] as Vector3) + Vector3(randf_range(-0.02, 0.02), 0.155 + i * 0.31, 0), vm if (i + int((e[0] as Vector3).x)) % 2 == 0 else am)

func _garrafa_solta(pos: Vector3) -> void:
	_garrafa(pos - Vector3.UP * 0.02, Color("7a3f14"))

func _engradado(pos: Vector3, cor: Color) -> void:
	var b := Obra.bloco(self, Vector3(0.5, 0.3, 0.38), Obra.liso(cor.darkened(0.15), 0.55), pos)
	for z in [-0.192, 0.192]:
		Obra.caixa(b, Vector3(0.36, 0.07, 0.01), Obra.liso(Color("0b0b0c"), 0.9), Vector3(0, 0.05, z), Vector3.ZERO, false)
	for i in 8:
		Obra.tubo(b, 0.024, 0.09, Obra.liso(Color("4a2608"), 0.2), Vector3(-0.18 + (i % 4) * 0.12, 0.17, -0.08 + (i / 4) * 0.16), Vector3.ZERO, 0.015, 7)

func _sinuca(p: Vector3) -> void:
	var mad := Obra.verniz(Obra.textura("madeira", 1.2, 0.8, Color(0.75, 0.6, 0.55)), 1.0, 0.08)
	Obra.bloco(self, Vector3(1.5, 0.26, 2.7), mad, p + Vector3.UP * 0.7)
	Obra.caixa(self, Vector3(1.24, 0.02, 2.44), Obra.liso(Color("14603a"), 0.95), p + Vector3.UP * 0.832)
	for x in [-0.68, 0.68]:
		Obra.caixa(self, Vector3(0.12, 0.09, 2.7), mad, p + Vector3(x, 0.86, 0))
	for z in [-1.29, 1.29]:
		Obra.caixa(self, Vector3(1.5, 0.09, 0.12), mad, p + Vector3(0, 0.86, z))
	for x in [-0.6, 0.6]:
		for z in [-1.15, 1.15]:
			Obra.bloco(self, Vector3(0.17, 0.6, 0.17), mad, p + Vector3(x, 0.29, z))
			Obra.tubo(self, 0.06, 0.012, Obra.liso(Color("050505"), 1.0), p + Vector3(x * 0.98, 0.842, z * 1.02))
	var cores := [Color("d8d2bd"), Color("a81e16"), Color("c99a1f"), Color("1f3f8a"), Color("5a1f5e"), Color("0e0e10"), Color("b5561a"), Color("125c34"), Color("a81e16")]
	for i in cores.size():
		var s := SphereMesh.new()
		s.radius = 0.028
		s.height = 0.056
		s.radial_segments = 12
		s.rings = 6
		Obra.malha(self, s, Obra.verniz(Obra.liso(cores[i], 0.3), 1.0, 0.03), p + Vector3(randf_range(-0.5, 0.5), 0.87, randf_range(-1.05, 1.05)))
	Obra.tubo(self, 0.014, 1.45, Obra.liso(Color("a8763a"), 0.35), p + Vector3(0.12, 0.9, 0.25), Vector3(86, 28, 0), 0.007, 7)

func _luzes() -> void:
	# fluorescentes: uma boa, uma piscando
	for l: Array in [[Vector3(-4.2, ALT - 0.32, 0.6), 0.0], [Vector3(0.2, ALT - 0.32, -2.2), 0.25]]:
		var p: Vector3 = l[0]
		var q := Quebravel.new()
		q.cor = Color(0.9, 1.0, 0.95)
		q.cacos = 3
		q.area = Vector3(1.2, 0.05, 0.05)
		q.position = p
		add_child(q)
		Obra.colisor(q, Vector3(1.3, 0.1, 0.14), Vector3.ZERO)
		Obra.tubo(q, 0.02, 1.2, Obra.liso(Color("dffff0"), 0.4, 0.0, 4.5), Vector3.ZERO, Vector3(0, 0, 90)).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		Obra.caixa(self, Vector3(1.3, 0.05, 0.14), Obra.liso(Color("c9c8bd"), 0.6), p + Vector3.UP * 0.06, Vector3.ZERO, false)
		var o := OmniLight3D.new()
		o.light_color = Color("cfeedd")
		o.light_energy = 2.5
		o.omni_range = 9.0
		o.omni_attenuation = 1.1
		o.shadow_enabled = true
		o.omni_shadow_mode = OmniLight3D.SHADOW_DUAL_PARABOLOID
		o.shadow_bias = 0.06
		o.light_volumetric_fog_energy = 1.3
		o.light_size = 0.05
		o.position = p + Vector3.DOWN * 0.12
		add_child(o)
		q.luz = o
		if l[1] > 0.0:
			_piscantes.append([o, 2.5, l[1]])
	# ventilador de teto logo embaixo da luz: a sombra das pas roda pelo bar
	for p in [Vector3(-4.2, ALT - 0.75, 0.6)]:
		var v := Node3D.new()
		v.position = p
		v.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		add_child(v)
		Obra.tubo(self, 0.02, 0.5, Obra.liso(Color("55504a"), 0.5, 0.5), p + Vector3(0, 0.4, 0.12))
		Obra.tubo(v, 0.1, 0.12, Obra.liso(Color("55504a"), 0.5, 0.5), Vector3.ZERO)
		for i in 3:
			var braco := Node3D.new()
			braco.rotation_degrees.y = i * 120
			v.add_child(braco)
			Obra.caixa(braco, Vector3(0.15, 0.015, 0.62), Obra.liso(Color("4a3626"), 0.6), Vector3(0, 0, 0.42), Vector3(0, 0, 9))
		_ventiladores.append(v)
	# lustre da sinuca
	var ls := Vector3(4.5, 2.05, 2.2)
	Obra.tubo(self, 0.28, 0.2, Obra.liso(Color("14452c"), 0.4), ls, Vector3.ZERO, 0.07, 16)
	Obra.tubo(self, 0.008, 1.4, Obra.liso(Color("111111"), 0.9), ls + Vector3.UP * 0.75)
	var lamp := Quebravel.new()
	lamp.cor = Color(1, 0.9, 0.7)
	lamp.position = ls + Vector3.DOWN * 0.08
	add_child(lamp)
	Obra.colisor(lamp, Vector3(0.4, 0.2, 0.4), Vector3(0, 0.05, 0))
	var bulbo := SphereMesh.new()
	bulbo.radius = 0.06
	bulbo.height = 0.12
	Obra.malha(lamp, bulbo, Obra.liso(Color("ffdca0"), 0.4, 0.0, 9.0), Vector3.ZERO, Vector3.ZERO, false)
	var sp := SpotLight3D.new()
	sp.light_color = Color("ffc877")
	sp.light_energy = 7.0
	sp.spot_range = 6.5
	sp.spot_angle = 58.0
	sp.spot_attenuation = 0.8
	sp.shadow_enabled = true
	sp.light_volumetric_fog_energy = 1.6
	sp.light_size = 0.04
	sp.rotation_degrees.x = -90
	sp.position = ls + Vector3.DOWN * 0.02
	add_child(sp)
	lamp.luz = sp
	# geladeira, corredor, poste
	_luz(Vector3(3.0, 1.3, -4.6), Color("9ccaff"), 1.5, 4.0)
	_luz(Vector3(5.9, 2.3, -8.6), Color("ff5a30"), 1.6, 6.0)
	var poste := SpotLight3D.new()
	poste.light_color = Color("ffa040")
	poste.light_energy = 9.0
	poste.spot_range = 13.0
	poste.spot_angle = 62.0
	poste.spot_attenuation = 0.7
	poste.shadow_enabled = true
	poste.light_volumetric_fog_energy = 2.2
	poste.light_size = 0.08
	poste.position = Vector3(-6.4, 5.5, 9.7)
	poste.rotation_degrees = Vector3(-82, 200, 0)
	add_child(poste)
	Obra.caixa(self, Vector3(0.3, 0.08, 0.5), Obra.liso(Color("ffb45a"), 0.5, 0.0, 7.0), Vector3(-6.4, 5.58, 9.7), Vector3.ZERO, false)
	_luz(Vector3(9.5, 3.4, 11.0), Color("5f8fe0"), 1.8, 8.0)
	_luz(Vector3(4.0, 1.9, 7.4), Color("ffd9a0"), 0.7, 5.0)
	_luz(Vector3(5.6, 2.9, -2.6), Color("c8dcc8"), 1.5, 6.5)
	_luz(Vector3(5.2, 2.8, 3.6), Color("ffcf96"), 1.1, 5.5)

## Luz borrada em volta de letreiro
func _halo(pos: Vector3, tam: Vector2, cor: Color) -> void:
	var q := QuadMesh.new()
	q.size = tam
	var m := StandardMaterial3D.new()
	m.albedo_texture = load("res://assets/texturas/brilho.png")
	m.albedo_color = cor
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.disable_fog = true
	Obra.malha(self, q, m, pos, Vector3.ZERO, false)

func _luz(pos: Vector3, cor: Color, forca: float, alcance: float) -> void:
	var o := OmniLight3D.new()
	o.position = pos
	o.light_color = cor
	o.light_energy = forca
	o.omni_range = alcance
	add_child(o)

## Grade, samambaia e cartazes: tudo recortado por mapa alfa
func _mapas_alfa() -> void:
	var grade := Obra.recorte("alambrado", 1.0, Color.WHITE, 0.8)
	var cano := Obra.liso(Color("6d7378"), 0.4, 0.8)
	for l in [-1.0, 1.0]:
		var q := QuadMesh.new()
		q.size = Vector2(3.2, 2.4)
		var m := grade.duplicate() as StandardMaterial3D
		m.uv1_scale = Vector3(3.2, 2.4, 1) * 1.6
		Obra.malha(self, q, m, Vector3(l * 14.8, 5.8, 8.4), Vector3.ZERO)
		var r := QuadMesh.new()
		r.size = Vector2(28.0, 1.5)
		if l > 0.0:
			var mr := grade.duplicate() as StandardMaterial3D
			mr.uv1_scale = Vector3(28.0, 1.5, 1) * 1.6
			Obra.malha(self, r, mr, Vector3(0, 5.5, 15.9), Vector3(0, 180, 0))
			for i in 9:
				Obra.tubo(self, 0.025, 1.5, cano, Vector3(-14 + i * 3.5, 5.5, 15.9))
			Obra.tubo(self, 0.025, 28.0, cano, Vector3(0, 6.24, 15.9), Vector3(0, 0, 90))
	# samambaias penduradas: todo boteco tem
	var folha := Obra.recorte("samambaia", 1.0)
	folha.backlight_enabled = true
	folha.backlight = Color(0.12, 0.2, 0.05)
	for p: Vector3 in [Vector3(-6.9, 2.75, 5.2), Vector3(0.6, 2.75, 5.3), Vector3(7.2, 2.7, -0.4)]:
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
	# cartazes de show colados no muro e na parede
	for c: Array in [["BAILE DO\nCERRADO", "SÁBADO 23H", Color("b0903f"), Vector3(-0.6, 1.75, 15.68), 180.0], ["PROCURA-SE", "QUEM PAGUE\nA CONTA", Color("a39a84"), Vector3(0.7, 1.7, 15.68), 180.0], ["TRUCO", "TODA QUINTA\nVALE PASTEL", Color("8a2f22"), Vector3(-7.98, 1.95, 3.7), 90.0]]:
		var no := Node3D.new()
		no.position = c[3]
		no.rotation_degrees = Vector3(0, c[4], randf_range(-3, 3))
		add_child(no)
		Obra.caixa(no, Vector3(0.78, 1.1, 0.006), Obra.textura("grao", 0.9, 0.9, (c[2] as Color).lightened(0.25)), Vector3.ZERO, Vector3.ZERO, false)
		Obra.texto(no, c[0], 0.2, Color("15110e"), Vector3(0, 0.26, 0.006))
		Obra.texto(no, c[1], 0.1, Color("15110e"), Vector3(0, -0.24, 0.006), Vector3.ZERO, "maquina")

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

## Sondas de reflexo: guardam uma foto do lugar em volta, pro metal e o vidro refletirem o bar
func _sondas() -> void:
	for s: Array in [[Vector3(0, 1.7, 0), Vector3(16.4, 3.6, 12.4), true], [Vector3(0, 2.6, 11.0), Vector3(27, 6.0, 9.6), false]]:
		var p := ReflectionProbe.new()
		p.position = s[0]
		p.size = s[1]
		p.box_projection = true
		p.interior = s[2]
		p.enable_shadows = false
		p.max_distance = 30.0
		p.update_mode = ReflectionProbe.UPDATE_ONCE
		if s[2]:
			p.ambient_mode = ReflectionProbe.AMBIENT_COLOR
			p.ambient_color = Color("9fb0a8")
			p.ambient_color_energy = 0.42
		add_child(p)
	if not Grafico.forte:
		# sem nevoa volumetrica: um feixe falso embaixo do lustre e do poste
		for f: Array in [[Vector3(4.5, 1.35, 2.2), 1.25, 1.35, Color("ffc877"), 0.10], [Vector3(-6.4, 2.9, 9.7), 3.0, 5.2, Color("ffa040"), 0.09]]:
			var m := ShaderMaterial.new()
			m.shader = preload("res://shaders/feixe.gdshader")
			m.set_shader_parameter("cor", f[3])
			m.set_shader_parameter("forca", f[4])
			var c := CylinderMesh.new()
			c.bottom_radius = f[1]
			c.top_radius = 0.1
			c.height = f[2]
			c.cap_top = false
			c.cap_bottom = false
			Obra.malha(self, c, m, f[0], Vector3.ZERO, false)

func _chuva() -> void:
	var gota := QuadMesh.new()
	gota.size = Vector2(0.0045, 0.4)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color = Color(0.7, 0.8, 1.0, 0.11)
	m.billboard_mode = BaseMaterial3D.BILLBOARD_FIXED_Y
	gota.material = m
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = Vector3(16, 0.5, 4.6)
	pm.direction = Vector3(0.05, -1, 0)
	pm.spread = 1.0
	pm.initial_velocity_min = 11.0
	pm.initial_velocity_max = 13.0
	var c := GPUParticles3D.new()
	c.draw_pass_1 = gota
	c.process_material = pm
	c.amount = 2600 if Grafico.forte else 1100
	c.lifetime = 0.62
	c.preprocess = 1.0
	c.fixed_fps = 0
	c.interpolate = false
	c.position = Vector3(0, 7.6, 11.2)
	c.visibility_aabb = AABB(Vector3(-17, -9, -6), Vector3(34, 11, 12))
	c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(c)
	var pingo := QuadMesh.new()
	pingo.size = Vector2(0.045, 0.045)
	var mp := StandardMaterial3D.new()
	mp.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mp.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mp.albedo_texture = load("res://assets/texturas/brilho.png")
	mp.albedo_color = Color(0.75, 0.85, 1.0, 0.24)
	mp.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	pingo.material = mp
	var ps := ParticleProcessMaterial.new()
	ps.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	ps.emission_box_extents = Vector3(16, 0.0, 4.6)
	ps.gravity = Vector3(0, -4, 0)
	ps.direction = Vector3.UP
	ps.spread = 40.0
	ps.initial_velocity_min = 0.3
	ps.initial_velocity_max = 0.9
	var s := GPUParticles3D.new()
	s.draw_pass_1 = pingo
	s.process_material = ps
	s.amount = 700 if Grafico.forte else 260
	s.lifetime = 0.22
	s.fixed_fps = 0
	s.interpolate = false
	s.position = Vector3(0, 0.03, 11.2)
	s.visibility_aabb = AABB(Vector3(-17, -1, -6), Vector3(34, 3, 12))
	s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(s)

func _malha_de_caminho() -> void:
	var n := NavigationMesh.new()
	n.geometry_parsed_geometry_type = NavigationMesh.PARSED_GEOMETRY_STATIC_COLLIDERS
	n.geometry_source_geometry_mode = NavigationMesh.SOURCE_GEOMETRY_GROUPS_EXPLICIT
	n.geometry_source_group_name = "chao_nav"
	n.geometry_collision_mask = 1
	n.cell_size = 0.1
	n.cell_height = 0.1
	n.agent_radius = 0.4
	n.agent_height = 1.7
	n.agent_max_climb = 0.2
	n.filter_baking_aabb = AABB(Vector3(-17, -0.5, -11), Vector3(34, 2.6, 27.5))
	NavigationServer3D.map_set_cell_size(get_world_3d().navigation_map, 0.1)
	NavigationServer3D.map_set_cell_height(get_world_3d().navigation_map, 0.1)
	_regiao = NavigationRegion3D.new()
	_regiao.navigation_mesh = n
	add_child(_regiao)
	_regiao.bake_navigation_mesh(false)

func _process(delta: float) -> void:
	_relogio += delta
	for v in _ventiladores:
		v.rotation.y += delta * 4.2
	for p: Array in _piscantes:
		if is_instance_valid(p[0]):
			var falha: float = p[2]
			var l: Light3D = p[0]
			var alvo: float = p[1]
			if sin(_relogio * 2.3) + sin(_relogio * 5.7) > 1.55 - falha and randf() < 0.5:
				alvo *= 0.25
			l.light_energy = lerpf(l.light_energy, alvo, 0.6)
