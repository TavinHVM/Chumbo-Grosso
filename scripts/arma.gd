class_name Arma
extends Node3D
## Qualquer arma na mao, no chao ou no icone. Mesmo jeito de segurar pra todas: X pro cano, Y pra cima, origem no alto do cabo.

var tipo := "pistola"
var _pistola: Pistola
var _move: Node3D            ## a peca que anda: tambor, bomba ou ferrolho
var _recuo := 0.0
var _gira := 0.0
var _bomba := 0.0

static func nova(t: String) -> Arma:
	var a := Arma.new()
	a.tipo = t
	return a

func _ready() -> void:
	if tipo == "pistola":
		_pistola = Pistola.new()
		add_child(_pistola)
		return
	var esc := Transform3D(Basis.from_scale(Vector3.ONE * 0.1), Vector3.ZERO)
	Cenario.por_peca(self, "arma_" + tipo, esc, "objetos")
	_move = Node3D.new()
	add_child(_move)
	Cenario.por_peca(_move, {"revolver": "arma_revolver_tambor", "doze": "arma_doze_bomba", "metralha": "arma_metralha_ferrolho"}[tipo], esc, "objetos")
	if tipo == "revolver":
		_move.position = Vector3(0, 0.0352, 0)

func boca() -> Vector3:
	return Armas.T[tipo]["boca"]

func janela() -> Vector3:
	return Pistola.JANELA if tipo == "pistola" else Vector3(0.08, 0.055, 0.02)

func atirou(ultima: bool) -> void:
	if _pistola:
		_pistola.atirou(ultima)
	_recuo = 1.0
	_gira += TAU / 6.0
	_bomba = 1.0

func recarregou() -> void:
	if _pistola:
		_pistola.recarregou()

func _process(delta: float) -> void:
	if _move == null:
		return
	_recuo = move_toward(_recuo, 0.0, delta * 14.0)
	match tipo:
		"revolver":
			_move.rotation.x = lerp_angle(_move.rotation.x, _gira, 1.0 - exp(-24.0 * delta))
		"doze":
			_bomba = move_toward(_bomba, 0.0, delta * 1.6)
			# espera o estouro passar, puxa e volta
			_move.position.x = -0.075 * sin(clampf((0.78 - _bomba) / 0.62, 0.0, 1.0) * PI)
		"metralha":
			_move.position.x = -0.035 * _recuo
