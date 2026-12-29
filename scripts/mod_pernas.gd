class_name ModPernas
extends SkeletonModifier3D
## Mantem a perna inteira. Neste esqueleto o pe nao e filho da canela (os dois sao animados separados), entao ao misturar
## duas animacoes o pe escapava do tornozelo, cruzava com o outro e virava de lado. Aqui o pe manda: a coxa e a canela
## se refazem ate ele, um pe nunca passa pro lado do outro e nenhum aponta pra fora do que um tornozelo aguenta.

const SEPARA := 0.10          ## distancia minima entre os pes, de lado
const PRA_FORA := 0.42        ## quanto o pe abre (rad)
const PRA_DENTRO := 0.14

## Gente parada descansa o peso numa perna so: o quadril vai pro lado e sobe, a outra perna solta o joelho e abre o pe,
## e o tronco compensa. As poses captadas vem de quem estava com os dois pes plantados, e isso dava cara de manequim.
var apoio := 0.0              ## 1 = peso na perna esquerda, -1 = na direita
var peso_apoio := 0.0         ## 0 desliga (andando, mirando, sentado)

## Passo de lado: aqui um pe passa mesmo pro lado do outro. cruza = quanto vale, abre = quanto a passada cresce
var cruza := 0.0
var abre := 1.0
var solta := false            ## rolando ou levantando do chao: a perna e so do clipe

var _quadril := -1
var _tronco: Array[int] = []
var _altura := 1.0
var _l: Array = []            ## por perna: [coxa, canela, pe, comprimento da coxa, da canela, lado]

func _guardar(sk: Skeleton3D) -> void:
	_quadril = sk.find_bone("Hips")
	for n: String in ["Abdomen", "Chest", "Head"]:
		_tronco.append(sk.find_bone(n))
	_altura = sk.get_bone_global_rest(_quadril).origin.y - sk.get_bone_global_rest(sk.find_bone("Foot.L")).origin.y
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
	if solta:
		return
	var h := sk.get_bone_global_pose(_quadril)
	var frente := h.basis.x.cross(Vector3.UP)
	if frente.length() < 0.3:
		return            # deitado ou rolando: nao ha frente pra comparar
	frente = frente.normalized()
	var lado := Vector3.UP.cross(frente)
	var pe: Array[Transform3D] = [sk.get_bone_global_pose(_l[0][2]), sk.get_bone_global_pose(_l[1][2])]
	var k := apoio * peso_apoio
	if absf(k) > 0.01 and h.origin.y - (pe[0].origin.y + pe[1].origin.y) * 0.5 > _altura * 0.86:
		_descansar(sk, h, pe, frente, lado, k)
	if abre > 1.001:
		# passada maior: o pe vai mais longe de lado, sobe mais no ar, e a bacia baixa pra perna alcancar
		var chao := minf(pe[0].origin.y, pe[1].origin.y)
		h.origin.y -= 0.075 * (abre - 1.0) / 0.42
		sk.set_bone_global_pose(_quadril, h)
		for i in 2:
			pe[i].origin.x = h.origin.x + (pe[i].origin.x - h.origin.x) * abre
			pe[i].origin.y += (pe[i].origin.y - chao) * 0.35 * (abre - 1.0)
	var vao := (pe[0].origin - pe[1].origin).dot(lado)
	if vao < SEPARA and cruza < 0.4:
		pe[0].origin += lado * (SEPARA - vao) * 0.5
		pe[1].origin -= lado * (SEPARA - vao) * 0.5
	for i in 2:
		var q: Array = _l[i]
		var t := pe[i]
		var bico := Vector3(t.basis.y.x, 0, t.basis.y.z)
		if bico.length() > 0.55 and cruza < 0.4:
			bico = bico.normalized()
			var ang := atan2(bico.dot(lado), bico.dot(frente)) * float(q[5])
			if absf(ang) < 2.2:
				var certo := clampf(ang, -PRA_DENTRO, PRA_FORA)
				t.basis = Basis(Vector3.UP, (certo - ang) * float(q[5])) * t.basis
		_perna(sk, q, t, frente)

func _descansar(sk: Skeleton3D, h: Transform3D, pe: Array[Transform3D], frente: Vector3, lado: Vector3, k: float) -> void:
	h.origin += lado * k * 0.055 - Vector3.UP * absf(k) * 0.010
	h.basis = Basis(frente, k * 0.085) * h.basis
	sk.set_bone_global_pose(_quadril, h)
	for i in 3:
		var t := sk.get_bone_global_pose(_tronco[i])
		t.basis = Basis(frente, k * [-0.105, -0.035, 0.05][i]) * t.basis
		sk.set_bone_global_pose(_tronco[i], t)
	var solto := 1 if k > 0.0 else 0
	var fora := float(_l[solto][5])
	pe[solto].origin += frente * absf(k) * 0.075 + lado * fora * absf(k) * 0.03
	pe[solto].basis = Basis(Vector3.UP, fora * absf(k) * 0.20) * pe[solto].basis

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
