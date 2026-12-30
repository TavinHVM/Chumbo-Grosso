class_name Arma
extends Node3D
## Qualquer arma na mao, no chao ou no icone. Mesmo jeito de segurar pra todas: X pro cano, Y pra cima, origem no alto do cabo.

const PASTA := "res://assets/armas/"
const MOVE := {"revolver": "tambor", "doze": "bomba", "metralha": "ferrolho"}
## o que veio pronto ja esta em metros; o que saiu da forja esta dez vezes maior
const PRONTAS := ["pistola", "awm", "machete"]
const EIXO := {"revolver": Vector3(0, 0.0352, 0), "awm": Vector3(0.097, 0.061, 0)}
const CAO := Vector3(-0.037, 0.0305, 0)
static var _mats := {}
static var _malhas := {}           ## abrir o arquivo da arma a cada peca custava caro na hora de sacar

var tipo := "pistola"
var _ficha: Dictionary
var _move: Node3D            ## a peca que anda: tambor, bomba ou ferrolho
var _cao: Node3D
var _gatilho: Node3D
var _eixo := Vector3.ZERO    ## onde a peca gira
var _pente: Node3D
var _recuo := 0.0
var _preso := false          ## pistola sem bala: o ferrolho fica atras
var _gira := 0.0
var _bomba := 0.0
var aberto := 0.0            ## recarga: tambor pra fora
var puxado := 0.0            ## recarga: ferrolho pra tras

static func nova(t: String) -> Arma:
	var a := Arma.new()
	a.tipo = t
	return a

static func _material(nome: String) -> Material:
	if _mats.has(nome):
		return _mats[nome]
	if nome == "lente":
		var v := StandardMaterial3D.new()
		v.albedo_color = Color(0.03, 0.05, 0.09)
		v.metallic = 0.9
		v.roughness = 0.06
		_mats[nome] = v
		return v
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/objeto.gdshader")
	m.set_shader_parameter("cor_tex", load(PASTA + "tex/%s.jpg" % nome))
	m.set_shader_parameter("normal_tex", load(PASTA + "tex/%s_n.jpg" % nome))
	m.set_shader_parameter("orm_tex", load(PASTA + "tex/%s_r.jpg" % nome))
	_mats[nome] = m
	return m

## Uma peca da arma, pelo nome que tem no arquivo
static func peca(t: String, qual: String) -> MeshInstance3D:
	if not _malhas.has(t):
		_malhas[t] = {}
		var cena := (load(PASTA + t + ".glb") as PackedScene).instantiate()
		for q: MeshInstance3D in cena.find_children("*", "MeshInstance3D", true, false):
			_malhas[t][String(q.name)] = q.mesh
		cena.free()
	var m: MeshInstance3D
	if _malhas[t].has(qual):
		m = MeshInstance3D.new()
		m.mesh = _malhas[t][qual]
		m.material_override = _material("awm_luneta" if t == "awm" and qual in ["luneta", "pano"] else "lente" if qual == "lente" else t)
		if t not in PRONTAS:
			m.scale = Vector3.ONE * 0.1
	return m

func _por(qual: String, pai: Node3D, desl := Vector3.ZERO) -> void:
	var m := peca(tipo, qual)
	if m:
		m.position = desl
		pai.add_child(m)

func _no(onde := Vector3.ZERO) -> Node3D:
	var n := Node3D.new()
	n.position = onde
	add_child(n)
	return n

func _ready() -> void:
	_ficha = Armas.T[tipo]
	_por("corpo", self)
	for q: String in ["luneta", "lente", "pano"] if tipo == "awm" else []:
		_por(q, self)
	if tipo == "pistola":
		_cao = _no(CAO)
		_por("cao", _cao)
		_gatilho = _no()
		_por("gatilho", _gatilho)
	if _ficha.get("jeito", "") == "pente" and tipo != "awm":
		_pente = _no()
		_por("pente", _pente)
	if _ficha.has("anda"):
		_eixo = EIXO.get(tipo, Vector3.ZERO)
		_move = _no(_eixo)
		_por(MOVE.get(tipo, "move"), _move, Vector3.ZERO if tipo in ["revolver", "awm"] else -_eixo)

## So o pente (ou o cartucho), pra ficar na mao esquerda ou cair no chao
static func municao(t: String) -> Node3D:
	var j: String = Armas.T[t]["jeito"]
	var n := Node3D.new()
	if j in ["tambor", "tubo"]:
		Cenario.por_peca(n, "arma_bala38" if j == "tambor" else "arma_cartucho", Transform3D(Basis.from_scale(Vector3.ONE * 0.1), Vector3.ZERO), "objetos")
	else:
		n.add_child(peca(t, "pente"))
	return n

func boca() -> Vector3:
	return _ficha.get("boca", Armas.T[tipo]["boca"])

func janela() -> Vector3:
	return Armas.T[tipo].get("janela", Vector3(0.08, 0.055, 0.02))

func atirou(ultima: bool) -> void:
	_preso = ultima and tipo in ["pistola", "aguia"]
	_recuo = 1.0
	_gira += TAU / 6.0
	_bomba = 1.0

func recarregou() -> void:
	_preso = false

func mostrar_pente(sim: bool) -> void:
	if _pente:
		_pente.visible = sim

func _process(delta: float) -> void:
	if _move == null:
		return
	_recuo = move_toward(_recuo, 0.8 if _preso else 0.0, delta * 14.0)
	if _cao:
		_cao.rotation.z = 0.95 * maxf(_recuo, puxado)
	var curso: float = _ficha.get("curso", 0.0)
	match _ficha["anda"]:
		"tambor":
			_move.rotation.x = lerp_angle(_move.rotation.x, _gira, 1.0 - exp(-24.0 * delta))
			_move.position = _eixo + Vector3(0, -0.012, -0.034) * aberto
		"bomba":
			_bomba = move_toward(_bomba, 0.0, delta * 1.6)
			# espera o estouro passar, puxa e volta
			_move.position.x = -curso * maxf(puxado, sin(clampf((0.78 - _bomba) / 0.62, 0.0, 1.0) * PI))
		"ferrolho":
			var q := puxado
			if tipo == "awm":
				_bomba = move_toward(_bomba, 0.0, delta * 1.05)
				q = maxf(q, sin(clampf((0.72 - _bomba) / 0.55, 0.0, 1.0) * PI))
				_move.rotation.x = -1.0 * smoothstep(0.0, 0.35, q)
				_move.position.x = _eixo.x - curso * smoothstep(0.35, 1.0, q)
			else:
				_move.position.x = -curso * q
		"recuo":
			_move.position.x = -curso * maxf(_recuo, puxado)
