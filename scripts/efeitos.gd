extends Node3D
## Clarao, poeira, faisca, sangue, furo de bala, capsula no chao.

const MAX_MARCAS := 260
const MAX_CAPSULAS := 40

var _marcas: Array[MeshInstance3D] = []
var _capsulas: Array[RigidBody3D] = []
var _mats := {}
var _malha_capsula: CylinderMesh
var _luz: OmniLight3D
var cacos: Cacos

func _ready() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_malha_capsula = CylinderMesh.new()
	_malha_capsula.top_radius = 0.0075
	_malha_capsula.bottom_radius = 0.0085
	_malha_capsula.height = 0.034
	_malha_capsula.radial_segments = 8
	_malha_capsula.rings = 1
	var latao := StandardMaterial3D.new()
	latao.albedo_color = Color(0.85, 0.6, 0.22)
	latao.metallic = 0.7
	latao.roughness = 0.3
	latao.emission_enabled = true
	latao.emission = Color(0.25, 0.15, 0.03)
	_malha_capsula.material = latao
	_luz = OmniLight3D.new()
	_luz.light_color = Color(1.0, 0.72, 0.38)
	_luz.omni_range = 7.0
	_luz.light_volumetric_fog_energy = 2.0
	_luz.light_energy = 0.0
	add_child(_luz)
	cacos = Cacos.new()
	add_child(cacos)

func _process(delta: float) -> void:
	_luz.light_energy = move_toward(_luz.light_energy, 0.0, delta * 60.0)
	# na camera lenta o sangue ganha a mesma marca magenta de quem atira: o chumbo.gdshader pinta os dois de vermelho
	var k := Tempo.intensidade()
	if absf(k - _lento_visto) > 0.01:
		_lento_visto = k
		for m: StandardMaterial3D in _de_sangue:
			m.emission = SANGUE_LUZ.lerp(Color(0.46, 0.0, 0.35), k)
			m.albedo_color = (_de_sangue[m] as Color).lerp(Color(0, 0, 0, (_de_sangue[m] as Color).a), k)

## Sangue de verdade no escuro e quase preto; o vermelho so aparece onde pega luz
const GOTA := Color(1.15, 0.5, 0.5)
const MANCHA := Color(0.62, 0.42, 0.42)
const SANGUE_LUZ := Color(0.115, 0.0025, 0.002)
var _de_sangue := {}            ## material -> cor dele fora da camera lenta
var _lento_visto := 0.0

func _mat(tex: String, cor: Color, soma := false, olha := true) -> StandardMaterial3D:
	var k := "%s%s%s%s" % [tex, cor, soma, olha]
	if not _mats.has(k):
		var m := StandardMaterial3D.new()
		m.albedo_texture = load("res://assets/texturas/%s.png" % tex)
		m.albedo_color = cor
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.vertex_color_use_as_albedo = true
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED if soma else BaseMaterial3D.SHADING_MODE_PER_VERTEX
		if soma:
			m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		if olha:
			m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
			m.billboard_keep_scale = true
		if tex == "sangue":
			m.emission_enabled = true
			m.emission = SANGUE_LUZ
			# fosco: com brilho a poca espelhava o poste e ficava branca, e a mancha na parede parecia lata
			m.roughness = 1.0
			m.metallic_specular = 0.0
			m.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
			_de_sangue[m] = cor
		_mats[k] = m
	return _mats[k]

const POR_FILA := 7

var _filas := {}
var _processos := {}
var _quad := QuadMesh.new()
var _curva_some: CurveTexture
var _curva_cresce: CurveTexture
var _apaga: GradientTexture1D

func _curva(de: float, ate: float) -> CurveTexture:
	var c := Curve.new()
	c.add_point(Vector2(0, de))
	c.add_point(Vector2(1, ate))
	var t := CurveTexture.new()
	t.curve = c
	return t

