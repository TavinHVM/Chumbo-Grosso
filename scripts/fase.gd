class_name Fase
extends Node3D
## O que toda fase tem em comum: clima, chuva, jogador, tela, inimigos em ondas, recomeco e passagem pra proxima.

## luz que pinta so gente e coisa solta; o cenario ja tem essa luz assada
const SO_GENTE := 0xFFFFF & ~Cenario.CAMADA

static var pular_menu := false      ## recomeco e troca de fase entram direto no jogo
static var marco := 0               ## ate onde o jogador ja chegou nesta fase; quem morre volta daqui
static var sem_fim := false         ## bar em ondas pra sempre, sem historia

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
var _gatilhos: Array = []
var raio_de_andar := 0.4

# ---- cada fase preenche a sua parte ----
func montar() -> void: pass
func nascimento() -> Array: return [Vector3.ZERO, 0.0]
func area_de_andar() -> AABB: return AABB(Vector3(-17, -0.5, -11), Vector3(34, 2.6, 27.5))
func abertura() -> void: pass
func aviso_de_espera() -> String: return "O Tonho está abrindo o bar..."
## De onde a camera olha enquanto o menu esta aberto: [lugar, pra onde olha, abertura da lente]
func camera_do_menu() -> Array: return []
func soltar_onda() -> void: pass
func onda_limpa() -> void: nova_onda()

func _ready() -> void:
	Tempo.zerar()
	Balas.limpar()
	Efeitos.limpar()
	montar()
	_malha_de_caminho(area_de_andar())
	jogador = Jogador.new()
	jogador.position = nascimento()[0]
	jogador.guinada = nascimento()[1]
	add_child(jogador)
	var espelho := Espelho.new()
	add_child(espelho)
	espelho.ligar(jogador.camera)
	Grafico.preparar(_ambiente, jogador.camera, espelho)
	tela = Tela.new()
	tela.jogador = jogador
	tela.espera = aviso_de_espera()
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
	if pular_menu:
		tela._apertou()
	elif not jogador.ativo:
		_enquadrar_menu()

func _enquadrar_menu() -> void:
	var c := camera_do_menu()
	if c.is_empty():
		return
	jogador.set_process(false)
	jogador.camera.global_position = c[0]
	jogador.camera.look_at(c[1])
	jogador.camera.fov = c[2]

func _comecar() -> void:
	jogador.camera.fov = Ajustes.visao
	jogador.set_process(true)
	jogador.guinada = nascimento()[1]
	jogador.ativo = true
	nova_onda()
	abertura()

func _recomecar() -> void:
	Tempo.zerar()
	get_tree().paused = false
	pular_menu = true
	get_tree().reload_current_scene()

# ------------------------------------------------------------------ ondas

# ------------------------------------------------------------------ inimigos

func nova_onda() -> void:
	onda += 1
	while _corpos.size() > 6:
		(_corpos.pop_front() as Capanga).sumir()
	soltar_onda()
	tela.onda("ONDA %d" % onda)

func por_capanga(p: Vector3, giro: float, tipo: int, de_paz := false) -> Capanga:
	var c := Capanga.new()
	c.tipo = tipo
	c.jogador = jogador
	c.de_paz = de_paz
	c.position = p + Vector3.UP * 0.05
	c.rotation.y = giro
	add_child(c)
	c.caiu.connect(_caiu)
	_vivos += 1
	return c

## Chegam um atras do outro, ja procurando briga
func chegando(portas: Array, n: int, tipos := [3, 4, 5, 6, 7, 8, 4]) -> void:
	for i in n:
		var p: Vector3 = portas[i % portas.size()] + Vector3(randf_range(-0.4, 0.4), 0, randf_range(-0.4, 0.4))
		_vivos += 1
		get_tree().create_timer(0.3 + i * 0.7).timeout.connect(func() -> void:
			_vivos -= 1
			por_capanga(p, 0.0, tipos.pick_random()).acordar())

func _caiu(c: Capanga, texto: String) -> void:
	_vivos -= 1
	abates += 1
	_corpos.append(c)
	tela.bonus(texto)
	if _vivos > 0:
		return
	# ultimo da onda: segura a camera lenta mais um pouco pra ver o tombo
	jogador._lento_ate = maxf(jogador._lento_ate, jogador._relogio + 0.9)
	await get_tree().create_timer(1.6, false, false, true).timeout
	if jogador.estado == Jogador.Estado.MORTO:
		return
	jogador.cafes = mini(3, jogador.cafes + 1)
	onda_limpa()

