class_name ModSaque
extends SkeletonModifier3D
## Guardar e sacar. A mao leva a arma ate o lugar dela no corpo e so ai solta: comprida vai pras costas, presa na bandoleira;
## curta entra por dentro do casaco, debaixo do braco esquerdo; facao vai pra tras do quadril. Sacar e o caminho de volta.

signal som(nome: String, volume: float, tom: float)

const GUARDA := {"longa": 0.78, "curta": 0.30, "lamina": 0.32}
const SACA := {"longa": 0.66, "curta": 0.28, "lamina": 0.30}

## A volta que a comprida da ate as costas, com o corpo em pe e de frente pra +Z: [cabo, pra onde aponta o cano, lado direito da arma, cotovelo].
## A primeira vaga vai por cima da cabeca e desce atras do ombro direito. A segunda vai por fora do quadril, cano pra cima, e cruza com a outra.
const VOLTA := [
	[
		[Vector3(-0.36, 1.46, 0.34), Vector3(0.0, 0.72, 0.69), Vector3(-1.0, 0.0, 0.0), Vector3(-0.55, -0.75, 0.1)],
		[Vector3(-0.40, 1.86, 0.06), Vector3(0.10, 0.94, -0.32), Vector3(-0.96, 0.0, -0.10), Vector3(-0.85, -0.10, 0.45)],
		[Vector3(-0.30, 1.80, -0.27), Vector3(0.26, 0.10, -0.96), Vector3(-0.72, -0.65, -0.20), Vector3(-0.60, 0.55, 0.60)],
	],
	[
		[Vector3(-0.42, 1.36, 0.26), Vector3(0.0, 0.88, 0.47), Vector3(-1.0, 0.0, 0.0), Vector3(-0.5, -0.8, -0.2)],
		[Vector3(-0.52, 1.20, -0.06), Vector3(-0.05, 0.99, 0.06), Vector3(-0.90, 0.0, 0.35), Vector3(-0.55, -0.3, -0.75)],
		[Vector3(-0.40, 1.12, -0.34), Vector3(0.22, 0.95, -0.10), Vector3(-0.35, 0.0, 0.93), Vector3(-0.55, -0.1, -0.85)],
	],
]

var mira: ModMira
var boneco: Boneco
var costas: Array[Arma] = [null, null]      ## o que esta pendurado: 0 no ombro direito, 1 cruzada por cima
var correia: MeshInstance3D
var _peito: BoneAttachment3D
var _fundo := -0.15
var _fase := 0                    ## 0 nada, 1 guardando, 2 sacando
var _u := 0.0                     ## 0 na mao, 1 no lugar
var _vem := ["", false]
var _pressa := 1.0
var _ajeita: Array = []           ## arma que acabou de ser solta: [no, transform de onde saiu, tempo]

func preparar(corpo: MeshInstance3D, nome: String) -> void:
	var sk := get_skeleton()
	_peito = BoneAttachment3D.new()
	_peito.bone_name = "Chest"
	sk.add_child(_peito)
	var c := Correia.de(nome, corpo, sk)
	if c.is_empty():
		return
	_fundo = c[1]
	correia = MeshInstance3D.new()
	correia.name = "Correia"
	correia.mesh = c[0]
	correia.skin = corpo.skin
	correia.extra_cull_margin = 1.0
	correia.layers = corpo.layers
	correia.visible = false
	sk.add_child(correia)
	correia.skeleton = correia.get_path_to(sk)

func mexendo() -> bool:
	return _fase != 0

## Onde a arma mora, no esqueleto em repouso, presa ao osso do peito
func _lugar(tipo: String, vaga: int, esquerda := false) -> Transform3D:
	var sk := get_skeleton()
	var volta := sk.get_bone_global_rest(sk.find_bone("Chest")).affine_inverse()
	var f: Dictionary = Armas.T[tipo]
	if f.get("longa", false):
		var cano := Vector3(0.50, -0.866 if vaga == 0 else 0.866, 0.0).normalized()
		var z := Vector3(0, 0, 1)
		return volta * Transform3D(Basis(cano, z.cross(cano), z), Vector3(-0.10, 1.42, _fundo - 0.035) if vaga == 0 else Vector3(-0.17, 1.12, _fundo - 0.09))
	if f.get("lamina", false):
		var cano := Vector3(0.80, -0.60, 0.05).normalized()
		var z := Vector3(0, 0, -1)
		return volta * Transform3D(Basis(cano, z.cross(cano), z).orthonormalized(), Vector3(-0.12, 1.04, _fundo + 0.01))
	# debaixo do braco oposto, cano pra baixo e pra tras
	var l := -1.0 if esquerda else 1.0
	var cano := Vector3(0.10 * l, -0.93, -0.35).normalized()
	var z := Vector3(l, 0.10, 0.0).normalized() * -1.0
	var y := z.cross(cano).normalized()
	return volta * Transform3D(Basis(cano, y, cano.cross(y)).orthonormalized(), Vector3(0.125 * l, 1.27, 0.115))

