class_name ModMira
extends SkeletonModifier3D
## Roda depois da animacao e aponta tronco, cabeca, braco e arma pro alvo.
## E isso que deixa o boneco atirar pra qualquer lado enquanto corre ou mergulha.

const FRENTE := Vector3(0, 0, 1)

var alvo := Vector3.ZERO
var peso_braco := 0.0
var peso_tronco := 0.0
var peso_apoio := 0.0
var recuo := 0.0
var recuo_e := 0.0               ## coice da mao esquerda, na pistola dupla
var dupla := 0.0                 ## 1 = as duas maos apontam
var longa := 0.0                 ## 1 = segura arma comprida com as duas maos, perto do peito
var arma_local := Transform3D.IDENTITY   ## onde a arma fica presa no osso da mao
var apoio_arma := Vector3.ZERO           ## onde a esquerda segura a arma comprida
var golpe := 0.0                 ## 1 no comeco da pancada, 0 quando termina

## poses finais (o Godot desfaz o ajuste depois de desenhar, entao guardamos aqui)
var poses := {}
var osso_arma := -1
var _mao_e := -1
var _ref := {}
var _cano_ref := FRENTE
var _tronco: Array[int] = []
var _braco: Array[int] = []
var _braco_e: Array[int] = []
var _cabeca := -1
var _sup_e := -1
var _ant_e := -1
var _pulso_e := -1
var _pulso_d := -1
var _direita: Dictionary[int, Quaternion] = {}
var _juntas: Array[int] = []
var _direcoes: Array[Vector3] = []
# Direção das falanges da mão de apoio, na base da arma curta.
const ENVOLVER := {
	"Thumb1.R": Vector3(0.71, 0.11, -0.69), "Thumb2.R": Vector3(0.66, 0.23, -0.71), "Thumb3.R": Vector3(1, 0.08, -0.21),
	"Ring2.R": Vector3(0.98, 0.04, -0.19), "Ring3.R": Vector3(0.18, 0.02, -0.98), "Ring4.R": Vector3(-0.91, 0.03, -0.34),
	"Pinky2.R": Vector3(0.97, 0.01, -0.24), "Pinky3.R": Vector3(0.42, 0.01, -0.94), "Pinky4.R": Vector3(-0.7, 0.02, -0.74),
	"Index2.L": Vector3(1, -0.11, 0.12), "Index3.L": Vector3(0.54, -0.10, 1), "Index4.L": Vector3(-0.15, 0, 1),
	"Middle2.L": Vector3(1, 0, 0.17), "Middle3.L": Vector3(0.11, 0.02, 1), "Middle4.L": Vector3(-0.25, -0.03, 1),
	"Ring2.L": Vector3(1, 0.10, 0.28), "Ring3.L": Vector3(0.13, 0.11, 1), "Ring4.L": Vector3(-0.23, 0.07, 1),
	"Pinky2.L": Vector3(1, 0.13, 0.45), "Pinky3.L": Vector3(0.18, 0.15, 1), "Pinky4.L": Vector3(-0.19, 0.12, 1),
	"Thumb1.L": Vector3(1, 0.27, -0.30), "Thumb2.L": Vector3(1, 0.15, -0.04), "Thumb3.L": Vector3(1, 0.13, 0.14)
}
var _dedos := {}                 ## dedo esquerdo -> como o direito fecha no cabo, espelhado
var fecha_e := 0.0               ## 1 = mao esquerda fechada em volta de alguma coisa

## Chamar com o esqueleto parado na pose "Idle_Gun_Pointing"
func guardar_referencia(sk: Skeleton3D) -> void:
	for n in ["Abdomen", "Torso", "Chest"]:
		_tronco.append(sk.find_bone(n))
	for n in ["UpperArm.R", "LowerArm.R", "Wrist.R"]:
		var b := sk.find_bone(n)
		_braco.append(b)
		_ref[b] = sk.get_bone_global_pose(b).basis.orthonormalized()
	# o braco esquerdo usa a mesma referencia, espelhada
	var m := Basis.from_scale(Vector3(-1, 1, 1))
	for i in 3:
		var b := sk.find_bone(["UpperArm.L", "LowerArm.L", "Wrist.L"][i])
		_braco_e.append(b)
		_ref[b] = m * (_ref[_braco[i]] as Basis) * m
	osso_arma = sk.find_bone("Middle1.R")
	_cano_ref = sk.get_bone_global_pose(osso_arma).basis.y.normalized()
	_mao_e = sk.find_bone("Middle1.L")
	_cabeca = sk.find_bone("Head")
	_sup_e = sk.find_bone("UpperArm.L")
	_ant_e = sk.find_bone("LowerArm.L")
	_pulso_e = sk.find_bone("Wrist.L")
	_pulso_d = sk.find_bone("Wrist.R")
	for nome: String in ENVOLVER:
		_juntas.append(sk.find_bone(nome))
		_direcoes.append((ENVOLVER[nome] as Vector3).normalized())
	for d: String in ["Index", "Middle", "Ring", "Pinky", "Thumb"]:
		for i in range(1 if d == "Thumb" else 2, 5):
			var r := sk.find_bone("%s%d.R" % [d, i])
			var e := sk.find_bone("%s%d.L" % [d, i])
			if r >= 0 and e >= 0:
				var q := sk.get_bone_pose_rotation(r)
				_direita[r] = q
				_dedos[e] = Quaternion(q.x, -q.y, -q.z, q.w)

