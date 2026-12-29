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
var descanso := 0.0              ## 1 = arma baixa, cano pro chao, quando ninguem esta atirando
var apoio_lado := false          ## a esquerda abraca o pente (submetralhadora) em vez de vir por baixo
var _hora := randf() * 9.0
var _palma_e := Basis.IDENTITY   ## do osso do meio da mao esquerda pro pulso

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
	_palma_e = sk.get_bone_global_pose(_mao_e).basis.orthonormalized().inverse() * sk.get_bone_global_pose(sk.find_bone("Wrist.L")).basis.orthonormalized()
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

func _process_modification_with_delta(delta: float) -> void:
	_hora += delta
	var sk := get_skeleton()
	if sk == null or _braco.is_empty():
		return
	var a := sk.global_transform.affine_inverse() * alvo
	var dir := (a - sk.get_bone_global_pose(_braco[0]).origin).normalized()

	if peso_tronco > 0.001:
		# pro lado o tronco acompanha quase tudo; pra cima e pra baixo quem faz e o braco, senao ele se dobra feito corcunda
		var giro := clampf(atan2(dir.x, dir.z), -1.75, 1.75) * peso_tronco * smoothstep(0.12, 0.55, Vector2(dir.x, dir.z).length())
		var sobe := asin(clampf(dir.y, -1.0, 1.0)) * peso_tronco
		var eixo := Vector3.UP.cross(Quaternion(Vector3.UP, giro) * FRENTE)      # deitado o alvo passa por cima da cabeca: a frente do corpo e que manda
		for b in _tronco:
			_girar(sk, b, Quaternion(Vector3.UP, giro * 0.27) * Quaternion(eixo, -sobe * 0.17))
		_girar(sk, _cabeca, Quaternion(Vector3.UP, giro * 0.17) * Quaternion(eixo, -sobe * 0.30))

	if peso_braco > 0.001:
		# arma comprida: o ombro direito vai pra tras e o esquerdo pra frente, senao a mao da frente nao alcanca sem esticar
		if longa > 0.001:
			var torce := longa * peso_braco * (1.0 - 0.45 * descanso)
			for b in _tronco:
				_girar(sk, b, Quaternion(Vector3.UP, -0.20 * torce))
			_girar(sk, _cabeca, Quaternion(Vector3.UP, 0.52 * torce))
			_girar(sk, _cabeca, Quaternion(FRENTE, -0.10 * torce * (1.0 - descanso)))
		dir = (a - sk.get_bone_global_pose(_braco[0]).origin).normalized()
		var lado := dir.cross(Vector3.UP)
		lado = lado.normalized() if lado.length() > 0.05 else Vector3.RIGHT
		if descanso > 0.001:
			var baixa := smoothstep(0.0, 1.0, descanso)
			dir = Quaternion(Vector3.UP, (0.62 if longa > 0.5 else 0.20) * baixa) * (Quaternion(lado, -(0.62 if longa > 0.5 else 0.78) * baixa) * dir)
			lado = dir.cross(Vector3.UP).normalized()
		var q := arco(_cano_ref, dir)
		_estender(sk, _braco, q, lado, recuo, peso_braco)
		if longa > 0.001:
			_segurar_longa(sk, q, dir, lado)
		elif dupla > 0.001:
			var o := sk.get_bone_global_pose(_braco_e[0]).origin
			var d2 := (a - o).normalized()
			var m := Vector3(-_cano_ref.x, _cano_ref.y, _cano_ref.z)
			var l2 := d2.cross(Vector3.UP)
			l2 = l2.normalized() if l2.length() > 0.05 else Vector3.RIGHT
			if descanso > 0.001:
				d2 = Quaternion(Vector3.UP, -0.10 * descanso) * (Quaternion(l2, -0.72 * smoothstep(0.0, 1.0, descanso)) * d2)
			_estender(sk, _braco_e, arco(m, d2), l2, recuo_e, peso_braco * dupla)
			_recolher(sk, dir, lado)
			_encolher(sk, _braco_e, d2, l2, -1.0, recuo_e, peso_braco * dupla)
		else:
			_recolher(sk, dir, lado)
			if peso_apoio > 0.001:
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
	# coronha no encaixe do ombro, arma rente ao peito, cotovelo caido
	var curta := 1.0 if apoio_lado else 0.0
	var respira := cima * sin(_hora * 1.25) * 0.0035 + lado * sin(_hora * 0.71) * 0.0025
	var punho := ombro + dir * (lerpf(0.245, 0.285, curta) - 0.05 * recuo) - cima * (lerpf(0.105, 0.135, curta) - 0.014 * recuo) - lado * lerpf(0.035, 0.085, curta) + respira
	punho += (-dir * 0.03 - cima * 0.085 - lado * 0.045) * smoothstep(0.0, 1.0, descanso)
	punho += (-dir * 0.16 + cima * 0.06 + lado * 0.12) * arma * (1.0 - soca) + (dir * 0.27 + cima * 0.10 - lado * 0.08) * soca
	var vira := Quaternion(cima, 1.95 * arma) * Quaternion(dir, -0.35 * arma)
	var pulso := Basis(vira) * sk.get_bone_global_pose(_braco[2]).basis
	_dois_ossos(sk, _braco[0], _braco[1], _braco[2], punho, -cima * 1.0 - dir * 0.25 + lado * 0.62, longa * peso_braco)
	var g := sk.get_bone_global_pose(_braco[2])
	g.basis = Basis(Quaternion(g.basis.orthonormalized()).slerp(Quaternion(pulso.orthonormalized()), longa * peso_braco))
	sk.set_bone_global_pose(_braco[2], g)
	var w := sk.get_bone_global_pose(osso_arma) * arma_local
	var eixo := w.basis.orthonormalized()     # x cano, y topo da arma, z direita
	var ponto := apoio_arma if apoio_arma != Vector3.ZERO else Vector3(0.24, 0.0, 0.0)
	# palma e dedos: por baixo do guarda-mao, ou abracando o pente pela esquerda
	var dedos := eixo.x if apoio_lado else (eixo.z * 0.86 + eixo.x * 0.42 + eixo.y * 0.16).normalized()
	var palma := (eixo.z + eixo.y * 0.12) if apoio_lado else (eixo.y * 0.94 + eixo.z * 0.28)
	palma = (palma - dedos * palma.dot(dedos)).normalized()
	var mao := Basis((dedos).cross(-palma), dedos, -palma)
	var frente := w * ponto - dedos * (0.074 if apoio_lado else 0.062) - palma * (0.030 if apoio_lado else 0.036)
	_dois_ossos(sk, _sup_e, _ant_e, _pulso_e, frente, -cima * 1.0 - lado * 0.42 - dir * 0.1, longa * peso_braco)
	var e := sk.get_bone_global_pose(_pulso_e)
	e.basis = Basis(Quaternion(e.basis.orthonormalized()).slerp(Quaternion((mao * _palma_e).orthonormalized()), longa * peso_braco))
	sk.set_bone_global_pose(_pulso_e, e)

