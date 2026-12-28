class_name Pistola
extends Node3D
## Pistola .45: armacao, ferrolho que recua e cao que arma (ferramentas/obj_armas.py). X aponta pro cano, Y pra cima.

const BOCA := Vector3(0.197, 0.047, 0.0)
const JANELA := Vector3(0.085, 0.056, 0.014)

var _ferrolho: Node3D
var _cao: Node3D
var _recuo := 0.0
var _preso := false
var puxado := 0.0

func _ready() -> void:
	var xf := Transform3D(Basis.from_scale(Vector3.ONE * Arma.ESCALA), Vector3.ZERO)
	Cenario.por_peca(self, "arma_pistola", xf, "objetos")
	_ferrolho = Node3D.new()
	add_child(_ferrolho)
	Cenario.por_peca(_ferrolho, "arma_pistola_ferrolho", xf, "objetos")
	_cao = Node3D.new()
	add_child(_cao)
	Cenario.por_peca(_cao, "arma_pistola_cao", xf, "objetos")
	_cao.position = Vector3(-0.026, 0.036, 0)

func atirou(ultima: bool) -> void:
	_recuo = 1.0
	_preso = ultima

func recarregou() -> void:
	_preso = false

func _process(delta: float) -> void:
	_recuo = move_toward(_recuo, 0.75 if _preso else 0.0, delta * 13.0)
	_ferrolho.position.x = -0.036 * maxf(_recuo, puxado)
	_cao.rotation.z = 0.75 * _recuo