static func arco(de: Vector3, para: Vector3) -> Quaternion:
	var d := de.dot(para)
	if d > 0.99999:
		return Quaternion.IDENTITY
	if d < -0.9995:
		return Quaternion(Vector3.UP, PI)
	var eixo := de.cross(para).normalized()
	if not eixo.is_normalized():
		return Quaternion.IDENTITY
	return Quaternion(eixo, acos(clampf(d, -1.0, 1.0)))

func _process_modification_with_delta(_delta: float) -> void:
	var sk := get_skeleton()
	if sk == null or _braco.is_empty():
		return
	var a := sk.global_transform.affine_inverse() * alvo
	var dir := (a - sk.get_bone_global_pose(_braco[0]).origin).normalized()

	if peso_tronco > 0.001:
		var q := arco(FRENTE, dir)
		var eixo := FRENTE.cross(dir).normalized()
		if not eixo.is_normalized():
			eixo = Vector3.UP
		var ang := minf(q.get_angle(), 1.75) * peso_tronco
		for b in _tronco:
			_girar(sk, b, Quaternion(eixo, ang * 0.27))
		_girar(sk, _cabeca, Quaternion(eixo, ang * 0.17))

	if peso_braco > 0.001:
		dir = (a - sk.get_bone_global_pose(_braco[0]).origin).normalized()
		var q := arco(_cano_ref, dir)
		var lado := dir.cross(Vector3.UP)
		lado = lado.normalized() if lado.length() > 0.05 else Vector3.RIGHT
		_estender(sk, _braco, q, lado, recuo, peso_braco)
		if longa > 0.001:
			_segurar_longa(sk, q, dir, lado)
		elif dupla > 0.001:
			var o := sk.get_bone_global_pose(_braco_e[0]).origin
			var d2 := (a - o).normalized()
			var m := Vector3(-_cano_ref.x, _cano_ref.y, _cano_ref.z)
			var l2 := d2.cross(Vector3.UP)
			_estender(sk, _braco_e, arco(m, d2), l2.normalized() if l2.length() > 0.05 else Vector3.RIGHT, recuo_e, peso_braco * dupla)
		elif peso_apoio > 0.001:
			_apoiar_mao(sk, q)
	# O clipe de repouso tem a mao espalmada. Preserve o punho e dobre so as falanges.
	if peso_braco > 0.01:
		for b: int in _direita:
			sk.set_bone_pose_rotation(b, sk.get_bone_pose_rotation(b).slerp(_direita[b], peso_braco))
	fechar_dedos(sk, maxf(maxf(longa, dupla), peso_apoio) * peso_braco)
	var apoio := peso_braco * peso_apoio * (1.0-maxf(longa, dupla))
	if apoio > 0.01:
		# O indicador da esquerda contorna a mão direita, sem repetir o gesto do gatilho.
		var base := (sk.get_bone_global_pose(osso_arma) * arma_local).basis.orthonormalized()
		for i in _juntas.size():
			var junta := _juntas[i]
			if junta >= 0:
				var eixo := sk.get_bone_global_pose(junta).basis.y.normalized()
				var curva := arco(eixo, base * _direcoes[i])
				_girar(sk, junta, Quaternion.IDENTITY.slerp(curva, apoio))
	for b: int in [_tronco[0], _tronco[1], _tronco[2], _cabeca, _sup_e, _ant_e, _braco[0], _braco[1], _braco[2], osso_arma, _braco_e[2], _mao_e]:
		poses[b] = sk.get_bone_global_pose(b)

func fechar_dedos(sk: Skeleton3D, quanto: float) -> void:
	if quanto > 0.01:
		for b: int in _dedos:
			sk.set_bone_pose_rotation(b, sk.get_bone_pose_rotation(b).slerp(_dedos[b], quanto))

func _girar(sk: Skeleton3D, b: int, q: Quaternion) -> void:
	var g := sk.get_bone_global_pose(b)
	g.basis = Basis(q) * g.basis
	sk.set_bone_global_pose(b, g)

func _estender(sk: Skeleton3D, ossos: Array[int], q: Quaternion, lado: Vector3, coice_: float, peso: float) -> void:
	for i in 3:
		var g := sk.get_bone_global_pose(ossos[i])
		var coice := Quaternion(lado, coice_ * [0.10, 0.16, 0.42][i])
		var quer := (coice * q) * Quaternion(_ref[ossos[i]] as Basis)
		g.basis = Basis(Quaternion(g.basis.orthonormalized()).slerp(quer.normalized(), peso))
		sk.set_bone_global_pose(ossos[i], g)

