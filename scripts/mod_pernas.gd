class_name ModPernas
extends SkeletonModifier3D
## Mantem a perna inteira. Neste esqueleto o pe nao e filho da canela (os dois sao animados separados), entao ao misturar
## duas animacoes o pe escapava do tornozelo, cruzava com o outro e virava de lado. Aqui o pe manda: a coxa e a canela
## se refazem ate ele, um pe nunca passa pro lado do outro e nenhum aponta pra fora do que um tornozelo aguenta.

const SEPARA := 0.10          ## distancia minima entre os pes, de lado
const PRA_FORA := 0.42        ## quanto o pe abre (rad)
const PRA_DENTRO := 0.14

var _quadril := -1
var _l: Array = []            ## por perna: [coxa, canela, pe, comprimento da coxa, da canela, lado]

func _guardar(sk: Skeleton3D) -> void:
	_quadril = sk.find_bone("Hips")
	for s: String in ["L", "R"]:
		var c := sk.find_bone("UpperLeg." + s)
		var k := sk.find_bone("LowerLeg." + s)
		var p := sk.find_bone("Foot." + s)
		var a := sk.get_bone_global_rest(c).origin
		var b := sk.get_bone_global_rest(k).origin
		_l.append([c, k, p, a.distance_to(b), b.distance_to(sk.get_bone_global_rest(p).origin), 1.0 if s == "L" else -1.0])

func _process_modification_with_delta(_delta: float) -> void:
	var sk := get_skeleton()
	if sk == null:
		return
	if _l.is_empty():
		_guardar(sk)
	var h := sk.get_bone_global_pose(_quadril)
	var frente := h.basis.x.cross(Vector3.UP)
	if frente.length() < 0.3:
		return            # deitado ou rolando: nao ha frente pra comparar
	frente = frente.normalized()
	var lado := Vector3.UP.cross(frente)
	var pe: Array[Transform3D] = [sk.get_bone_global_pose(_l[0][2]), sk.get_bone_global_pose(_l[1][2])]
	var vao := (pe[0].origin - pe[1].origin).dot(lado)
	if vao < SEPARA:
		pe[0].origin += lado * (SEPARA - vao) * 0.5
		pe[1].origin -= lado * (SEPARA - vao) * 0.5
	for i in 2:
		var q: Array = _l[i]
		var t := pe[i]
		var bico := Vector3(t.basis.y.x, 0, t.basis.y.z)
		if bico.length() > 0.55:
			bico = bico.normalized()
			var ang := atan2(bico.dot(lado), bico.dot(frente)) * float(q[5])
			if absf(ang) < 2.2:
				var certo := clampf(ang, -PRA_DENTRO, PRA_FORA)
				t.basis = Basis(Vector3.UP, (certo - ang) * float(q[5])) * t.basis
		_perna(sk, q, t, frente)

func _perna(sk: Skeleton3D, q: Array, t: Transform3D, frente: Vector3) -> void:
	var a := sk.get_bone_global_pose(q[0]).origin
	var d := t.origin - a
	var l1: float = q[3]
	var l2: float = q[4]
	var dist := clampf(d.length(), absf(l1 - l2) + 0.02, (l1 + l2) * 0.9985)
	var dir := d.normalized()
	t.origin = a + dir * dist
	# o joelho dobra pra onde ja dobrava, com um puxao pra frente do quadril
	var joelho := sk.get_bone_global_pose(q[1]).origin - a
	var dobra := joelho - dir * joelho.dot(dir) + frente * 0.05
	dobra -= dir * dobra.dot(dir)
	if dobra.length() < 0.001:
		dobra = frente - dir * frente.dot(dir)
	dobra = dobra.normalized()
	var ao_longo := (l1 * l1 - l2 * l2 + dist * dist) / (2.0 * dist)
	var j := a + dir * ao_longo + dobra * sqrt(maxf(0.0, l1 * l1 - ao_longo * ao_longo))
	_virar(sk, q[0], j - a, a)
	_virar(sk, q[1], t.origin - j, j)
	sk.set_bone_global_pose(q[2], t)

func _virar(sk: Skeleton3D, b: int, para: Vector3, onde: Vector3) -> void:
	var g := sk.get_bone_global_pose(b)
	g.basis = Basis(ModMira.arco(g.basis.y.normalized(), para.normalized())) * g.basis
	g.origin = onde
	sk.set_bone_global_pose(b, g)