## Uma rajada de particulas simulada na placa de video
func _jato(pos: Vector3, dir: Vector3, n: int, vida: float, vel: Vector2, tam: Vector2, mat: Material, abertura := 30.0, peso := -4.0, cresce := false, freio := 0.0) -> void:
	if _apaga == null:
		_curva_some = _curva(1.0, 0.0)
		_curva_cresce = _curva(0.35, 1.0)
		var g := Gradient.new()
		g.set_color(0, Color.WHITE)
		g.set_color(1, Color(1, 1, 1, 0))
		_apaga = GradientTexture1D.new()
		_apaga.gradient = g
	var k := [vel, tam, abertura, peso, cresce, freio]
	if not _processos.has(k):
		var m := ParticleProcessMaterial.new()
		m.direction = Vector3.FORWARD
		m.spread = abertura
		m.initial_velocity_min = vel.x
		m.initial_velocity_max = vel.y
		m.damping_min = freio
		m.damping_max = freio
		m.gravity = Vector3(0, peso, 0)
		m.scale_min = tam.x
		m.scale_max = tam.y
		m.scale_curve = _curva_cresce if cresce else _curva_some
		m.angle_min = -180.0
		m.angle_max = 180.0
		m.color_ramp = _apaga
		_processos[k] = m
	# cada tipo de rajada tem uma fila de emissores prontos. Criar no na hora do tiro e o que travava
	var chave := [_processos[k], mat, n, vida]
	if not _filas.has(chave):
		_filas[chave] = {"i": 0, "nos": []}
	var fila: Dictionary = _filas[chave]
	var nos: Array = fila["nos"]
	var p: GPUParticles3D
	if nos.size() < POR_FILA:
		p = GPUParticles3D.new()
		var q := QuadMesh.new()
		q.material = mat
		p.draw_pass_1 = q
		p.process_material = _processos[k]
		p.amount = n
		p.lifetime = vida
		p.one_shot = true
		p.explosiveness = 1.0
		p.fixed_fps = 0
		p.interpolate = false
		p.emitting = false
		p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(p)
		nos.append(p)
	else:
		p = nos[fila["i"]]
		fila["i"] = (int(fila["i"]) + 1) % POR_FILA
	var cima := Vector3.UP if absf(dir.y) < 0.98 else Vector3.RIGHT
	p.global_transform = Transform3D(Basis.looking_at(dir, cima), pos)
	p.visible = true
	p.restart()

## Dispara um de cada efeito na frente da camera, atras da tela de carregamento.
## A placa de video compila tudo ali, e nao no meio do tiroteio.
var quente := false

func aquecer(pos: Vector3, frente: Vector3) -> void:
	quente = true
	for i in POR_FILA:
		clarao(pos, -frente)
		clarao(pos, -frente, 0.85)
		parede(pos, -frente, true)
		sangue(pos, frente, true)
		_jato(pos, frente, 46, 0.85, Vector2(1.5, 7.5), Vector2(0.05, 0.19), _mat("sangue", GOTA), 34.0, -8.5)
		poeira_chao(pos)
		vidro(pos, frente, Color(0.4, 0.6, 0.35), true)
	for i in 6:
		capsula(pos, Vector3.RIGHT)
	_marca(pos, -frente, "sangue", 0.3, MANCHA)

func clarao(pos: Vector3, dir: Vector3, forte := 1.0) -> void:
	_jato(pos + dir * 0.05, dir, 1, 0.045, Vector2.ZERO, Vector2(0.24, 0.36) * forte, _mat("clarao", Color(4.0, 2.7, 1.2), true), 0.0, 0.0)
	_jato(pos + dir * 0.02, dir, 1, 0.06, Vector2.ZERO, Vector2(0.42, 0.5) * forte, _mat("brilho", Color(2.2, 1.2, 0.45, 0.6), true), 0.0, 0.0)
	_jato(pos, dir, 4, 0.7, Vector2(0.5, 1.8), Vector2(0.12, 0.3), _mat("fumaca", Color(0.75, 0.75, 0.8, 0.22)), 14.0, 0.5, true, 2.0)
	_luz.global_position = pos + dir * 0.15
	_luz.light_energy = 3.2 * forte

func faisca(pos: Vector3, normal: Vector3) -> void:
	_jato(pos, normal, 9, 0.35, Vector2(2.0, 6.0), Vector2(0.02, 0.045), _mat("brilho", Color(5.0, 2.8, 0.9), true), 48.0, -9.0)

## dono: porta, caixote, qualquer coisa que se mexe. A marca vai junto
func parede(pos: Vector3, normal: Vector3, mudo := false, dono: Node3D = null) -> void:
	faisca(pos, normal)
	_jato(pos + normal * 0.03, normal, 4, 0.7, Vector2(0.4, 1.6), Vector2(0.12, 0.28), _mat("fumaca", Color(0.62, 0.58, 0.52, 0.34)), 26.0, -0.4, true, 2.6)
	if not mudo:
		cacos.espalhar(pos + normal * 0.03, normal, Color("8f887b"), 4, 0.016, 1.9, 0.5, 0.01)
	_marca(pos, normal, "furo", randf_range(0.09, 0.13), Color.WHITE, dono)
	if not mudo:
		Som.em("parede", pos, -3.0)