## Arma comprida: mao direita perto do peito, esquerda la na frente.
## Na coronhada a arma gira deitada: o cano vai pro lado e pra tras e a coronha sai na frente, com o tronco junto.
func _segurar_longa(sk: Skeleton3D, q: Quaternion, dir: Vector3, lado: Vector3) -> void:
	var u := 1.0 - golpe if golpe > 0.0 else 0.0
	var arma := smoothstep(0.0, 0.22, u) * (1.0 - smoothstep(0.62, 1.0, u))      ## quanto a arma ja virou
	var soca := smoothstep(0.22, 0.40, u) * (1.0 - smoothstep(0.52, 0.85, u))     ## o tranco pra frente
	if golpe > 0.0:
		for b in _tronco:
			_girar(sk, b, Quaternion(Vector3.UP, 0.17 * soca - 0.13 * arma * (1.0 - soca)))
	var ombro := sk.get_bone_global_pose(_braco[0]).origin
	var cima := lado.cross(dir).normalized()
	# coronha presa entre o braco e a costela, cotovelo pra tras
	var punho := ombro + dir * (0.17 - 0.045 * recuo) - cima * (0.165 - 0.012 * recuo) + lado * 0.15
	punho += (-dir * 0.16 + cima * 0.06 + lado * 0.05) * arma * (1.0 - soca) + (dir * 0.27 + cima * 0.10 - lado * 0.16) * soca
	var vira := Quaternion(cima, 1.95 * arma) * Quaternion(dir, -0.35 * arma)
	var pulso := Basis(vira) * sk.get_bone_global_pose(_braco[2]).basis
	_dois_ossos(sk, _braco[0], _braco[1], _braco[2], punho, -dir * 0.9 - cima * 0.35 + lado * 0.5, longa)
	var g := sk.get_bone_global_pose(_braco[2])
	g.basis = Basis(Quaternion(g.basis.orthonormalized()).slerp(Quaternion(pulso.orthonormalized()), longa))
	sk.set_bone_global_pose(_braco[2], g)
	var w := sk.get_bone_global_pose(osso_arma) * arma_local
	var ponto := apoio_arma if apoio_arma != Vector3.ZERO else Vector3(0.24, 0.0, 0.0)
	# a palma vem por baixo; o pulso fica um pouco atras e pra fora
	var frente := w * ponto + w.basis.orthonormalized() * Vector3(-0.055, -0.055, -0.035)
	_dois_ossos(sk, _sup_e, _ant_e, _pulso_e, frente, -cima * 0.9 - lado * 0.5, longa)

func _dois_ossos(sk: Skeleton3D, sup: int, ant: int, pul: int, quer: Vector3, polo: Vector3, peso: float) -> void:
	var o := sk.get_bone_global_pose(sup).origin
	var cot := sk.get_bone_global_pose(ant).origin
	var mao := sk.get_bone_global_pose(pul).origin
	var l1 := o.distance_to(cot)
	var l2 := cot.distance_to(mao)
	quer = mao.lerp(quer, peso)
	var d := clampf(o.distance_to(quer), 0.08, l1 + l2 - 0.004)
	var n := (quer - o).normalized()
	quer = o + n * d
	polo = (polo - n * polo.dot(n)).normalized()
	var x := (l1 * l1 - l2 * l2 + d * d) / (2.0 * d)
	var novo := o + n * x + polo * sqrt(maxf(0.0, l1 * l1 - x * x))
	_girar(sk, sup, arco((cot - o).normalized(), (novo - o).normalized()))
	cot = sk.get_bone_global_pose(ant).origin
	mao = sk.get_bone_global_pose(pul).origin
	_girar(sk, ant, arco((mao - cot).normalized(), (quer - cot).normalized()))

## Ao parar, recolhe o cotovelo direito o suficiente para a outra mao alcancar.
## Conserva a direcao da arma e o coice. O apoio solta na corrida e na recarga.
func _apoiar_mao(sk: Skeleton3D, q: Quaternion) -> void:
	var peso := peso_apoio * peso_braco
	var pulso := sk.get_bone_global_pose(_pulso_d)
	var arma := (sk.get_bone_global_pose(osso_arma) * arma_local).basis.orthonormalized()
	var meta := pulso.origin + arma * Vector3(-0.084, 0.018, -0.145)
	_dois_ossos(sk, _braco[0], _braco[1], _pulso_d, meta, arma * Vector3(-0.4, -0.85, 0.55), peso)
	pulso.origin = sk.get_bone_global_pose(_pulso_d).origin
	sk.set_bone_global_pose(_pulso_d, pulso)
	var apoio := pulso.origin + arma * Vector3(0.026, -0.021, -0.061)
	var mao := sk.get_bone_global_pose(_pulso_e)
	_dois_ossos(sk, _sup_e, _ant_e, _pulso_e, apoio, arma * Vector3(-0.42, -0.87, -0.62), peso)
	mao.origin = sk.get_bone_global_pose(_pulso_e).origin
	var orientacao := (Quaternion(arma.y, -0.12) * q * Quaternion(_ref[_pulso_e] as Basis)).normalized()
	mao.basis = Basis(Quaternion(mao.basis.orthonormalized()).slerp(orientacao, peso))
	sk.set_bone_global_pose(_pulso_e, mao)
