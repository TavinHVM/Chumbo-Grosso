class_name Sobretudo
extends MeshInstance3D
## Aba do casaco. Um pano simples de pontos ligados, preso na cintura, que voa no mergulho.

const COLUNAS := 25            ## igual ao numero de pontos do anel_casaco.json
const LINHAS := 8
const COMPRIMENTO := 0.60
const PERNAS := [["UpperLeg.L", "LowerLeg.L", 0.115], ["UpperLeg.R", "LowerLeg.R", 0.115], ["LowerLeg.L", "Foot.L", 0.085], ["LowerLeg.R", "Foot.R", 0.085]]

var boneco: Boneco
var _presos: PackedVector3Array = []
var _pos: PackedVector3Array = []
var _ant: PackedVector3Array = []
var _osso := -1
var _dt := 0.016
var _malha := ArrayMesh.new()
var _indices := PackedInt32Array()
var _uv := PackedVector2Array()
var _tempo := 0.0
var _quadril := Vector3.ZERO

func vestir(b: Boneco) -> void:
	boneco = b
	top_level = true
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	extra_cull_margin = 2.0
	mesh = _malha
	var m := StandardMaterial3D.new()
	m.albedo_texture = load("res://assets/gente/tex/aba_heroi.jpg")
	m.normal_enabled = true
	m.normal_texture = load("res://assets/gente/tex/aba_heroi_n.jpg")
	m.roughness_texture = load("res://assets/gente/tex/aba_heroi_r.jpg")
	m.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
	m.roughness = 1.0
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	material_override = m
	var sk := b.esqueleto
	_osso = sk.find_bone("Hips")
	var inv := sk.get_bone_global_rest(_osso).affine_inverse()
	# anel medido na barra da jaqueta pelo gerar_personagens.py: a aba nasce exatamente dali
	var anel: Array = JSON.parse_string(FileAccess.get_file_as_string("res://assets/gente/anel_casaco.json"))
	for p: Array in anel:
		_presos.append(inv * Vector3(p[0], p[1], p[2]))
	for l in LINHAS:
		for i in COLUNAS:
			_uv.append(Vector2(i / float(COLUNAS - 1), l / float(LINHAS - 1)))
			if l < LINHAS - 1 and i < COLUNAS - 1:
				var k := l * COLUNAS + i
				_indices.append_array([k, k + 1, k + COLUNAS, k + 1, k + COLUNAS + 1, k + COLUNAS])
	_reiniciar()

func _ancora(i: int) -> Vector3:
	return _base() * (boneco.esqueleto.get_bone_global_pose(_osso) * _presos[i])

func _base() -> Transform3D:
	return boneco.get_global_transform_interpolated()

func _reiniciar() -> void:
	_pos.resize(COLUNAS * LINHAS)
	for l in LINHAS:
		for i in COLUNAS:
			_pos[l * COLUNAS + i] = _ancora(i) + Vector3.DOWN * COMPRIMENTO * l / float(LINHAS - 1)
	_ant = _pos.duplicate()

func _process(delta: float) -> void:
	var dt := clampf(delta, 0.0005, 0.033)
	_tempo += dt
	if _pos[0].distance_to(_ancora(0)) > 1.5:
		_reiniciar()
	var passo := COMPRIMENTO / (LINHAS - 1)
	var razao := clampf(dt / _dt, 0.2, 3.0)
	_dt = dt
	var atrito := pow(0.02, dt)
	# o pano acompanha metade do movimento do corpo, senao vira bandeira na corrida
	var agora := _base() * boneco.esqueleto.get_bone_global_pose(_osso).origin
	var leva := (agora - _quadril) * 0.55
	if leva.length() > 0.5:
		leva = Vector3.ZERO
	_quadril = agora
	for k in range(COLUNAS, _pos.size()):
		var p := _pos[k]
		var vento := Vector3(sin(_tempo * 3.1 + k), 0, cos(_tempo * 2.3 + k * 0.7)) * 0.5
		var vel := ((p - _ant[k]) * razao * atrito).limit_length(5.0 * dt)
		_pos[k] = p + leva + vel + (Vector3.DOWN * 13.0 + vento) * dt * dt
		_ant[k] = p + leva
	for i in COLUNAS:
		_pos[i] = _ancora(i)
		_ant[i] = _pos[i]

	var b := _base()
	var sk := boneco.esqueleto
	# o pano voa, mas nao vira do avesso por cima das costas
	var cima := (b.basis * sk.get_bone_global_pose(_osso).basis.y).normalized()
	for k in range(COLUNAS, _pos.size()):
		var sobe := (_pos[k] - _pos[k % COLUNAS]).dot(cima)
		# em pe levanta ate uns 55 graus; no mergulho pode voar solto
		var teto := -passo * (k / COLUNAS) * lerpf(0.02, 0.57, clampf(cima.y, 0.0, 1.0))
		if sobe > teto:
			var e := cima * (sobe - teto) * 0.6
			_pos[k] -= e
			_ant[k] -= e * 0.8
	var pernas := []
	for c: Array in PERNAS:
		pernas.append([b * sk.get_bone_global_pose(sk.find_bone(c[0])).origin, b * sk.get_bone_global_pose(sk.find_bone(c[1])).origin, c[2]])
	var chao := boneco.get_parent_node_3d().get_global_transform_interpolated().origin.y + 0.02
	for _v in 4:
		for l in range(1, LINHAS):
			var folga := 1.0 + 0.24 * l / float(LINHAS - 1)
			for i in COLUNAS:
				var k := l * COLUNAS + i
				# segura no ponto de cima
				var d := _pos[k] - _pos[k - COLUNAS]
				var q := d.normalized() * passo
				if l == 1 or _v == 3:
					_pos[k] = _pos[k - COLUNAS] + q
				else:
					var e := d - q
					_pos[k] -= e * 0.75
					_pos[k - COLUNAS] += e * 0.25
				# nao deixa a roda abrir nem amassar demais
				if i > 0:
					var alvo := _pos[i].distance_to(_pos[i - 1]) * folga
					var h := _pos[k] - _pos[k - 1]
					var c := h.length()
					if c > 0.0001:
						var e := h * ((c - alvo) / c) * 0.3
						_pos[k] -= e
						_pos[k - 1] += e
		for k in range(COLUNAS, _pos.size()):
			for c: Array in pernas:
				var perto := Geometry3D.get_closest_point_to_segment(_pos[k], c[0], c[1])
				var fora := _pos[k] - perto
				var dist := fora.length()
				if dist < c[2] and dist > 0.0001:
					_pos[k] = perto + fora * (c[2] / dist)
			if _pos[k].y < chao:
				_pos[k].y = chao
				_ant[k] = _ant[k].lerp(_pos[k], 0.5)
	_desenhar()

func _desenhar() -> void:
	var ns := PackedVector3Array()
	ns.resize(_pos.size())
	for l in LINHAS:
		for i in COLUNAS:
			var k := l * COLUNAS + i
			var h := _pos[l * COLUNAS + mini(i + 1, COLUNAS - 1)] - _pos[l * COLUNAS + maxi(i - 1, 0)]
			var v := _pos[mini(l + 1, LINHAS - 1) * COLUNAS + i] - _pos[maxi(l - 1, 0) * COLUNAS + i]
			ns[k] = v.cross(h).normalized()
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = _pos
	a[Mesh.ARRAY_NORMAL] = ns
	a[Mesh.ARRAY_TEX_UV] = _uv
	a[Mesh.ARRAY_INDEX] = _indices
	_malha.clear_surfaces()
	_malha.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	global_transform = Transform3D.IDENTITY