## Bala em coisa mole: papelao, saco de lixo, estofado. Sai felpa, nao faisca
func furo_mole(pos: Vector3, normal: Vector3, dono: Node3D = null) -> void:
	_jato(pos + normal * 0.02, normal, 6, 0.8, Vector2(0.4, 1.8), Vector2(0.05, 0.14), _mat("fumaca", Color(0.55, 0.52, 0.47, 0.45)), 34.0, -0.8, true, 2.6)
	_marca(pos, normal, "furo", randf_range(0.05, 0.07), Color.WHITE, dono)

func sangue(pos: Vector3, dir: Vector3, seco := false, forca := 1.0) -> void:
	forca = snappedf(clampf(forca, 0.6, 2.4), 0.2)
	_jato(pos, dir, roundi(24 * forca), 0.6, Vector2(1.2, 5.5), Vector2(0.04, 0.14), _mat("sangue", GOTA), 28.0, -8.0)
	_jato(pos, -dir, roundi(13 * forca), 0.5, Vector2(0.6, 2.6), Vector2(0.03, 0.09), _mat("sangue", GOTA), 42.0, -8.0)
	_jato(pos, -dir, 7, 0.45, Vector2(0.4, 1.5), Vector2(0.16, 0.32), _mat("fumaca", Color(0.24, 0.012, 0.012, 0.7)), 35.0, -1.0, true, 1.6)
	if seco:
		return
	# respinga no que estiver atras
	var q := PhysicsRayQueryParameters3D.create(pos, pos + (dir + Vector3(0, -0.25, 0)).normalized() * 3.0, 1)
	var r := get_world_3d().direct_space_state.intersect_ray(q)
	if not r.is_empty() and r.collider is StaticBody3D and not r.collider.has_method("levar_bala"):
		_marca(r.position, r.normal, "sangue", randf_range(0.35, 0.8) * lerpf(0.8, 1.5, clampf(forca - 0.8, 0.0, 1.0)), MANCHA)

## O tiro que mata: sai mais sangue, e quanto mais forte a arma mais longe ele vai e mais suja a parede
func golfada(pos: Vector3, dir: Vector3, forca := 1.0) -> void:
	forca = snappedf(clampf(forca, 0.6, 3.2), 0.4)
	var gota := _mat("sangue", GOTA)
	_jato(pos, dir, roundi(26 * forca), 0.8, Vector2(1.6, 4.6 + forca * 1.4), Vector2(0.05, 0.13 + forca * 0.02), gota, 26.0, -8.5)
	_jato(pos, (dir * 0.3 + Vector3.UP).normalized(), roundi(12 * forca), 0.75, Vector2(0.8, 2.4 + forca * 0.5), Vector2(0.04, 0.12), gota, 48.0, -9.0)
	var espaco := get_world_3d().direct_space_state
	for i in roundi(3 * forca):
		var d := (dir * 1.5 + Vector3(randf_range(-1, 1), randf_range(-1.0, 0.35), randf_range(-1, 1)) * 0.55).normalized()
		var r := espaco.intersect_ray(PhysicsRayQueryParameters3D.create(pos, pos + d * (2.2 + forca * 0.7), 1))
		if not r.is_empty() and r.collider is StaticBody3D and not r.collider.has_method("levar_bala"):
			_marca(r.position, r.normal, "sangue", randf_range(0.2, 0.5) * lerpf(1.0, 1.7, clampf(forca - 1.0, 0.0, 1.0)), MANCHA)

