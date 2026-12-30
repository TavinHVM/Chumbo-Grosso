class_name Varal
extends Node3D
## Uma peca de roupa pendurada. O pano balanca com o vento e abre caminho quando alguem passa por dentro dele.
## A posicao do no e o meio da corda, e o pano cai pra baixo dela.

const NX := 9
const NY := 10
const LONGE := 26.0

static var _shader: Shader
var larg := 1.0
var alto := 1.0
var cor := Color.WHITE
var desenho := 0
var _p := PackedVector3Array()
var _a := PackedVector3Array()
var _uv := PackedVector2Array()
var _ordem := PackedInt32Array()
var _malha := ArrayMesh.new()
var _t := randf() * 50.0
var _q := randi() % 3
var _agito := 0.0
var _vento := FastNoiseLite.new()

func _ready() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_vento.frequency = 0.22
	_vento.seed = randi()
	for y in NY:
		for x in NX:
			var u := x / float(NX - 1)
			var v := y / float(NY - 1)
			# a corda cede um pouco no meio, e o pano ja nasce com barriga
			_p.append(Vector3((u - 0.5) * larg, -v * alto - 0.03 * sin(u * PI), 0.03 * sin(u * 9.0) * v))
			_uv.append(Vector2(u, v))
	_a = _p.duplicate()
	for y in NY - 1:
		for x in NX - 1:
			var i := y * NX + x
			_ordem.append_array([i, i + 1, i + NX, i + 1, i + NX + 1, i + NX])
	if _shader == null:
		_shader = load("res://shaders/pano.gdshader")
	var m := ShaderMaterial.new()
	m.shader = _shader
	m.set_shader_parameter("tinta", cor)
	m.set_shader_parameter("desenho", desenho)
	m.set_shader_parameter("mancha", load("res://assets/texturas/mancha.jpg"))
	var mi := MeshInstance3D.new()
	mi.mesh = _malha
	mi.material_override = m
	mi.custom_aabb = AABB(Vector3(-larg, -alto * 1.1, -alto), Vector3(larg * 2.0, alto * 1.6, alto * 2.0))
	add_child(mi)
	for x: float in [-0.42, 0.42]:
		Obra.caixa(self, Vector3(0.016, 0.06, 0.02), Obra.liso(Color("6b5236"), 0.9), Vector3(x * larg, 0.01, 0), Vector3.ZERO, false)
	_desenhar()

func _process(delta: float) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null or cam.global_position.distance_to(global_position) > LONGE:
		return
	_q += 1
	var gente: Array = []
	for n: Node3D in get_tree().get_nodes_in_group("abre_porta") + get_tree().get_nodes_in_group("capangas"):
		var c := n.global_position - global_position
		if absf(c.x) < larg * 0.5 + 0.8 and absf(c.z) < 1.5:
			gente.append(c)
	if not gente.is_empty():
		_agito = 1.5
	_agito = maxf(0.0, _agito - delta)
	# sozinho ele so balanca: um passo a cada tres quadros chega
	if _agito <= 0.0 and _q % 3 != 0:
		_t += delta
		return
	_t += delta
	var d := clampf(delta * (1.0 if _agito > 0.0 else 3.0), 0.0, 0.05)
	for _k in 2:
		_passo(d * 0.5, gente)
	_desenhar()

func _passo(d: float, gente: Array) -> void:
	var sopro := 0.9 * _vento.get_noise_1d(_t) + 0.35 * _vento.get_noise_1d(_t * 3.1 + 40.0)
	var solto := pow(0.985, d * 120.0)
	for i in range(NX, NX * NY):
		var p := _p[i]
		var v := (p - _a[i]) * solto
		_a[i] = p
		var onda := sopro + 0.5 * _vento.get_noise_2d(_t * 1.4, p.x * 3.0)
		p += v + Vector3(0.0, -9.0, onda * 3.0 * _uv[i].y) * d * d
		for c: Vector3 in gente:
			# corpo de pe: uma capsula de 36 cm
			var eixo := Vector3(c.x, clampf(p.y, c.y + 0.3, c.y + 1.42), c.z)
			var f := p - eixo
			var l := f.length()
			if l < 0.36:
				p = eixo + (f / l if l > 0.001 else Vector3.BACK) * 0.36
		_p[i] = p
	var px := larg / (NX - 1)
	var py := alto / (NY - 1)
	for _k in 3:
		for y in range(1, NY):
			for x in NX:
				var i := y * NX + x
				var e := _p[i] - _p[i - NX]
				var l := e.length()
				if l > py:
					e *= 1.0 - py / l
					if y == 1:
						_p[i] -= e
					else:
						_p[i] -= e * 0.5
						_p[i - NX] += e * 0.5
				if x > 0:
					e = _p[i] - _p[i - 1]
					l = e.length()
					if l > 0.0001 and (l > px or l < px * 0.72):
						e *= 0.5 * (1.0 - (px if l > px else px * 0.72) / l)
						_p[i] -= e
						_p[i - 1] += e

func _desenhar() -> void:
	var n := PackedVector3Array()
	n.resize(_p.size())
	for y in NY:
		for x in NX:
			var i := y * NX + x
			var dx := _p[i + (1 if x < NX - 1 else 0)] - _p[i - (1 if x > 0 else 0)]
			var dy := _p[i - (NX if y > 0 else 0)] - _p[i + (NX if y < NY - 1 else 0)]
			n[i] = dx.cross(dy).normalized()
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = _p
	a[Mesh.ARRAY_NORMAL] = n
	a[Mesh.ARRAY_TEX_UV] = _uv
	a[Mesh.ARRAY_INDEX] = _ordem
	_malha.clear_surfaces()
	_malha.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