func depois(segundos: float, faz: Callable) -> void:
	await get_tree().create_timer(segundos, false, false, true).timeout
	if is_inside_tree() and jogador.estado != Jogador.Estado.MORTO:
		faz.call()

func ir_para_fase(cena: String) -> void:
	marco = 0
	pular_menu = true
	jogador.ativo = false
	await tela.escurecer(1.2)
	Tempo.zerar()
	if cena.begins_with("quadrinho:"):
		Quadrinho.abrir(get_tree(), cena.trim_prefix("quadrinho:"))
	else:
		get_tree().change_scene_to_file(cena)

## Faz alguma coisa uma vez so, quando o jogador entra na caixa. Com numero, vira ponto de volta.
func gatilho(centro: Vector3, tam: Vector3, faz: Callable, numero := 0) -> void:
	if numero > 0 and numero <= marco:
		return
	_gatilhos.append([AABB(centro - tam * 0.5, tam), faz, numero])

func _physics_process(_d: float) -> void:
	if jogador == null or not jogador.ativo or jogador.estado == Jogador.Estado.MORTO:
		return
	for g: Array in _gatilhos:
		if (g[0] as AABB).has_point(jogador.global_position + Vector3.UP * 0.5):
			_gatilhos.erase(g)
			if g[2] > 0:
				marco = maxi(marco, g[2])
			(g[1] as Callable).call()
			return

# ------------------------------------------------------------------ pecas prontas

## Colisao e luz que o modelador ja deixou anotadas junto com o cenario
func carregar(nome: String) -> void:
	Cenario.montar(self, nome)
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(Cenario.PASTA + nome + ".json"))
	for s: Array in d["solidos"]:
		solido(Vector3(s[3], s[4], s[5]), Vector3(s[0], s[1], s[2]), s[6])
	for c: Array in d["cilindros"]:
		solido_redondo(c[3], c[4], Vector3(c[0], c[1] - c[4] * 0.5, c[2]))
	for l: Dictionary in d["luzes"]:
		_luz_anotada(l)

func _luz_anotada(l: Dictionary) -> void:
	var p := Vector3(l["p"][0], l["p"][1], l["p"][2])
	var cor := Color(l["cor"] as String)
	if not l["viva"]:
		luz(p, cor, l["forca"] * l["gente"], l["alcance"])
		return
	if l.has("tubo"):
		fluorescente(p + Vector3.UP * 0.12, cor, l["forca"], l["alcance"], l.get("falha", 0.0))
		return
	var o: Light3D
	if l.has("alvo"):
		var s := holofote(p, Vector3.ZERO, cor, l["forca"], l["alcance"], l["angulo"], l.get("nevoa", 1.2))
		s.spot_attenuation = l.get("atenua", 0.8)
		var a := Vector3(l["alvo"][0], l["alvo"][1], l["alvo"][2]) - p
		s.basis = Basis.looking_at(a.normalized(), Vector3.UP if absf(a.normalized().y) < 0.98 else Vector3.FORWARD)
		o = s
	else:
		o = luz(p, cor, l["forca"], l["alcance"], false, true)
		(o as OmniLight3D).omni_shadow_mode = OmniLight3D.SHADOW_CUBE
	o.distance_fade_enabled = true
	o.distance_fade_begin = 26.0
	o.distance_fade_length = 6.0
	o.distance_fade_shadow = 20.0
	if l.has("fogo"):
		var f := Fogo.new()
		f.luz = o
		f.tamanho = 1.0 if p.y > 0.9 else 0.16
		f.position = p + Vector3.DOWN * (0.42 if p.y > 0.9 else 0.05)
		add_child(f)
	elif l.get("falha", 0.0) > 0.0:
		piscar(o, l["falha"])

func piso(x0: float, x1: float, z0: float, z1: float, mat: Material) -> void:
	Obra.bloco(self, Vector3(x1 - x0, 0.4, z1 - z0), mat, Vector3((x0 + x1) * 0.5, -0.2, (z0 + z1) * 0.5), 8.0, Espelho.CAMADA_CHAO)

func porta(pos: Vector3, giro: float, trancada := false, peca := "porta_verde") -> Porta:
	var p := Porta.new()
	p.peca = peca
	p.trancada = trancada
	p.position = pos
	p.rotation_degrees.y = giro
	add_child(p)
	return p