## Tiro que arranca a cabeca: nuvem, pedaco, respingo em volta e o pescoco esguichando por mais de um segundo
func cabeca(pos: Vector3, dir: Vector3, pescoco: Node3D) -> void:
	var gota := _mat("sangue", GOTA)
	var fina := _mat("fumaca", Color(0.34, 0.010, 0.008, 0.85))
	_jato(pos, dir, 46, 0.85, Vector2(1.5, 7.5), Vector2(0.05, 0.19), gota, 34.0, -8.5)
	_jato(pos, Vector3.UP, 34, 0.9, Vector2(1.0, 4.6), Vector2(0.04, 0.16), gota, 62.0, -9.0)
	_jato(pos, dir, 12, 0.55, Vector2(0.4, 2.4), Vector2(0.28, 0.55), fina, 70.0, -0.8, true, 2.0)
	cacos.espalhar(pos, dir, Color("5a0806"), 11, 0.034, 3.4, 0.9, 0.012)
	Som.em("carne", pos, 3.0, 0.7)
	# respinga em tudo que estiver em volta, mais forte pra onde a bala ia
	var espaco := get_world_3d().direct_space_state
	for i in 16:
		var d := (dir * (1.6 if i < 9 else 0.1) + Vector3(randf_range(-1, 1), randf_range(-1.1, 0.5), randf_range(-1, 1)) * (0.62 if i < 9 else 1.0)).normalized()
		var r := espaco.intersect_ray(PhysicsRayQueryParameters3D.create(pos, pos + d * 3.8, 1))
		if not r.is_empty() and r.collider is StaticBody3D and not r.collider.has_method("levar_bala"):
			_marca(r.position, r.normal, "sangue", randf_range(0.9, 1.5) if i < 2 else randf_range(0.18, 0.7), MANCHA)
	for i in 11:
		await get_tree().create_timer(0.11, false).timeout
		if not is_instance_valid(pescoco) or not pescoco.is_inside_tree():
			return
		var forca := 1.0 - i / 12.0
		var p := pescoco.global_position
		var sobe := (((pescoco.get_parent() as Node3D).global_position.direction_to(p)) + Vector3(randf_range(-0.2, 0.2), 0, randf_range(-0.2, 0.2))).normalized()
		_jato(p, sobe, 12, 0.7, Vector2(1.2, 2.0) if forca < 0.5 else Vector2(2.2, 3.6), Vector2(0.03, 0.10), gota, 13.0, -8.5)
		if i % 2 == 0:
			pingo(p + Vector3(randf_range(-0.4, 0.4), 0.1, randf_range(-0.4, 0.4)))

func poca(pos: Vector3) -> void:
	var q := PhysicsRayQueryParameters3D.create(pos + Vector3.UP * 0.3, pos + Vector3.DOWN * 2.0, 1)
	var r := get_world_3d().direct_space_state.intersect_ray(q)
	if not r.is_empty():
		var m := _marca(r.position, r.normal, "sangue", 1.5, MANCHA)
		var fim := m.scale
		m.scale = fim * 0.15
		m.create_tween().tween_property(m, "scale", fim, 5.0).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)

## Gota que cai de quem esta ferido
func pingo(pos: Vector3) -> void:
	var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(pos, pos + Vector3.DOWN * 2.2, 1))
	if not r.is_empty():
		_marca(r.position, r.normal, "sangue", randf_range(0.07, 0.22), MANCHA)

func vidro(pos: Vector3, dir: Vector3, cor: Color, mudo := false) -> void:
	cacos.espalhar(pos, dir, cor, 15, 0.028)
	if not mudo:
		Som.em("vidro", pos, -4.0)

func poeira_chao(pos: Vector3) -> void:
	_jato(pos + Vector3.UP * 0.08, Vector3.UP, 12, 0.8, Vector2(0.6, 1.9), Vector2(0.25, 0.6), _mat("fumaca", Color(0.6, 0.57, 0.52, 0.3)), 85.0, 0.0, true, 2.5)

func _marca(pos: Vector3, normal: Vector3, tex: String, tam: float, cor: Color, dono: Node3D = null) -> MeshInstance3D:
	var m: MeshInstance3D
	while m == null and _marcas.size() >= MAX_MARCAS:
		var velha: Variant = _marcas.pop_front()      # a que foi embora junto com a porta de outra fase ja nao existe
		if is_instance_valid(velha):
			m = velha
	if m == null:
		m = MeshInstance3D.new()
		m.mesh = _quad
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var pai: Node = dono if dono else self as Node
	if m.get_parent() != pai:
		if m.get_parent():
			m.get_parent().remove_child(m)
		pai.add_child(m)
	m.material_override = _mat(tex, cor, false, false)
	m.visible = true
	var cima := Vector3.UP if absf(normal.y) < 0.9 else Vector3.RIGHT
	var base := Basis.looking_at(-normal, cima).rotated(normal, randf() * TAU)
	m.global_transform = Transform3D(base.scaled_local(Vector3.ONE * tam), pos + normal * randf_range(0.004, 0.009))
	m.reset_physics_interpolation()
	_marcas.append(m)
	return m

const MAX_FERIDAS := 40
var _feridas: Array = []
var _ferida_tex: ImageTexture

