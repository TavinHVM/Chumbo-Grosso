class_name ModAba
extends SkeletonModifier3D
## Aba do sobretudo. Cada fileira de ossos e mais solta que a de cima: na cintura o casaco anda com o corpo,
## no meio ele acompanha com atraso, e so a barra balanca de verdade. O pano tem peso, entao demora pra sair do lugar e pra parar.

const COL := 13
const LIN := 4
const PRESO := [60.0, 17.0, 7.0, 3.2]          ## forca que puxa de volta pro lugar, por fileira
const SEGURA := [0.0, 0.10, 0.075, 0.055]      ## quanto do embalo some a cada 1/60 s
const PERNAS := [["UpperLeg.L", "LowerLeg.L", 0.14], ["UpperLeg.R", "LowerLeg.R", 0.14], ["LowerLeg.L", "Foot.L", 0.09], ["LowerLeg.R", "Foot.R", 0.09]]

var _osso := PackedInt32Array()
var _rep := PackedVector3Array()       ## lugar de descanso, no espaco do quadril
var _fora := PackedVector3Array()      ## pra que lado fica o lado de fora em cada ponto, no espaco do quadril
var _raio := PackedFloat32Array()      ## distancia do eixo do corpo, em repouso
var _pos := PackedVector3Array()
var _ant := PackedVector3Array()
var _desce := PackedFloat32Array()     ## comprimento ate o ponto de baixo
var _lado := PackedFloat32Array()      ## distancia ate a coluna vizinha
var _quadril := -1
var _pernas: Array = []
var _onde := Vector3.INF
var _vento := FastNoiseLite.new()
var _t := 0.0

func preparar(sk: Skeleton3D) -> void:
	_quadril = sk.find_bone("Hips")
	var inv := sk.get_bone_global_rest(_quadril).affine_inverse()
	for c in COL:
		for l in LIN:
			var b := sk.find_bone("Aba%d_%d" % [c, l])
			_osso.append(b)
			_rep.append(inv * sk.get_bone_global_rest(b).origin)
	var cima := (inv.basis * Vector3.UP).normalized()
	for i in COL * LIN:
		var f := _rep[i] - cima * _rep[i].dot(cima)
		_raio.append(f.length())
		_fora.append(f.normalized())
		_desce.append(_rep[i].distance_to(_rep[i + 1]) if i % LIN < LIN - 1 else 0.0)
		_lado.append(_rep[i].distance_to(_rep[i + LIN]) if i < (COL - 1) * LIN else 0.0)
	for p: Array in PERNAS:
		_pernas.append([sk.find_bone(p[0]), sk.find_bone(p[1]), p[2]])
	_pos.resize(COL * LIN)
	_ant.resize(COL * LIN)
	_vento.frequency = 0.4

func _process_modification_with_delta(delta: float) -> void:
	var sk := get_skeleton()
	if sk == null or _osso.is_empty():
		return
	var mundo := sk.global_transform
	var q := sk.get_bone_global_pose(_quadril)
	var qm := mundo * q
	if _onde.distance_to(qm.origin) > 1.2:
		for i in _pos.size():
			_pos[i] = qm * _rep[i]
			_ant[i] = _pos[i]
	_onde = qm.origin
	var passos := clampi(ceili(delta * 90.0), 1, 4)
	var d := minf(delta, 0.05) / passos
	var caps: Array = []
	for p: Array in _pernas:
		caps.append([mundo * sk.get_bone_global_pose(p[0]).origin, mundo * sk.get_bone_global_pose(p[1]).origin, p[2]])
	for _k in passos:
		_passo(d, qm, caps)
	# devolve pros ossos: cada um aponta pro ponto de baixo
	var inv := mundo.affine_inverse()
	var giro := q.basis.orthonormalized() * sk.get_bone_global_rest(_quadril).basis.orthonormalized().inverse()
	var rest := sk.get_bone_global_rest(_quadril).basis.orthonormalized()
	for c in COL:
		for l in LIN:
			var i := c * LIN + l
			var a := mini(l, LIN - 2) + c * LIN
			var de := (q.basis.orthonormalized() * (_rep[a + 1] - _rep[a])).normalized()
			var para := ((inv * _pos[a + 1]) - (inv * _pos[a])).normalized()
			if de.is_normalized() and para.is_normalized():
				sk.set_bone_global_pose(_osso[i], Transform3D(Basis(ModMira.arco(de, para)) * giro, inv * _pos[i]))

func _passo(d: float, qm: Transform3D, caps: Array) -> void:
	_t += d
	for i in _pos.size():
		var l := i % LIN
		var alvo := qm * _rep[i]
		if l == 0:
			_ant[i] = _pos[i]
			_pos[i] = alvo
			continue
		var embalo := (_pos[i] - _ant[i]) * pow(1.0 - SEGURA[l], d * 60.0)
		_ant[i] = _pos[i]
		var ar := Vector3(_vento.get_noise_2d(_t, i * 0.7), 0, _vento.get_noise_2d(_t, 60.0 + i * 0.7)) * 0.5 * l
		_pos[i] += embalo + (Vector3.DOWN * 5.5 + ar) * d * d
		_pos[i] = _pos[i].lerp(alvo, 1.0 - exp(-PRESO[l] * d))
	for _v in 3:
		for c in COL:
			for l in LIN - 1:
				var i := c * LIN + l
				var e := _pos[i + 1] - _pos[i]
				var f := e.length()
				if f > 0.0001:
					# so a ponta de baixo cede: quem esta em cima ja esta costurado
					var corrige := e * (1.0 - _desce[i] / f)
					_pos[i + 1] -= corrige * (1.0 if l == 0 else 0.7)
					if l > 0:
						_pos[i] += corrige * 0.3
			if c < COL - 1:
				for l in range(1, LIN):
					var i := c * LIN + l
					var e := _pos[i + LIN] - _pos[i]
					var f := e.length()
					var quer := _lado[i]
					# o pano dobra facil pra perto, mas nao estica
					if f > quer * 1.12:
						e *= 0.5 * (1.0 - quer * 1.12 / f)
						_pos[i] += e
						_pos[i + LIN] -= e
					elif f < quer * 0.7 and f > 0.0001:
						e *= 0.25 * (1.0 - quer * 0.7 / f)
						_pos[i] += e
						_pos[i + LIN] -= e
		for i in _pos.size():
			if i % LIN == 0:
				continue
			for p: Array in caps:
				var n := Geometry3D.get_closest_point_to_segment(_pos[i], p[0], p[1])
				var f := _pos[i] - n
				if f.length_squared() < p[2] * p[2]:
					# numa cambalhota o pano podia sair pelo outro lado da perna e ficar preso la dentro: ele sempre volta pro lado de fora
					var lado := f.normalized()
					var fora := (qm.basis * _fora[i]).normalized()
					if lado.dot(fora) < -0.2:
						lado = fora
					_pos[i] = n + lado * p[2]
			var fora := (qm.basis * _fora[i]).normalized()
			var fundo := (_pos[i] - qm.origin).dot(fora)
			var menos := _raio[i] * 0.55
			if fundo < menos:
				_pos[i] += fora * (menos - fundo)
