class_name ModTravado
extends SkeletonModifier3D
## Poe o corpo na pose de quem travou: em pe dobrado no meio, ou sentado encostado na parede.

var sentado := false
var fundura := 1.0               ## o quanto dobrou
var poses := {}                  ## pose final de cada osso, pra queda comecar exatamente dela
var _t := randf() * 10.0

func _process_modification_with_delta(delta: float) -> void:
	_t += delta
	var sk := get_skeleton()
	if sk == null:
		return
	_posar(sk)
	for i in sk.get_bone_count():
		poses[i] = sk.get_bone_global_pose(i)

func _posar(sk: Skeleton3D) -> void:
	var respira := sin(_t * 0.9) * 0.018
	var corpo := sk.find_bone("Body")
	var g := sk.get_bone_global_pose(corpo)
	if sentado:
		g.origin = Vector3(0, 0.13, -0.02)
		g.basis = Basis(Vector3.RIGHT, -0.32) * g.basis
		sk.set_bone_global_pose(corpo, g)
		_dobrar(sk, ["Abdomen", "Torso", "Chest"], 0.17 * fundura + respira * 0.4)
		_dobrar(sk, ["Neck", "Head"], 0.38 * fundura)
		_perna(sk, "L", Vector3(0.16, 0.8 * fundura, 0.85), Vector3(0.05, -0.72, 0.62))
		_perna(sk, "R", Vector3(-0.22, 0.02, 1.0), Vector3(-0.12, -0.05, 1.0))
		_braco(sk, "L", Vector3(0.28, -0.75, 0.42), Vector3(-0.1, -0.35, 0.8))
		_braco(sk, "R", Vector3(-0.35, -0.9, 0.1), Vector3(-0.2, -0.75, 0.42))
	else:
		var vai := sin(_t * 0.37) * 0.05
		g.origin += Vector3(vai * 0.4, -0.075 * fundura, -0.13 * fundura)
		g.basis = Basis(Vector3.RIGHT, 0.36 * fundura) * g.basis
		sk.set_bone_global_pose(corpo, g)
		_dobrar(sk, ["Abdomen", "Torso", "Chest"], 0.34 * fundura + respira)
		_dobrar(sk, ["Neck", "Head"], 0.3 * fundura)
		_perna(sk, "L", Vector3(0.1, -0.93, 0.3), Vector3(0.03, -1.0, -0.12))
		_perna(sk, "R", Vector3(-0.1, -0.95, 0.24), Vector3(-0.04, -1.0, -0.06))
		_braco(sk, "L", Vector3(0.12 + vai, -1.0, 0.12), Vector3(vai, -1.0, 0.16))
		_braco(sk, "R", Vector3(-0.1 + vai, -1.0, 0.05), Vector3(vai, -1.0, 0.22))

func _girar(sk: Skeleton3D, b: int, q: Quaternion) -> void:
	var g := sk.get_bone_global_pose(b)
	g.basis = Basis(q) * g.basis
	sk.set_bone_global_pose(b, g)

func _dobrar(sk: Skeleton3D, nomes: Array, ang: float) -> void:
	for n: String in nomes:
		_girar(sk, sk.find_bone(n), Quaternion(Vector3.RIGHT, ang))

func _apontar(sk: Skeleton3D, de: String, ate: String, dir: Vector3) -> void:
	var a := sk.find_bone(de)
	var o := sk.get_bone_global_pose(a).origin
	_girar(sk, a, ModMira.arco((sk.get_bone_global_pose(sk.find_bone(ate)).origin - o).normalized(), dir.normalized()))

func _braco(sk: Skeleton3D, l: String, cima: Vector3, baixo: Vector3) -> void:
	_apontar(sk, "UpperArm." + l, "LowerArm." + l, cima)
	_apontar(sk, "LowerArm." + l, "Wrist." + l, baixo)

func _perna(sk: Skeleton3D, l: String, coxa: Vector3, canela: Vector3) -> void:
	_apontar(sk, "UpperLeg." + l, "LowerLeg." + l, coxa)
	var b := sk.find_bone("LowerLeg." + l)
	var g := sk.get_bone_global_pose(b)
	# a canela nao tem osso no fim: o eixo dela e o Y
	_girar(sk, b, ModMira.arco(g.basis.y.normalized(), canela.normalized()))
	var pe := sk.find_bone("Foot." + l)
	var p := sk.get_bone_global_pose(pe)
	p.origin = g.origin + canela.normalized() * 0.445
	var ang := Vector3.DOWN.signed_angle_to(Vector3(0, canela.y, canela.z).normalized(), Vector3.RIGHT)
	p.basis = Basis(Vector3.RIGHT, ang * 0.8) * p.basis
	sk.set_bone_global_pose(pe, p)