## Arma curta: a mao vem pra perto e o cotovelo dobra e cai. Braco reto so em quem esta tenso.
func _recolher(sk: Skeleton3D, dir: Vector3, lado: Vector3) -> void:
	_encolher(sk, _braco, dir, lado, 1.0, recuo, peso_braco)

func _encolher(sk: Skeleton3D, braco: Array[int], dir: Vector3, lado: Vector3, sinal: float, coice_: float, peso: float) -> void:
	var o := sk.get_bone_global_pose(braco[0]).origin
	var cima := lado.cross(dir).normalized()
	var baixa := smoothstep(0.0, 1.0, descanso)
	var junto := peso_apoio * (1.0 - dupla) if sinal > 0.0 else 0.0
	# uma mao: na frente do ombro, um pouco pra dentro. Duas: no meio do peito
	var so := o + dir * 0.415 - lado * (0.045 * sinal) - cima * 0.075
	var pulso := sk.get_bone_global_pose(braco[2])
	var quer := so
	if junto > 0.0:
		var meio := (o + sk.get_bone_global_pose(_braco_e[0]).origin) * 0.5
		quer = so.lerp(meio + dir * 0.385 + lado * 0.035 - cima * 0.075, junto)
	quer += -dir * (0.055 * coice_ + 0.10 * baixa) + cima * (0.02 * coice_ - 0.03 * baixa)
	quer += cima * sin(_hora * 1.25 + sinal) * 0.004 + lado * sin(_hora * 0.71 + sinal * 2.0) * 0.003
	_dois_ossos(sk, braco[0], braco[1], braco[2], quer, -cima * 1.0 + lado * (0.55 * sinal) - dir * 0.15, peso)
	pulso.origin = sk.get_bone_global_pose(braco[2]).origin
	sk.set_bone_global_pose(braco[2], pulso)

