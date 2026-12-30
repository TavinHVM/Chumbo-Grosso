class_name Objeto
extends RigidBody3D
## Coisa do mundo com modelo de verdade: cadeira, tambor, saco de lixo, garrafa. Cai, rola, faz barulho, quebra e guarda a marca da bala.

enum Modo { SOLTO, PRESO, ENFEITE }

const PASTA := "res://assets/objetos/"
const VIDROS := {"vidro": Color(0.55, 0.62, 0.62, 0.28), "vidro_verde": Color(0.05, 0.16, 0.07, 0.72), "vidro_ambar": Color(0.24, 0.11, 0.02, 0.72), "vinho": Color(0.10, 0.004, 0.012, 0.92), "agua": Color(0.5, 0.55, 0.55, 0.2)}
## material -> [som, volume, tom]
const BATE := {
	"lata": ["porta_bate", -13.0, 1.9], "madeira": ["queda", -9.0, 1.55], "plastico": ["queda", -12.0, 2.1], "vidro": ["capsula", -6.0, 0.55], "papel": ["papel", -9.0, 0.9],
	"pano": ["queda", -13.0, 0.9], "borracha": ["queda", -10.0, 1.15], "bola": ["queda", -9.0, 1.7], "pedra": ["parede", -9.0, 0.8],
}
static var _fichas := {}
static var _mats := {}
static var _malhas := {}

var nome := ""
var modo := Modo.SOLTO
var tinta := Color.WHITE
var _ficha: Dictionary
var _sombra: MeshInstance3D
var _mudo := 0.0
var _tela: MeshInstance3D
var quebrada := false

static func ficha(n: String) -> Dictionary:
	if _fichas.is_empty():
		_fichas = JSON.parse_string(FileAccess.get_file_as_string(PASTA + "objetos.json"))
	return _fichas[n]

static func tamanho(n: String) -> Vector3:
	var t: Array = ficha(n)["tam"]
	return Vector3(t[0], t[1], t[2])

static func _material(m: String, cor: Color) -> Material:
	var k := m + cor.to_html()
	if _mats.has(k):
		return _mats[k]
	var sai: Material
	if VIDROS.has(m):
		var v := StandardMaterial3D.new()
		v.albedo_color = VIDROS[m]
		v.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		v.roughness = 0.07
		v.metallic_specular = 0.8
		sai = v
	else:
		var recorta := m.ends_with("|recorte")
		var t := m.trim_suffix("|recorte")
		var s := ShaderMaterial.new()
		s.shader = load("res://shaders/objeto_folha.gdshader" if recorta else "res://shaders/objeto.gdshader")
		s.set_shader_parameter("cor_tex", load(PASTA + "tex/%s.%s" % [t, "png" if recorta else "jpg"]))
		if ResourceLoader.exists(PASTA + "tex/%s_n.jpg" % t):
			s.set_shader_parameter("normal_tex", load(PASTA + "tex/%s_n.jpg" % t))
		if ResourceLoader.exists(PASTA + "tex/%s_r.jpg" % t):
			s.set_shader_parameter("orm_tex", load(PASTA + "tex/%s_r.jpg" % t))
		s.set_shader_parameter("tinta", cor)
		s.set_shader_parameter("recorte", 0.42 if recorta else 0.0)
		sai = s
	_mats[k] = sai
	return sai

## So o desenho, sem corpo: serve pra pendurar na parede ou por dentro de outra coisa
static func desenho(n: String, cor := Color.WHITE) -> MeshInstance3D:
	if not _malhas.has(n):
		var cena := (load(PASTA + n + ".glb") as PackedScene).instantiate()
		_malhas[n] = (cena.find_child("m", true, false) as MeshInstance3D).mesh
		cena.free()
	var m := MeshInstance3D.new()
	m.mesh = _malhas[n]
	var mats: Array = ficha(n)["mat"]
	for i in m.mesh.get_surface_count():
		m.set_surface_override_material(i, _material(mats[mini(i, mats.size() - 1)], cor))
	var t := tamanho(n)
	m.visibility_range_end = clampf(t.length() * 60.0, 22.0, 120.0)
	m.visibility_range_end_margin = 2.0
	m.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
	if t.length() < 0.22:
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return m

static func novo(n: String, xf: Transform3D, m := Modo.SOLTO, cor := Color.WHITE) -> Objeto:
	var o := Objeto.new()
	o.nome = n
	o.modo = m
	o.tinta = cor
	o.transform = xf
	return o