func travado(p: Vector3, giro: float, tipo: int, jeito: Travado.Jeito, corpo := "") -> Travado:
	var t := Travado.new()
	t.corpo = corpo
	t.tipo = tipo
	t.jeito = jeito
	t.position = p
	t.rotation_degrees.y = giro
	add_child(t)
	return t

## Garrafa termica: chegou perto, ganhou um cafe
func cafezinho(p: Vector3) -> void:
	var no := Node3D.new()
	no.position = p
	add_child(no)
	Cenario.por_peca(no, "termica", Transform3D.IDENTITY, "estacao_pecas")
	gatilho(Vector3(p.x, 1.0, p.z), Vector3(2.4, 3, 2.4), func() -> void:
		jogador.cafes = mini(3, jogador.cafes + 1)
		Som.tocar("cafe", -6.0)
		tela.bonus("CAFÉ PASSADO AGORA")
		no.queue_free())

## Parede ou movel que so existe pra bater e pra bala parar; o desenho vem do Blender
func solido(tam: Vector3, pos: Vector3, giro := 0.0) -> StaticBody3D:
	var s := StaticBody3D.new()
	s.position = pos
	s.rotation_degrees.y = giro
	s.add_to_group("chao_nav")
	add_child(s)
	Obra.colisor(s, tam, Vector3.ZERO)
	return s

func solido_redondo(raio: float, alt: float, pos: Vector3) -> void:
	var s := StaticBody3D.new()
	s.position = pos + Vector3.UP * alt * 0.5
	s.add_to_group("chao_nav")
	add_child(s)
	var f := CollisionShape3D.new()
	var c := CylinderShape3D.new()
	c.radius = raio
	c.height = alt
	f.shape = c
	s.add_child(f)

func luz(pos: Vector3, cor: Color, forca: float, alcance: float, so_gente := true, sombra := false) -> OmniLight3D:
	var o := OmniLight3D.new()
	o.position = pos
	o.light_color = cor
	o.light_energy = forca
	o.omni_range = alcance
	o.shadow_enabled = sombra
	o.omni_shadow_mode = OmniLight3D.SHADOW_DUAL_PARABOLOID if Grafico.forte else OmniLight3D.SHADOW_CUBE
	if so_gente:
		o.light_cull_mask = SO_GENTE
		o.light_volumetric_fog_energy = 0.0
	add_child(o)
	return o

func holofote(pos: Vector3, giro: Vector3, cor: Color, forca: float, alcance: float, angulo: float, nevoa := 1.6) -> SpotLight3D:
	var s := SpotLight3D.new()
	s.position = pos
	s.rotation_degrees = giro
	s.light_color = cor
	s.light_energy = forca
	s.spot_range = alcance
	s.spot_angle = angulo
	s.spot_attenuation = 0.8
	s.shadow_enabled = true
	s.light_volumetric_fog_energy = nevoa
	s.light_size = 0.06
	add_child(s)
	return s

func sonda(pos: Vector3, tam: Vector3, dentro: bool) -> void:
	var p := ReflectionProbe.new()
	p.position = pos
	p.size = tam
	p.box_projection = true
	p.interior = dentro
	p.enable_shadows = false
	p.max_distance = 30.0
	p.update_mode = ReflectionProbe.UPDATE_ONCE
	p.ambient_mode = ReflectionProbe.AMBIENT_DISABLED
	add_child(p)

func piscar(l: Light3D, falha: float) -> void:
	_piscantes.append([l, l.light_energy, falha])

## Tubo de luz que quebra com tiro e apaga a lampada junto
func fluorescente(pos: Vector3, cor: Color, forca: float, alcance: float, falha := 0.0) -> void:
	var q := Quebravel.new()
	q.cor = Color(0.9, 1.0, 0.95)
	q.cacos = 3
	q.area = Vector3(1.2, 0.05, 0.05)
	q.position = pos
	add_child(q)
	Obra.colisor(q, Vector3(1.3, 0.1, 0.14), Vector3.ZERO)
	Cenario.por_peca(q, "fluorescente")
	var o := luz(pos + Vector3.DOWN * 0.12, cor, forca, alcance, false, true)
	o.omni_attenuation = 1.1
	o.shadow_bias = 0.06
	o.light_volumetric_fog_energy = 1.3
	o.light_size = 0.05
	q.luz = o
	if falha > 0.0:
		piscar(o, falha)