static func _classe(tipo: String) -> String:
	var f: Dictionary = Armas.T.get(tipo, {})
	return "longa" if f.get("longa", false) else "lamina" if f.get("lamina", false) else "curta"

## Quais armas compridas ele carrega sem estar com elas na mao, da mais usada pra menos
func pendurar(quais: Array) -> void:
	if _peito == null:
		return
	var quer := quais.slice(0, 2)
	var tem: Array[String] = []
	for v in 2:
		if costas[v] and costas[v].tipo not in quer:
			costas[v].queue_free()
			costas[v] = null
		elif costas[v]:
			tem.append(costas[v].tipo)
	for t: String in quer:
		if t in tem:
			continue
		var v := 0 if costas[0] == null else 1
		if costas[v] == null:
			costas[v] = Arma.nova(t)
			_peito.add_child(costas[v])
			costas[v].transform = _lugar(t, v)
	if correia:
		correia.visible = costas[0] != null or costas[1] != null or _classe(boneco.arma_tipo) == "longa" and boneco.arma_tipo != ""

## Troca com a animacao inteira. Devolve quanto tempo leva
func trocar(para: String, dupla: bool, pressa := 1.0) -> float:
	_vem = [para, dupla]
	_pressa = pressa
	var de := boneco.arma_tipo
	if _fase == 2:
		_fase = 1             # mudou de ideia com a arma saindo: volta com ela de onde estiver
	elif _fase == 0:
		_fase = 1
		_u = 0.0
	if de == "":
		_chegou()
	else:
		som.emit("mergulho", -19.0, 1.5)
	return falta()

func falta() -> float:
	var t := 0.0
	if _fase == 1:
		t += (1.0 - _u) * float(GUARDA[_classe(boneco.arma_tipo)])
		if _vem[0] != "":
			t += SACA[_classe(_vem[0])]
	elif _fase == 2:
		t += _u * float(SACA[_classe(boneco.arma_tipo)])
	return t / _pressa

func largar() -> void:
	_fase = 0
	_u = 0.0

## A arma da mao chegou no lugar: solta uma, pega a outra
func _chegou() -> void:
	var de := boneco.arma_tipo
	if de != "" and _classe(de) == "longa" and is_instance_valid(boneco.pistola) and _peito:
		var v := 0 if costas[0] == null or costas[0].tipo == de else 1 if costas[1] == null or costas[1].tipo == de else 0
		if costas[v]:
			costas[v].queue_free()
		costas[v] = Arma.nova(de)
		_peito.add_child(costas[v])
		costas[v].transform = _peito.global_transform.affine_inverse() * boneco.pistola.global_transform
		_ajeita = [costas[v], costas[v].transform, 0.0, _lugar(de, v)]
		som.emit("pegar_arma", -10.0, 0.8)
	var t: String = _vem[0]
	boneco.empunhar(t, _vem[1])
	if t == "":
		largar()
		return
	for v in 2:
		if costas[v] and costas[v].tipo == t:
			costas[v].queue_free()
			costas[v] = null
	if correia and _classe(t) == "longa":
		correia.visible = true
	_fase = 2
	_u = 1.0
	som.emit("pegar_arma", -8.0, 1.0 if _classe(t) == "longa" else 1.2)

func _process(delta: float) -> void:
	if not _ajeita.is_empty():
		_ajeita[2] += delta * 7.0
		if not is_instance_valid(_ajeita[0]):
			_ajeita = []
		else:
			(_ajeita[0] as Node3D).transform = (_ajeita[1] as Transform3D).interpolate_with(_ajeita[3], smoothstep(0.0, 1.0, _ajeita[2]))
			if _ajeita[2] >= 1.0:
				_ajeita = []
	if _fase == 1:
		_u += delta * _pressa / float(GUARDA[_classe(boneco.arma_tipo)])
		if _u >= 1.0:
			_u = 1.0
			_chegou()
	elif _fase == 2:
		_u -= delta * _pressa / float(SACA[_classe(boneco.arma_tipo)])
		if _u <= 0.0:
			largar()