func _ready() -> void:
	_ficha = ficha(nome)
	add_to_group("objetos")
	add_child(desenho(nome, tinta))
	var kg: float = _ficha["kg"]
	if kg <= 0.0:
		modo = maxi(modo, Modo.PRESO) as Modo
		kg = 60.0
	mass = kg
	if modo == Modo.ENFEITE:
		freeze = true
		collision_layer = 0
		collision_mask = 0
		return
	for c: Array in _ficha["col"]:
		var s := CollisionShape3D.new()
		if c[0] is String:
			if c[0] == "bola":
				var b := SphereShape3D.new()
				b.radius = c[1]
				s.shape = b
				s.position.y = c[1]
			else:
				var y := CylinderShape3D.new()
				y.radius = c[1]
				y.height = c[2]
				s.shape = y
				s.position.y = c[2] * 0.5
		else:
			var x := BoxShape3D.new()
			x.size = Vector3(c[3], c[4], c[5])
			s.shape = x
			s.position = Vector3(c[0], c[1], c[2])
		add_child(s)
	var f := PhysicsMaterial.new()
	f.friction = 0.75
	f.bounce = 0.55 if nome == "bola" else 0.08
	physics_material_override = f
	center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	center_of_mass = Vector3(0, tamanho(nome).y * 0.42, 0)
	linear_damp = 0.25
	angular_damp = 0.9 if nome != "bola" else 0.4
	if modo == Modo.PRESO:
		freeze_mode = RigidBody3D.FREEZE_MODE_STATIC
		freeze = true
	else:
		continuous_cd = tamanho(nome).length() < 0.6
		contact_monitor = true
		max_contacts_reported = 2
		body_entered.connect(_bateu)
		sleeping_state_changed.connect(func() -> void: set_physics_process(not sleeping))
		sleeping = true
	_por_sombra()

## Mancha escura embaixo: a luz assada do chao nao sabe que a coisa esta ali
func _por_sombra() -> void:
	var t := tamanho(nome)
	if maxf(t.x, t.z) < 0.12:
		set_physics_process(false)
		return
	_sombra = MeshInstance3D.new()
	var q := PlaneMesh.new()
	q.size = Vector2(t.x, t.z) * 1.45 + Vector2.ONE * 0.10
	_sombra.mesh = q
	_sombra.material_override = _mat_sombra()
	_sombra.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_sombra.top_level = true
	_sombra.visibility_range_end = 24.0
	add_child(_sombra)
	_assentar_sombra()
	set_physics_process(modo == Modo.SOLTO and not sleeping)

static var _ms: StandardMaterial3D
static func _mat_sombra() -> StandardMaterial3D:
	if _ms == null:
		_ms = StandardMaterial3D.new()
		_ms.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_ms.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_ms.albedo_texture = load("res://assets/texturas/sombra_pe.png")
		_ms.albedo_color = Color(0, 0, 0, 0.78)
		_ms.render_priority = -1
	return _ms

func _assentar_sombra() -> void:
	if _sombra == null or not is_inside_tree():
		return
	var baixo := global_transform * Vector3(0, 0.02, 0)
	var tombado := global_basis.y.normalized().y < 0.75
	_sombra.visible = not tombado
	if not tombado:
		_sombra.global_transform = Transform3D(Basis(Vector3.UP, global_rotation.y), baixo - Vector3.UP * 0.006)

var _quieto := 0
func _physics_process(d: float) -> void:
	_mudo = maxf(0.0, _mudo - d)
	# parado a sombra ja esta no lugar
	_quieto = _quieto + 1 if sleeping or freeze else 0
	if _quieto < 4:
		_assentar_sombra()

func _bateu(_c: Node) -> void:
	var v := linear_velocity.length() + angular_velocity.length() * 0.15
	if v < 0.8 or _mudo > 0.0:
		return
	_mudo = 0.22
	if _ficha["som"] == "vidro" and v > 3.4 and mass < 2.0:
		_quebrar(global_position, linear_velocity.normalized())
		return
	_som(global_position, clampf(linear_to_db(v / 3.0), -16.0, 3.0))

func _som(onde: Vector3, db := 0.0) -> void:
	var b: Array = BATE[_ficha["som"]]
	Som.em(b[0], onde, b[1] + db, b[2] / clampf(pow(mass / 8.0, 0.12), 0.7, 1.4), 0.1)

func _quebrar(pos: Vector3, dir: Vector3) -> void:
	if quebrada:
		return
	quebrada = true
	Efeitos.vidro(pos, dir, VIDROS.get(_ficha["mat"][0], Color(0.4, 0.5, 0.45)))
	queue_free()

func levar_bala(pos: Vector3, dir: Vector3) -> bool:
	var s: String = _ficha["som"]
	if s == "vidro" and mass < 2.0:
		_quebrar(pos, dir)
		return false
	if modo == Modo.SOLTO:
		sleeping = false
		apply_impulse(dir * minf(6.0, 1.2 + mass * 0.35), pos - global_position)
	match s:
		"lata":
			Efeitos.parede(pos, -dir, true, self)
			Som.em("parede", pos, -7.0, 1.7)
		"pano", "papel", "borracha", "bola":
			Efeitos.furo_mole(pos, -dir, self)
			Som.em("carne", pos, -13.0, 1.6)
		"vidro":
			Efeitos.vidro(pos, dir, Color(0.3, 0.33, 0.33))
			Efeitos.faisca(pos, -dir)
			Efeitos.parede(pos, -dir, true, self)
		_:
			Efeitos.parede(pos, -dir, true, self)
			Som.em("parede", pos, -8.0, 1.15)
	return true

## Pancada, chute, esbarrao de quem corre
func empurrar(v: Vector3, onde: Vector3) -> void:
	if modo == Modo.SOLTO:
		sleeping = false
		apply_impulse(v * minf(mass, 14.0), onde - global_position)
