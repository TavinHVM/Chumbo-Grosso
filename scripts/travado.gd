class_name Travado
extends Node3D
## Gente que o Caroco travou. Nao e alvo: bala passa, ninguem conta ponto. Alguns falam uma frase quando se chega perto.

enum Jeito { EM_PE, SENTADO, CAIDO, NORMAL }

var jeito := Jeito.EM_PE
var tipo := 0
var corpo := ""          ## nome do modelo, quando nao e um dos comuns
var boneco: Boneco

func _ready() -> void:
	boneco = Boneco.new()
	add_child(boneco)
	boneco.montar(corpo if corpo != "" else Capanga.TIPOS[tipo % Capanga.TIPOS.size()], self, 0, Color.WHITE if corpo != "" else [Color("8f8a80"), Color("a39a8c"), Color("77706a")].pick_random())
	boneco.pistola.hide()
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
	m.sentado = jeito == Jeito.SENTADO
	m.fundura = randf_range(0.82, 1.15)
	boneco.esqueleto.add_child(m)
	if jeito == Jeito.EM_PE:
		# da pra esbarrar, mas nao pra matar
		var s := StaticBody3D.new()
		s.collision_layer = 1 << 7
		add_child(s)
		Obra.colisor(s, Vector3(0.45, 1.5, 0.5), Vector3(0, 0.75, 0.15))