func _dois_ossos(sk: Skeleton3D, sup: int, ant: int, pul: int, quer: Vector3, polo: Vector3, peso: float) -> void:
	var o := sk.get_bone_global_pose(sup).origin
	var cot := sk.get_bone_global_pose(ant).origin
	var mao := sk.get_bone_global_pose(pul).origin
	var l1 := o.distance_to(cot)
	var l2 := cot.distance_to(mao)
	quer = mao.lerp(quer, peso)
	if peso > 0.05 and not por_dentro:
		quer = quer.lerp(fora_do_corpo(sk, quer, 0.045), peso)
	var d := clampf(o.distance_to(quer), 0.08, l1 + l2 - 0.004)
	var n := (quer - o).normalized()
	quer = o + n * d
	polo = (polo - n * polo.dot(n)).normalized()
	var x := (l1 * l1 - l2 * l2 + d * d) / (2.0 * d)
	var abre := sqrt(maxf(0.0, l1 * l1 - x * x))
	var novo := o + n * x + polo * abre
	if peso > 0.05 and not por_dentro:
		# cotovelo dentro da costela: gira ele em volta da linha ombro-mao ate sair
		var livre := fora_do_corpo(sk, novo, 0.05)
		if livre.distance_squared_to(novo) > 0.000004:
			var p2 := livre - (o + n * x)
			p2 -= n * p2.dot(n)
			if p2.length() > 0.01:
				novo = o + n * x + polo.lerp(p2.normalized(), minf(1.0, peso * 1.0)).normalized() * abre
	_girar(sk, sup, arco((cot - o).normalized(), (novo - o).normalized()))
	cot = sk.get_bone_global_pose(ant).origin
	mao = sk.get_bone_global_pose(pul).origin
	_girar(sk, ant, arco((mao - cot).normalized(), (quer - cot).normalized()))

## A esquerda fecha por cima da direita. O apoio solta na corrida e na recarga.
func _apoiar_mao(sk: Skeleton3D, q: Quaternion) -> void:
	var peso := peso_apoio * peso_braco
	var pulso := sk.get_bone_global_pose(_pulso_d)
	var arma := (sk.get_bone_global_pose(osso_arma) * arma_local).basis.orthonormalized()
	var apoio := pulso.origin + arma * Vector3(0.026, -0.021, -0.061)
	var mao := sk.get_bone_global_pose(_pulso_e)
	_dois_ossos(sk, _sup_e, _ant_e, _pulso_e, apoio, arma * Vector3(-0.42, -0.87, -0.62), peso)
	mao.origin = sk.get_bone_global_pose(_pulso_e).origin
	var orientacao := (Quaternion(arma.y, -0.12) * q * Quaternion(_ref[_pulso_e] as Basis)).normalized()
	mao.basis = Basis(Quaternion(mao.basis.orthonormalized()).slerp(orientacao, peso))
	sk.set_bone_global_pose(_pulso_e, mao)

var por_dentro := false          ## guardando a arma no casaco a mao entra mesmo
var _bacia := -1
var _rep_bacia := Basis.IDENTITY
var _rep_peito := Basis.IDENTITY

## O tronco e um cilindro oval da bacia ao pescoco. Ponto que cair dentro sai pela frente ou pelo lado mais perto
func fora_do_corpo(sk: Skeleton3D, p: Vector3, folga: float) -> Vector3:
	if _bacia < 0:
		_bacia = sk.find_bone("Hips")
		_rep_bacia = sk.get_bone_global_rest(_bacia).basis.orthonormalized().inverse()
		_rep_peito = sk.get_bone_global_rest(_tronco[2]).basis.orthonormalized().inverse()
	var b := sk.get_bone_global_pose(_bacia)
	var c := sk.get_bone_global_pose(_tronco[2])
	var rc := c.basis.orthonormalized() * _rep_peito
	var rb := b.basis.orthonormalized() * _rep_bacia
	var de := b.origin
	var ate := c.origin + rc.y * 0.13
	var eixo := ate - de
	var t := (p - de).dot(eixo) / eixo.length_squared()
	if t < -0.12 or t > 1.0:
		return p
	var r := Basis(Quaternion(rb).slerp(Quaternion(rc), clampf(t, 0.0, 1.0)))
	var d := p - (de + eixo * t)
	var x := d.dot(r.x)
	var z := d.dot(r.z)
	var larg := 0.175 + folga
	var prof := 0.145 + folga
	var e := (x * x) / (larg * larg) + (z * z) / (prof * prof)
	if e >= 1.0:
		return p
	# de costas nunca: quem esta no miolo sai pela frente
	z = maxf(z, -0.02) + 0.03
	e = maxf(0.02, (x * x) / (larg * larg) + (z * z) / (prof * prof))
	var k := 1.0 / sqrt(e)
	return p + r.x * (x * k - d.dot(r.x)) + r.z * (z * k - d.dot(r.z))
