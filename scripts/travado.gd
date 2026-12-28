class_name Travado
extends Node3D
## Gente parada: quem o Caroco travou, e quem so esta ali. Sente bala e pancada como qualquer um, mas nao conta ponto.

enum Jeito { EM_PE, SENTADO, CAIDO, NORMAL }

var jeito := Jeito.EM_PE
var tipo := 0
var corpo := ""          ## nome do modelo, quando nao e um dos comuns
var boneco: Boneco
var vida := 45.0
var importante := ""     ## se morrer, a fase acaba com esta frase
var morto := false
var _mod: ModTravado

signal caiu(quem: Travado)

func _ready() -> void:
	add_to_group("parados")
	boneco = Boneco.new()
	add_child(boneco)
	boneco.montar(corpo if corpo != "" else Capanga.TIPOS[tipo % Capanga.TIPOS.size()], self, 1 << 2, Color.WHITE if corpo != "" else [Color("8f8a80"), Color("a39a8c"), Color("77706a")].pick_random())
	boneco.empunhar("")
	boneco.arvore.active = false
	boneco.mira.active = false
	var ap := boneco.modelo.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if jeito == Jeito.CAIDO:
		ap.play("Death")
		ap.seek(ap.get_animation("Death").length - 0.01, true)
		ap.pause()
		return
	ap.play("Idle_Neutral", -1, 0.35 if jeito != Jeito.NORMAL else 0.8)
	if jeito == Jeito.NORMAL:
		return
	var m := ModTravado.new()
	_mod = m
	m.sentado = jeito == Jeito.SENTADO
	m.fundura = randf_range(0.82, 1.15)
	boneco.esqueleto.add_child(m)
	if jeito == Jeito.EM_PE:
		var c := StaticBody3D.new()
		c.name = "Corpo"
		c.collision_layer = 1 << 3
		add_child(c)
		Obra.colisor(c, Vector3(0.45, 1.5, 0.5), Vector3(0, 0.75, 0.15))

func levar_tiro(dano: float, parte: String, osso: String, onde: Vector3, dir: Vector3) -> void:
	if morto:
		return
	vida -= dano * (4.0 if parte == "cabeca" else 1.0)
	Som.em("carne", onde, -2.0)
	if vida <= 0.0:
		_morrer(osso, dir)

func levar_golpe(dano: float, dir: Vector3) -> void:
	if morto:
		return
	vida -= dano
	if vida <= 0.0:
		_morrer("Torso", dir)

func _morrer(osso: String, dir: Vector3) -> void:
	morto = true
	remove_from_group("parados")
	if has_node("Corpo"):
		get_node("Corpo").queue_free()
	if _mod:
		boneco.pose_solta = _mod.poses
		_mod.active = false
	(boneco.modelo.find_child("AnimationPlayer", true, false) as AnimationPlayer).active = false
	boneco.derrubar(Vector3.ZERO, osso, (dir + Vector3.UP * 0.12) * (70.0 if jeito != Jeito.CAIDO else 25.0))
	caiu.emit(self)
	get_tree().create_timer(1.4).timeout.connect(func() -> void:
		if boneco.queda and not boneco.queda.corpos.is_empty():
			Efeitos.poca((boneco.queda.corpos["peito"] as Node3D).global_position))
