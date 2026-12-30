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
	boneco.sem_apoio = true
	add_child(boneco)
	boneco.montar(corpo if corpo != "" else Capanga.TIPOS[tipo % Capanga.TIPOS.size()], self, 1 << 2, Color.WHITE if corpo != "" else [Color("8f8a80"), Color("a39a8c"), Color("77706a")].pick_random())
	boneco.empunhar("")
	if jeito == Jeito.NORMAL:
		_viver()
		return
	boneco.arvore.active = false
	boneco.mira.active = false
	boneco.pernas.active = false
	var ap := boneco.modelo.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if jeito == Jeito.CAIDO:
		ap.play("Death")
		ap.seek(ap.get_animation("Death").length - 0.01, true)
		ap.pause()
		_mod = ModTravado.new()
		_mod.deitado = true
		boneco.esqueleto.add_child(_mod)
		boneco.mira.poses = _mod.poses       # quem pergunta onde esta um osso recebe a pose certa
		return
	ap.play("Idle_Neutral", -1, 0.35)
	var m := ModTravado.new()
	_mod = m
	m.sentado = jeito == Jeito.SENTADO
	m.fundura = randf_range(0.82, 1.15)
	boneco.esqueleto.add_child(m)
	boneco.mira.poses = m.poses
	if m.sentado:
		_ocupar(Vector3(0.5, 0.9, 0.75), Vector3(0, 0.45, 0.12))
	else:
		_ocupar(Vector3(0.45, 1.5, 0.5), Vector3(0, 0.75, 0.15))

## Ninguem atravessa um corpo
func _ocupar(tam: Vector3, onde: Vector3) -> void:
	var c := StaticBody3D.new()
	c.name = "Corpo"
	c.collision_layer = 1 << 3
	add_child(c)
	Obra.colisor(c, tam, onde)

# ---- quem esta acordado: troca de gesto, acompanha o jogador com a cabeca e se assusta com tiro

const A_TOA := ["espera1", "olha", "espera2", "coca", "olha2", "espera3", "tosse", "espera1"]
var _gesto_ate := 0.0
var _medo_ate := 0.0
var _olhar := 0.0
var _hora := randf() * 3.0
var _mandado := ""               ## a fase pediu um gesto: fica nele ate alguem atirar

func _viver() -> void:
	_ocupar(Vector3(0.46, 1.7, 0.46), Vector3(0, 0.85, 0))
	boneco.mira.peso_braco = 0.0
	boneco.gesto("espera1", 0.1)
	Balas.tiro_dado.connect(_ouviu_tiro)

func _ouviu_tiro() -> void:
	var j := _jogador()
	if morto or j == null or j.global_position.distance_to(global_position) > 18.0:
		return
	if _medo_ate <= _hora:
		_mandado = boneco.gesto_agora
		boneco.gesto("agachado", 0.3)
	_medo_ate = _hora + 5.0

func _jogador() -> Jogador:
	var f := get_tree().current_scene as Fase
	return f.jogador if f else null

var _casa := INF                 ## pra onde ele estava virado antes de alguem chegar
var _atende := false
const SENTADO := ["sentado", "sentado_olha", "sentado_pensa", "mesa", "mesa2", "agachado", "agachado_fala"]

## Chegou alguem pra conversar: larga o que esta fazendo e vira o corpo. Foi embora, volta pro que estava
func _virar(j: Jogador, d: float) -> void:
	if j == null or boneco.gesto_agora in SENTADO:
		return
	if _casa == INF:
		_casa = rotation.y
	var ate := j.global_position - global_position
	var perto := absf(ate.y) < 1.4 and Vector2(ate.x, ate.z).length() < (4.6 if _atende else 3.8) and _medo_ate <= 0.0
	if perto != _atende:
		_atende = perto
		if perto and boneco.gesto_agora in ["trabalha", "anota", "jornal", "telefone", "bate_porta"]:
			_mandado = boneco.gesto_agora
			boneco.gesto("ouve", 0.5)
		elif not perto and _mandado != "" and boneco.gesto_agora == "ouve":
			boneco.gesto(_mandado, 0.7)
	var alvo := atan2(ate.x, ate.z) if perto else _casa
	rotation.y += clampf(angle_difference(rotation.y, alvo), -2.6 * d, 2.6 * d)