func halo(pos: Vector3, tam: Vector2, cor: Color) -> void:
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

func movel(pos: Vector3, giro: float, massa: float) -> RigidBody3D:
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

## claridade = quanto a luz assada no Blender vale; molhada = z a partir do qual chove
func clima(claridade: float, molhada: float, lua_forte := 0.32, giro_da_cidade := 0.0) -> void:
	RenderingServer.global_shader_parameter_set("claridade", claridade)
	RenderingServer.global_shader_parameter_set("rua_molhada", molhada)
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
	e.volumetric_fog_density = 0.011
	e.volumetric_fog_albedo = Color("c9d2e0")
	e.volumetric_fog_anisotropy = 0.45
	e.volumetric_fog_length = 26.0
	e.volumetric_fog_ambient_inject = 0.04
	e.volumetric_fog_sky_affect = 0.4
	e.tonemap_mode = Environment.TONE_MAPPER_ACES
	e.tonemap_exposure = 2.15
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
	var cupula := Ceu.new()
	cupula.preparar(giro_da_cidade)
	add_child(cupula)
	var lua := DirectionalLight3D.new()
	lua.light_color = Color("7f9ed8")
	lua.light_energy = lua_forte
	lua.rotation_degrees = Vector3(-58, 24, 0)
	lua.shadow_enabled = true
	lua.directional_shadow_max_distance = 32.0
	lua.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	add_child(lua)

func chuva(centro: Vector3, meio: Vector3, gotas := 2600) -> void:
	var gota := QuadMesh.new()
	gota.size = Vector2(0.0045, 0.4)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color = Color(0.7, 0.8, 1.0, 0.11)
	# gota colada na camera virava uma faixa atravessando a tela
	m.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_ALPHA
	m.distance_fade_min_distance = 0.8
	m.distance_fade_max_distance = 3.5
	m.billboard_mode = BaseMaterial3D.BILLBOARD_FIXED_Y
	gota.material = m
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = Vector3(meio.x, 0.5, meio.z)
	pm.direction = Vector3(0.05, -1, 0)
	pm.spread = 1.0
	pm.initial_velocity_min = 11.0
	pm.initial_velocity_max = 13.0
	var c := GPUParticles3D.new()
	c.draw_pass_1 = gota
	c.process_material = pm
	c.amount = gotas if Grafico.forte else gotas / 2
	c.lifetime = 0.62
	c.preprocess = 1.0
	c.fixed_fps = 0
	c.interpolate = false
	c.position = centro + Vector3.UP * 7.6
	c.visibility_aabb = AABB(Vector3(-meio.x - 1, -9, -meio.z - 1), Vector3(meio.x * 2 + 2, 11, meio.z * 2 + 2))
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
	ps.emission_box_extents = Vector3(meio.x, 0.0, meio.z)
	ps.gravity = Vector3(0, -4, 0)
	ps.direction = Vector3.UP
	ps.spread = 40.0
	ps.initial_velocity_min = 0.3
	ps.initial_velocity_max = 0.9
	var s := GPUParticles3D.new()
	s.draw_pass_1 = pingo
	s.process_material = ps
	s.amount = gotas / 4 if Grafico.forte else gotas / 9
	s.lifetime = 0.22
	s.fixed_fps = 0
	s.interpolate = false
	s.position = centro + Vector3.UP * 0.03
	s.visibility_aabb = AABB(Vector3(-meio.x - 1, -1, -meio.z - 1), Vector3(meio.x * 2 + 2, 3, meio.z * 2 + 2))
	s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(s)

func _malha_de_caminho(area: AABB) -> void:
	var n := NavigationMesh.new()
	n.geometry_parsed_geometry_type = NavigationMesh.PARSED_GEOMETRY_STATIC_COLLIDERS
	n.geometry_source_geometry_mode = NavigationMesh.SOURCE_GEOMETRY_GROUPS_EXPLICIT
	n.geometry_source_group_name = "chao_nav"
	n.geometry_collision_mask = 1
	n.cell_size = 0.1
	n.cell_height = 0.1
	n.agent_radius = raio_de_andar
	n.agent_height = 1.7
	n.agent_max_climb = 0.2
	n.filter_baking_aabb = area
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
