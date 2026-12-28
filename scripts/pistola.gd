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

	_acabamento(self)

## Parafusos de fenda e arruela sobre a tala, em vez de ficarem enterrados na madeira.
static func _acabamento(pai: Node3D) -> void:
	var m := Miudezas.new()
	for lado: float in [-1.0, 1.0]:
		for p: Vector2 in [Vector2(-0.012, 0.001), Vector2(-0.026, -0.058)]:
			var pos := Vector3(p.x, p.y, lado * 0.0166)
			m.lata(pos, 0.0044, 0.0008, "86673d", -1, 0.28, Vector3(90, 0, 0))
			m.lata(pos + Vector3(0, 0, lado * 0.0005), 0.0032, 0.001, "605e56", 0.003, 0.25, Vector3(90, 0, 0))
			m.caixa(pos + Vector3(0, 0, lado * 0.0011), Vector3(0.0053, 0.00086, 0.0003), "1f1a14", Vector3(0, 0, 23 if p.y > 0 else -17))
	m.fechar(pai)

func atirou(ultima: bool) -> void:
	_recuo = 1.0
	_preso = ultima

func recarregou() -> void:
	_preso = false

func _process(delta: float) -> void:
	_recuo = move_toward(_recuo, 0.75 if _preso else 0.0, delta * 13.0)
	_ferrolho.position.x = -0.036 * maxf(_recuo, puxado)
	_cao.rotation.z = 0.75 * _recuo