## A fase mudou ele de lugar
func plantar(onde: Vector3, giro: float) -> void:
	position = onde
	rotation_degrees.y = giro
	_casa = rotation.y

func falar(segundos: float) -> void:
	if morto:
		return
	boneco.expressao.falar(segundos)
	if boneco.gesto_agora in ["ouve", "espera1", "espera2", "espera3", "olha", "olha2", "fala1", "fala2", "fala3"]:
		boneco.gesto(["fala1", "fala2", "fala3"].pick_random(), 0.45)

func _process(d: float) -> void:
	if jeito != Jeito.NORMAL or morto:
		return
	_hora += d
	var j := _jogador()
	if _medo_ate > 0.0:
		if _hora > _medo_ate:
			_medo_ate = 0.0
			boneco.gesto(_mandado if _mandado != "" else "nervoso", 0.8)
			_gesto_ate = _hora + 7.0
	elif boneco.gesto_agora in A_TOA and _hora > _gesto_ate:
		var g: String = A_TOA.pick_random()
		boneco.gesto(g, 0.7)
		_gesto_ate = _hora + clampf(boneco.duracao_do_gesto(g), 3.5, 9.0)
	# olha pra quem chega perto, se der pra virar so o pescoco e o ombro
	var quer := 0.0
	if j and _medo_ate <= 0.0:
		var ate := j.global_position - global_position
		if ate.length() < 6.5 and absf(ate.y) < 2.0 and global_basis.z.angle_to(ate.slide(Vector3.UP)) < 1.45:
			quer = 0.55
			boneco.mira.alvo = boneco.mira.alvo.lerp(j.global_position + Vector3.UP * 1.55, 1.0 - exp(-5.0 * d)) if _olhar > 0.02 else j.global_position + Vector3.UP * 1.55
	_virar(j, d)
	_olhar = move_toward(_olhar, quer, d * 0.9)
	boneco.mira.peso_tronco = _olhar

func levar_tiro(dano: float, parte: String, osso: String, onde: Vector3, dir: Vector3) -> void:
	if morto:
		return
	vida -= dano * (4.0 if parte == "cabeca" else 1.0)
	Som.em("carne", onde, -2.0)
	var j := _jogador()
	if vida <= 0.0:
		_morrer(osso, dir)
		if j:
			j.acertou.emit(parte == "cabeca", true)
		return
	_sofrer(onde, dir, 1.0)
	if j:
		j.acertou.emit(false, false)

## Tranco no corpo, gemido, passo em falso e pingo de sangue no chao
func _sofrer(onde: Vector3, dir: Vector3, forca: float) -> void:
	Som.em("dor", onde, -3.0, randf_range(0.78, 0.92))
	if jeito == Jeito.NORMAL:
		boneco.sentir()
	if _mod:
		var inv := boneco.esqueleto.global_transform.affine_inverse()
		_mod.tranco((inv.basis * dir).normalized(), inv * onde, forca)
	if jeito == Jeito.EM_PE:
		var vai := dir.slide(Vector3.UP).normalized() * 0.20 * forca
		if not get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(global_position + Vector3.UP * 0.6, global_position + Vector3.UP * 0.6 + vai * 2.6, 1)):
			create_tween().tween_property(self, "global_position", global_position + vai, 0.5).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	_pingos = 5
	_pingar()

var _pingos := 0
func _pingar() -> void:
	if _pingos <= 0 or morto or not is_inside_tree():
		return
	_pingos -= 1
	Efeitos.pingo(boneco.posicao("Torso") + Vector3(randf_range(-0.16, 0.16), 0, randf_range(-0.1, 0.2)))
	get_tree().create_timer(randf_range(0.5, 1.4)).timeout.connect(_pingar)

func levar_golpe(dano: float, dir: Vector3) -> void:
	if morto:
		return
	vida -= dano
	var j := _jogador()
	if j:
		j.acertou.emit(false, vida <= 0.0)
	if vida <= 0.0:
		_morrer("Torso", dir)
	else:
		_sofrer(global_position + Vector3.UP * (0.6 if jeito == Jeito.CAIDO else 1.25), dir, 1.3)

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