func _process_modification_with_delta(_delta: float) -> void:
	if _fase == 0 or not is_instance_valid(boneco.pistola) or _peito == null:
		return
	var tipo := boneco.arma_tipo
	var c := _classe(tipo)
	mira.por_dentro = true
	# sai devagar da mira e chega firme no lugar (e o contrario na saida)
	var k := smoothstep(0.0, 1.0, _u)
	_levar(mira._braco, mira.osso_arma, boneco.pistola, _lugar(tipo, _vaga(tipo)), k, c, 1.0, _vaga(tipo))
	if boneco.pistola_e:
		_levar(mira._braco_e, mira._mao_e, boneco.pistola_e, _lugar(tipo, 0, true), k, c, -1.0)
	var some := c != "longa" and k > 0.93
	boneco.pistola.visible = not some
	if boneco.pistola_e:
		boneco.pistola_e.visible = not some
	# a esquerda solta a arma comprida no comeco do caminho e abre o casaco na curta
	if c == "longa" and k > 0.0:
		var sk := get_skeleton()
		var chest := sk.get_bone_global_pose(sk.find_bone("Chest"))
		var baixo := chest * Vector3(0.0, 0.0, 0.0) + Vector3(0.27, -0.30, 0.16)
		var pulso := sk.get_bone_global_pose(mira._pulso_e)
		mira._dois_ossos(sk, mira._sup_e, mira._ant_e, mira._pulso_e, baixo, Vector3(0.5, -0.4, -0.7), smoothstep(0.12, 0.60, k))
		pulso.origin = sk.get_bone_global_pose(mira._pulso_e).origin
		sk.set_bone_global_pose(mira._pulso_e, pulso)
	mira.por_dentro = false
	for q: int in [mira._braco[0], mira._braco[1], mira._braco[2], mira.osso_arma, mira._sup_e, mira._ant_e, mira._braco_e[2], mira._mao_e]:
		mira.poses[q] = get_skeleton().get_bone_global_pose(q)

func _vaga(tipo: String) -> int:
	return 0 if costas[0] == null or costas[0].tipo == tipo else 1 if costas[1] == null or costas[1].tipo == tipo else 0

func _levar(braco: Array[int], mao: int, arma: Arma, lugar: Transform3D, k: float, classe: String, lado: float, vaga := 0) -> void:
	var sk := get_skeleton()
	var agora := sk.get_bone_global_pose(mao) * arma.transform
	var la := sk.get_bone_global_pose(sk.find_bone("Chest")) * lugar
	if classe == "longa":
		_dar_a_volta(sk, braco, agora, la, k, vaga)
		return
	var q := Quaternion(agora.basis.orthonormalized()).slerp(Quaternion(la.basis.orthonormalized()), k)
	# por cima do ombro, por fora do peito: nunca em linha reta por dentro do corpo
	var arco := sin(k * PI)
	var desvio := Vector3(-0.02 * lado, 0.02, 0.13) if classe == "curta" else Vector3(-0.22 * lado, -0.02, 0.02)
	var quer := Transform3D(Basis(q), agora.origin.lerp(la.origin, k) + desvio * arco)
	var pulso := quer * (agora.affine_inverse() * sk.get_bone_global_pose(braco[2]))
	var polo := Vector3(-0.8 * lado, -0.35, 0.35) if classe == "curta" else Vector3(-0.8 * lado, -0.1, -0.6)
	polo = Vector3(-0.35 * lado, -0.9, 0.0).lerp(polo, k)
	mira._dois_ossos(sk, braco[0], braco[1], braco[2], pulso.origin, polo, 1.0)
	pulso.origin = sk.get_bone_global_pose(braco[2]).origin
	pulso.basis = pulso.basis.orthonormalized()
	sk.set_bone_global_pose(braco[2], pulso)

## A arma comprida passa por fora do corpo inteiro, ponto por ponto, sem cortar caminho pelo pescoco
func _dar_a_volta(sk: Skeleton3D, braco: Array[int], agora: Transform3D, la: Transform3D, k: float, vaga: int) -> void:
	var peito := sk.find_bone("Chest")
	var corpo := sk.get_bone_global_pose(peito) * sk.get_bone_global_rest(peito).affine_inverse()
	var onde: Array[Vector3] = [agora.origin]
	var giros: Array[Quaternion] = [Quaternion(agora.basis.orthonormalized())]
	var polos: Array[Vector3] = [Vector3(-0.35, -0.9, 0.0)]
	for p: Array in VOLTA[vaga]:
		var x: Vector3 = (p[1] as Vector3).normalized()
		var y: Vector3 = (p[2] as Vector3).cross(x).normalized()
		onde.append(corpo * (p[0] as Vector3))
		giros.append(Quaternion((corpo.basis * Basis(x, y, x.cross(y))).orthonormalized()))
		polos.append(corpo.basis * (p[3] as Vector3))
	onde.append(la.origin)
	giros.append(Quaternion(la.basis.orthonormalized()))
	polos.append(corpo.basis * (Vector3(-0.42, 0.85, 0.40) if vaga == 0 else Vector3(-0.60, 0.05, -0.80)))
	var n := onde.size() - 1
	var x := clampf(k, 0.0, 1.0) * n
	var i := mini(int(x), n - 1)
	var w := x - i
	var antes := maxi(i - 1, 0)
	var depois := mini(i + 2, n)
	var quer := Transform3D(Basis(giros[i].slerp(giros[i + 1], w)), onde[i].cubic_interpolate(onde[i + 1], onde[antes], onde[depois], w))
	var pulso := quer * (agora.affine_inverse() * sk.get_bone_global_pose(braco[2]))
	mira._dois_ossos(sk, braco[0], braco[1], braco[2], pulso.origin, polos[i].lerp(polos[i + 1], w), 1.0)
	pulso.origin = sk.get_bone_global_pose(braco[2]).origin
	pulso.basis = pulso.basis.orthonormalized()
	sk.set_bone_global_pose(braco[2], pulso)
