class_name ModLiga
extends SkeletonModifier3D
## Emenda uma pose na outra. Quando o corpo troca de jeito de repente (caiu no chao, comecou a levantar, saiu do rolamento), guarda
## como ele estava no quadro anterior e escorrega dali pra pose nova. Ultimo da fila: roda depois de perna, mira, recarga e saque.

var dono: Node3D                   ## quem anda pelo mundo; a pose guardada vai junto com ele
var _ultima: Array[Transform3D] = []
var _de: Array[Transform3D] = []
var _falta := 0.0
var _dura := 1.0

func ligar(tempo: float) -> void:
	if _ultima.is_empty():
		return
	_de = _ultima.duplicate()
	_dura = maxf(tempo, 0.01)
	_falta = _dura

func _process_modification_with_delta(delta: float) -> void:
	var sk := get_skeleton()
	if sk == null or dono == null:
		return
	var n := sk.get_bone_count()
	# so a posicao do dono: se ele vira, o corpo tem que virar junto com a emenda, nao de uma vez
	var ca := Transform3D(Basis.IDENTITY, -dono.global_position) * sk.global_transform
	if _falta > 0.0:
		_falta -= delta
		var k := smoothstep(0.0, 1.0, clampf(1.0 - _falta / _dura, 0.0, 1.0))
		var volta := ca.affine_inverse()
		for b in n:
			var g := ca * sk.get_bone_global_pose(b)
			sk.set_bone_global_pose(b, volta * _de[b].interpolate_with(g, k))
	if _ultima.size() != n:
		_ultima.resize(n)
	for b in n:
		_ultima[b] = ca * sk.get_bone_global_pose(b)
