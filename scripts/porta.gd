class_name Porta
extends AnimatableBody3D
## Porta de dobradica: abre pro lado contrario de quem encosta. Trancada so abre quando a fase manda.

signal abriu

var peca := "porta_verde"
var larg := 1.12
var alto := 2.18
var trancada := false
var _aberta := false
var _base := 0.0
var _conta := 0

func _ready() -> void:
	sync_to_physics = false
	collision_layer = 1
	_base = rotation.y
	Cenario.por_peca(self, peca, Transform3D.IDENTITY, "estacao_pecas")
	Obra.colisor(self, Vector3(larg, alto, 0.06), Vector3(larg * 0.5, alto * 0.5, 0))

func _physics_process(_d: float) -> void:
	_conta += 1
	if _aberta or trancada or _conta % 5 != 0:
		return
	var meio := global_transform * Vector3(larg * 0.5, 0, 0)
	for n: Node3D in get_tree().get_nodes_in_group("abre_porta") + get_tree().get_nodes_in_group("capangas"):
		var parado := n is Capanga and (n as Capanga).estado == Capanga.Estado.FOLGADO
		if not parado and n.global_position.distance_to(meio) < 1.15:
			abrir(n.global_position)
			return

func abrir(de: Vector3) -> void:
	if _aberta:
		return
	_aberta = true
	trancada = false
	var lado := signf((global_transform.affine_inverse() * de).z)
	Som.em("porta", global_position + Vector3.UP, -2.0)
	var t := create_tween()
	t.tween_property(self, "rotation:y", _base + 1.75 * (lado if lado != 0.0 else 1.0), 0.42).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	abriu.emit()