## Furo com sangue que se espalha na roupa. Fica preso no osso, entao anda, cai e rola com o corpo
func ferida(preso: Node3D, pos: Vector3, dir: Vector3) -> void:
	while _feridas.size() >= MAX_FERIDAS:
		var velha: Variant = _feridas.pop_front()
		if is_instance_valid(velha):
			(velha as Node).queue_free()
	var n := Decal.new()
	n.texture_albedo = _desenho_da_ferida()
	n.cull_mask = Boneco.CAMADA_GENTE
	n.upper_fade = 0.6
	n.lower_fade = 0.6
	n.albedo_mix = 1.0
	n.distance_fade_enabled = true
	n.distance_fade_begin = 16.0
	n.distance_fade_length = 6.0
	var lado := randf_range(0.20, 0.32)
	n.size = Vector3(0.09, 0.30, 0.09)
	preso.add_child(n)
	var y := -dir.normalized()
	var x := y.cross(Vector3.UP if absf(y.y) < 0.9 else Vector3.RIGHT).normalized()
	n.global_transform = Transform3D(Basis(x, y, x.cross(y)).orthonormalized().rotated(y, randf_range(-0.6, 0.6)), pos + dir * 0.03)
	n.create_tween().tween_property(n, "size", Vector3(lado, 0.30, lado * 1.35), randf_range(2.5, 5.0)).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	_feridas.append(n)

func _desenho_da_ferida() -> ImageTexture:
	if _ferida_tex:
		return _ferida_tex
	var r := FastNoiseLite.new()
	r.seed = 5
	r.frequency = 0.045
	var im := Image.create(128, 128, true, Image.FORMAT_RGBA8)
	for y in 128:
		for x in 128:
			var p := Vector2(x - 63.5, y - 63.5) / 63.5
			var borda := p.length() + r.get_noise_2d(x, y) * 0.42 + maxf(0.0, -p.y) * 0.12
			var a := 1.0 - smoothstep(0.52, 0.86, borda)
			var furo := 1.0 - smoothstep(0.035, 0.085, p.length() + r.get_noise_2d(x * 3, y * 3) * 0.05)
			var cor := Color(0.24, 0.012, 0.010).lerp(Color(0.10, 0.006, 0.006), smoothstep(0.55, 0.0, borda)).lerp(Color(0.012, 0.004, 0.004), furo)
			cor.a = clampf(a * 0.93, 0.0, 1.0)
			im.set_pixel(x, y, cor)
	im.generate_mipmaps()
	_ferida_tex = ImageTexture.create_from_image(im)
	return _ferida_tex

func capsula(pos: Vector3, lado: Vector3) -> void:
	var c: RigidBody3D
	if _capsulas.size() >= MAX_CAPSULAS:
		c = _capsulas.pop_front()
	else:
		c = RigidBody3D.new()
		c.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_ON
		c.collision_layer = 1 << 6
		c.collision_mask = 1
		c.mass = 0.02
		c.contact_monitor = true
		c.max_contacts_reported = 1
		var mi := MeshInstance3D.new()
		mi.mesh = _malha_capsula
		c.add_child(mi)
		var f := CollisionShape3D.new()
		var s := SphereShape3D.new()
		s.radius = 0.013
		f.shape = s
		c.add_child(f)
		c.body_entered.connect(func(_b: Node) -> void:
			if c.get_meta("nova", false):
				c.set_meta("nova", false)
				Som.em("capsula", c.global_position, -10.0))
		add_child(c)
	c.set_meta("nova", true)
	c.global_transform = Transform3D(Basis(Vector3.RIGHT, randf() * TAU), pos)
	c.reset_physics_interpolation()
	c.linear_velocity = lado * randf_range(1.4, 2.4) + Vector3.UP * randf_range(1.6, 2.6)
	c.angular_velocity = Vector3(randf_range(-25, 25), randf_range(-25, 25), randf_range(-25, 25))
	c.sleeping = false
	_capsulas.append(c)

func limpar() -> void:
	for m: Variant in _marcas + _feridas:
		if is_instance_valid(m):
			(m as Node).queue_free()
	_feridas.clear()
	for c in _capsulas:
		c.queue_free()
	_marcas.clear()
	cacos.limpar()
	_capsulas.clear()
	# a fumaca do aquecimento nao pode sobrar na frente da camera
	for fila: Dictionary in _filas.values():
		for p: GPUParticles3D in fila["nos"]:
			p.emitting = false
			p.visible = false
	_luz.light_energy = 0.0
