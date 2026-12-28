class_name Arma
extends Node3D
## Qualquer arma na mao, no chao ou no icone. Mesmo jeito de segurar pra todas: X pro cano, Y pra cima, origem no alto do cabo.

const ESCALA := 0.1
const MOVE := {"revolver": "arma_revolver_tambor", "doze": "arma_doze_bomba", "metralha": "arma_metralha_ferrolho"}

var tipo := "pistola"
var _ficha: Dictionary
var _pistola: Pistola
var _move: Node3D            ## a peca que anda: tambor, bomba ou ferrolho
var _eixo := Vector3.ZERO    ## onde a peca gira
var _pente: Node3D
var _recuo := 0.0
var _gira := 0.0
var _bomba := 0.0
var aberto := 0.0            ## recarga: tambor pra fora
var puxado := 0.0            ## recarga: ferrolho pra tras

static func nova(t: String) -> Arma:
	var a := Arma.new()
	a.tipo = t
	return a

static func _xf(o := Vector3.ZERO) -> Transform3D:
	return Transform3D(Basis.from_scale(Vector3.ONE * ESCALA), o)

func _ready() -> void:
	_ficha = Armas.T[tipo]
	if tipo == "pistola":
		_pistola = Pistola.new()
		add_child(_pistola)
		return
	Cenario.por_peca(self, "arma_" + tipo, _xf(), "objetos")
	if _ficha.get("jeito", "") == "pente":
		_pente = Node3D.new()
		add_child(_pente)
		Cenario.por_peca(_pente, "arma_%s_pente" % tipo, _xf(), "objetos")
	if _ficha.has("anda"):
		_move = Node3D.new()
		add_child(_move)
		if tipo == "revolver":
			_eixo = Vector3(0, 0.0352, 0)
		elif tipo == "awm":
			_eixo = Vector3(0, 0.063, 0)
		Cenario.por_peca(_move, MOVE.get(tipo, "arma_%s_move" % tipo), _xf(Vector3.ZERO if tipo == "revolver" else -_eixo), "objetos")
		_move.position = _eixo

## So o pente (ou o cartucho), pra ficar na mao esquerda ou cair no chao
static func municao(t: String) -> Node3D:
	var n := Node3D.new()
	var j: String = Armas.T[t]["jeito"]
	Cenario.por_peca(n, "arma_bala38" if j == "tambor" else "arma_cartucho" if j == "tubo" else "arma_%s_pente" % t, _xf(), "objetos")
	return n

func boca() -> Vector3:
	return _ficha.get("boca", Armas.T[tipo]["boca"])

func janela() -> Vector3:
	return Armas.T[tipo].get("janela", Vector3(0.08, 0.055, 0.02))

func atirou(ultima: bool) -> void:
	if _pistola:
		_pistola.atirou(ultima)
	_recuo = 1.0
	_gira += TAU / 6.0
	_bomba = 1.0

func recarregou() -> void:
	if _pistola:
		_pistola.recarregou()

func mostrar_pente(sim: bool) -> void:
	if _pente:
		_pente.visible = sim

func _process(delta: float) -> void:
	if _pistola:
		_pistola.puxado = puxado
	if _move == null:
		return
	_recuo = move_toward(_recuo, 0.0, delta * 14.0)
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
				_move.position.x = -curso * smoothstep(0.35, 1.0, q)
			else:
				_move.position.x = -curso * q
		"recuo":
			_move.position.x = -curso * maxf(_recuo, puxado)
