class_name ArmaSolta
extends RigidBody3D
## Arma caida no chao. Quem passa por cima leva.

var tipo := "pistola"
var fixa := false               ## posta pela fase: nao some com o tempo
var _idade := 0.0

func _ready() -> void:
	add_to_group("armas_soltas")
	mass = 1.2
	collision_layer = 0
	collision_mask = 1
	continuous_cd = true
	angular_damp = 2.0
	var a := Arma.nova(tipo)
	add_child(a)
	var longa: bool = Armas.T[tipo]["longa"]
	Obra.colisor(self, Vector3(0.62 if longa else 0.2, 0.12, 0.05), Vector3(0.05, 0.0, 0))

func _physics_process(delta: float) -> void:
	_idade += delta
	if _idade < 0.5:
		return
	var f := get_tree().current_scene as Fase
	if f == null or f.jogador == null or f.jogador.estado == Jogador.Estado.MORTO or not f.jogador.ativo:
		return
	var d := f.jogador.global_position - global_position
	if Vector2(d.x, d.z).length() < 0.85 and absf(d.y) < 1.3:
		f.tela.recado(f.jogador.pegar_arma(tipo, 0))
		queue_free()
	elif _idade > 90.0 and not fixa:
		queue_free()
