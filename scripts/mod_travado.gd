class_name ModTravado
extends SkeletonModifier3D
## Poe o corpo na pose de quem travou: em pe dobrado no meio, ou sentado encostado na parede.
## Quando leva tiro ou pancada o corpo da um tranco (mola) e a mao vai devagar pra ferida.

var sentado := false
var deitado := false             ## quem ja esta no chao: so o tranco, a pose vem da animacao
var fundura := 1.0               ## o quanto dobrou
var poses := {}                  ## pose final de cada osso, pra queda comecar exatamente dela
var _t := randf() * 10.0

# ---- tranco
const MOLA := 95.0
const FREIO := 9.5
var _giro := Vector3.ZERO        ## quanto o tronco esta torcido agora (eixo vezes angulo)
var _vel := Vector3.ZERO
var _dor := 0.0                  ## 1 logo depois do tiro, some em alguns segundos
var _curvado := 0.0
var _lado := 1.0                 ## que mao vai pra ferida
var _passo := 1.0                ## 0 a 1: o passo em falso
var _ferida := Vector3(0, 1.05, 0.1)

## dir e onde: no espaco do esqueleto. forca 1 = tiro de pistola
func tranco(dir: Vector3, onde: Vector3, forca := 1.0) -> void:
	var braco := onde - Vector3(0, 0.95, 0)
	var eixo := braco.cross(dir)
	if eixo.length() < 0.12:                     # bala no meio do corpo: dobra pro lado do tiro
		eixo = Vector3.UP.cross(dir) * 0.30
	_vel += (eixo.limit_length(0.42) * 21.0 + Vector3(0, dir.x * braco.z - dir.z * braco.x, 0) * 14.0) * forca
	_dor = 1.0
	_lado = 1.0 if onde.x > 0.0 else -1.0
	_ferida = onde
	_passo = 0.0

func _process_modification_with_delta(delta: float) -> void:
	_t += delta
	var sk := get_skeleton()
	if sk == null:
		return
	var h := minf(delta, 0.05)
	for i in 2:
		_vel += (-_giro * MOLA - _vel * FREIO) * h * 0.5
		_giro += _vel * h * 0.5
	_giro = _giro.limit_length(0.62)
	_passo = minf(1.0, _passo + h / 0.55)
	_dor = move_toward(_dor, 0.0, h / 7.0)
	_curvado = lerpf(_curvado, smoothstep(0.0, 0.35, _dor), 1.0 - exp(-4.0 * h))
	if not deitado:
		_posar(sk)
	_sacudir(sk)
	for i in sk.get_bone_count():
		poses[i] = sk.get_bone_global_pose(i)

## A torcao se espalha pela coluna e chega na cabeca com atraso
func _sacudir(sk: Skeleton3D) -> void:
	var a := _giro.length()
	if a > 0.002:
		var e := _giro / a
		for n: Array in [["Abdomen", 0.30], ["Torso", 0.38], ["Chest", 0.32], ["Neck", -0.18], ["Head", -0.42]]:
			var b := sk.find_bone(n[0])
			if b >= 0:
				_girar(sk, b, Quaternion(e, a * n[1] * (0.7 if deitado else 1.0)))
		for l: String in ["L", "R"]:
			_girar(sk, sk.find_bone("UpperArm." + l), Quaternion(e, -a * 0.55))
			_girar(sk, sk.find_bone("LowerArm." + l), Quaternion(e, -a * 0.5))
	if deitado or _curvado < 0.02:
		return
	# a mao procura a ferida
	var l := "L" if _lado > 0.0 else "R"
	var peito := sk.get_bone_global_pose(sk.find_bone("Torso"))
	var alvo := peito.origin + peito.basis.orthonormalized() * Vector3(_lado * 0.05, clampf(_ferida.y - 1.15, -0.16, 0.12), 0.17)
	var ombro := sk.get_bone_global_pose(sk.find_bone("UpperArm." + l)).origin
	var reta := (alvo - ombro).normalized()
	var fora := Vector3(_lado, -0.35, 0.1)
	var cot := sk.get_bone_global_pose(sk.find_bone("LowerArm." + l)).origin
	_apontar(sk, "UpperArm." + l, "LowerArm." + l, (cot - ombro).normalized().slerp((reta * 0.55 + fora * 0.75).normalized(), _curvado))
	cot = sk.get_bone_global_pose(sk.find_bone("LowerArm." + l)).origin
	var mao := sk.get_bone_global_pose(sk.find_bone("Wrist." + l)).origin
	_apontar(sk, "LowerArm." + l, "Wrist." + l, (mao - cot).normalized().slerp((alvo - cot).normalized(), _curvado))

func _posar(sk: Skeleton3D) -> void:
	var respira := sin(_t * (0.9 + 2.6 * _curvado)) * (0.018 + 0.02 * _curvado)
	var fundura := self.fundura + 0.28 * _curvado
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
		# passo em falso: um joelho sobe e desce, depois o outro segura
		var p1 := sin(clampf(_passo * 2.0, 0.0, 1.0) * PI) * 0.55
		var p2 := sin(clampf(_passo * 2.0 - 0.9, 0.0, 1.0) * PI) * 0.4
		var pl := p1 if _lado < 0.0 else p2
		var pr := p2 if _lado < 0.0 else p1
		_perna(sk, "L", Vector3(0.1, -0.93, 0.3 + pl), Vector3(0.03, -1.0, -0.12 - pl))
		_perna(sk, "R", Vector3(-0.1, -0.95, 0.24 + pr), Vector3(-0.04, -1.0, -0.06 - pr))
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
