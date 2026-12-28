class_name Capanga
extends CharacterBody3D
## Inimigo: fica de boa, percebe o jogador, troca tiro em rajada e se reposiciona.

signal caiu(capanga: Capanga, texto: String)

enum Estado { FOLGADO, ALERTA, CACANDO, ATIRANDO, MORTO }

const TIPOS := ["capanga1", "capanga2", "capanga3", "capanga4", "capanga5", "capanga6", "capanga7", "capanga8", "capanga9"]
## um tom por cima da roupa, pra dois iguais nao parecerem gemeos
const TONS := [Color.WHITE, Color("e4d8c8"), Color("ccd6da"), Color("d8c8c4"), Color("bdc0b6")]

const VEL := 3.7
const BALA_VEL := 44.0
## como cada um atira: tiros por rajada, espera entre eles, dano, chumbos, abertura
const JEITOS := {
	"pistola": [2, 4, 0.17, 0.26, 9.0, 1, 0.0], "revolver": [1, 2, 0.42, 0.6, 17.0, 1, -0.008],
	"doze": [1, 1, 0.9, 1.1, 6.0, 6, 0.045], "metralha": [5, 9, 0.085, 0.1, 5.5, 1, 0.02],
}

var estado := Estado.FOLGADO
var vida := 100.0
var boneco: Boneco
var jogador: Jogador
var tipo := 0
var arma := ""               ## vazio = sorteia
var de_paz := false          ## nao procura briga: so reage depois do primeiro tiro
var _nav: NavigationAgent3D
var _espera := 0.0
var _rajada := 0
var _cadencia := 0.0
var _visto := Vector3.ZERO
var _sem_ver := 0.0
var _mira := Vector3.ZERO
var _peso_mira := 0.0
var _tonto := 0.0
var _parado := 0.0
var _giro := 0.0

func _ready() -> void:
	add_to_group("capangas")
	Balas.tiro_dado.connect(func() -> void:
		if de_paz and estado == Estado.FOLGADO:
			de_paz = false
			acordar(randf_range(0.35, 0.9)))
	collision_layer = 1 << 3
	collision_mask = 1 | (1 << 1) | (1 << 3) | (1 << 7)
	var c := CapsuleShape3D.new()
	c.radius = 0.3
	c.height = 1.7
	var f := CollisionShape3D.new()
	f.shape = c
	f.position.y = 0.85
	add_child(f)
	boneco = Boneco.new()
	add_child(boneco)
	boneco.montar(TIPOS[tipo % TIPOS.size()], self, 1 << 2, TONS.pick_random())
	if arma == "":
		var r := randf()
		arma = "pistola" if de_paz or r < 0.5 else "revolver" if r < 0.7 else "metralha" if r < 0.87 else "doze"
	if arma != "pistola":
		boneco.empunhar(arma)
	_nav = NavigationAgent3D.new()
	_nav.path_desired_distance = 0.5
	_nav.target_desired_distance = 0.6
	add_child(_nav)
	_giro = rotation.y
	rotation.y = 0.0
	_espera = randf_range(0.2, 0.5)
	_mira = boneco.posicao("Chest") + Basis(Vector3.UP, _giro) * Vector3(0, -0.6, 3)

func acordar(atraso := 0.0) -> void:
	if estado == Estado.FOLGADO:
		estado = Estado.ALERTA
		_espera = atraso + randf_range(0.25, 0.6)
		_visto = jogador.global_position

func _peito_do_jogador() -> Vector3:
	return jogador.boneco.posicao("Torso")

func _enxerga() -> bool:
	if jogador.estado == Jogador.Estado.MORTO:
		return false
	var de := global_position + Vector3.UP * 1.5
	var q := PhysicsRayQueryParameters3D.create(de, _peito_do_jogador(), 1)
	var r := get_world_3d().direct_space_state.intersect_ray(q)
	return r.is_empty()

func _physics_process(delta: float) -> void:
	if estado == Estado.MORTO:
		return
	_espera -= delta
	_cadencia -= delta
	_tonto -= delta
	var ve := _enxerga()
	if ve:
		_visto = jogador.global_position
		_sem_ver = 0.0
	else:
		_sem_ver += delta

	var quer := Vector3.ZERO
	match estado:
		Estado.FOLGADO:
			var ate := jogador.global_position - global_position
			var na_frente := ate.normalized().dot(Basis(Vector3.UP, _giro) * Vector3.BACK) > 0.1
			if ve and jogador.ativo and not de_paz and (ate.length() < 9.0 and na_frente or ate.length() < 3.0):
				acordar()
				get_tree().call_group("capangas", "acordar", 0.25)
		Estado.ALERTA:
			_apontar(delta, 5.0)
			if _espera <= 0.0:
				_escolher(ve)
		Estado.CACANDO:
			_apontar(delta, 5.0)
			quer = _seguir_caminho()
			var chegou := _nav.is_navigation_finished()
			if ve and (_espera <= 0.0 or chegou):
				_comecar_rajada()
			elif chegou and _espera <= -0.5:
				_ir_para(_visto)
				_espera = 1.0
		Estado.ATIRANDO:
			_apontar(delta, 9.0)
			if _tonto <= 0.0 and _espera <= 0.0 and _cadencia <= 0.0:
				if _rajada > 0 and _sem_ver < 0.5:
					_disparar()
				else:
					_escolher(ve)

	var h := Vector3(velocity.x, 0, velocity.z).move_toward(quer * (0.0 if _tonto > 0.0 else VEL), 22.0 * delta)
	var y := -0.5 if is_on_floor() else velocity.y - 13.0 * delta
	velocity = h + Vector3.UP * y
	move_and_slide()
	for i in get_slide_collision_count():
		var c := get_slide_collision(i)
		if c.get_collider() is RigidBody3D:
			(c.get_collider() as RigidBody3D).apply_impulse(-c.get_normal() * 3.0, c.get_position() - (c.get_collider() as Node3D).global_position)
	_corpo(delta)

func _apontar(delta: float, pressa: float) -> void:
	var alvo := _peito_do_jogador() if _sem_ver < 0.6 else _visto + Vector3.UP * 1.2
	_mira = _mira.lerp(alvo, 1.0 - exp(-pressa * delta))
	var ate := _mira - global_position
	_giro = rotate_toward(_giro, atan2(ate.x, ate.z), delta * 7.0)

func _corpo(delta: float) -> void:
	boneco.rotation.y = _giro
	var inv := Basis(Vector3.UP, _giro).inverse()
	var l := inv * velocity
	# olhando pra +Z, a direita do boneco e -X
	boneco.locomover(Vector2(-l.x, l.z) / VEL * 0.85, clampf(Vector2(l.x, l.z).length() / 4.6, 0.7, 1.2))
	var acordado := estado != Estado.FOLGADO
	_peso_mira = move_toward(_peso_mira, 1.0 if acordado and _tonto <= 0.0 else 0.0, delta * 4.0)
	boneco.mira.alvo = _mira
	boneco.mira.peso_braco = _peso_mira
	boneco.mira.peso_tronco = _peso_mira
	boneco.mira.peso_apoio = _peso_mira if velocity.length() < 1.0 else 0.0

func _ir_para(p: Vector3) -> void:
	_nav.target_position = p

func _seguir_caminho() -> Vector3:
	if _nav.is_navigation_finished():
		return Vector3.ZERO
	var d := _nav.get_next_path_position() - global_position
	d.y = 0.0
	return d.normalized()

## Entre uma rajada e outra: corre pro lado, fecha distancia ou segura a posicao
func _escolher(ve: bool) -> void:
	var ate := jogador.global_position - global_position
	var dist := ate.length()
	if ve and randf() < 0.35 and _parado < 2.0:
		_parado += 1.0
		_comecar_rajada()
		return
	_parado = 0.0
	estado = Estado.CACANDO
	_espera = randf_range(0.7, 1.5)
	if not ve:
		_ir_para(_visto)
		_espera = 0.3
		return
	var lado := ate.normalized().cross(Vector3.UP) * (1.0 if randf() < 0.5 else -1.0)
	var passo := lado * randf_range(2.0, 4.0)
	if dist > 9.0:
		passo += ate.normalized() * 3.0
	elif dist < 3.5:
		passo -= ate.normalized() * 2.5
	_ir_para(global_position + passo)

func _comecar_rajada() -> void:
	estado = Estado.ATIRANDO
	_rajada = randi_range(JEITOS[arma][0], JEITOS[arma][1])
	_espera = randf_range(0.22, 0.45)     # tempinho pro jogador reagir

func _disparar() -> void:
	_rajada -= 1
	var j: Array = JEITOS[arma]
	_cadencia = randf_range(j[2], j[3])
	if _rajada == 0:
		_cadencia = 0.45
	var boca := boneco.boca_da_arma()
	var erro: float = j[6] + 0.035 + 0.02 * minf(jogador.velocity.length() / 6.0, 1.4)
	var dir := (_mira - boca).normalized()
	for i in int(j[5]):
		var x := (dir + Vector3(randf_range(-erro, erro), randf_range(-erro, erro) * 0.7, randf_range(-erro, erro))).normalized()
		Balas.disparar(boneco.posicao("Chest"), boca, x, BALA_VEL * randf_range(0.9, 1.0) if j[5] > 1 else BALA_VEL, j[4], false)
	Efeitos.clarao(boca, dir, 0.85)
	boneco.pistola.atirou(false)
	Efeitos.capsula(boneco.janela_da_arma(), dir.cross(Vector3.UP).normalized())
	Som.em("tiro_inimigo" if arma == "pistola" else Armas.T[arma]["som"], boca, -4.0)
	boneco.mira.recuo = 1.0

func levar_tiro(dano: float, parte: String, osso: String, pos: Vector3, dir: Vector3) -> void:
	if estado == Estado.MORTO:
		return
	var mult: float = {"cabeca": 4.0, "tronco": 1.25, "membro": 0.75}[parte]
	vida -= dano * mult
	Som.em("carne", pos, 0.0)
	if parte == "cabeca":
		Som.tocar("cabeca", -7.0)
	if vida <= 0.0:
		_morrer(parte == "cabeca", osso, dir)
		return
	boneco.sentir()
	Som.em("dor", pos, -5.0)
	_tonto = 0.28
	velocity += dir * 1.6
	jogador.acertou.emit(false, false)
	if estado == Estado.FOLGADO:
		acordar()
		get_tree().call_group("capangas", "acordar", 0.2)

## Coronhada, soco ou pontape
func levar_golpe(dano: float, dir: Vector3) -> void:
	if estado == Estado.MORTO:
		return
	vida -= dano
	Som.em("dor", global_position + Vector3.UP * 1.5, -5.0)
	if vida <= 0.0:
		_morrer(false, "Head", dir)
		return
	boneco.sentir()
	_tonto = 0.75
	velocity += dir * 4.5
	jogador.acertou.emit(false, false)
	if estado == Estado.FOLGADO:
		acordar()

func _morrer(cabeca: bool, osso: String, dir: Vector3) -> void:
	estado = Estado.MORTO
	remove_from_group("capangas")
	collision_layer = 0
	collision_mask = 0
	var perto := clampf(1.5 - global_position.distance_to(jogador.global_position) / 10.0, 0.7, 1.3)
	# a arma escapa da mao e fica no chao pra quem quiser
	var solta := ArmaSolta.new()
	solta.tipo = arma
	get_tree().current_scene.add_child(solta)
	solta.global_transform = Transform3D(Basis(Vector3.UP, _giro + randf_range(-0.6, 0.6)), boneco.janela_da_arma())
	solta.linear_velocity = velocity * 0.4 + dir * randf_range(0.8, 1.8) + Vector3.UP * 1.6
	solta.angular_velocity = Vector3(randf_range(-5, 5), randf_range(-6, 6), randf_range(-5, 5))
	boneco.empunhar("")
	boneco.derrubar(velocity * 0.8, osso, (dir + Vector3.UP * 0.22) * 125.0 * perto)
	var texto := jogador.registrar_abate(cabeca, global_position.distance_to(jogador.global_position))
	jogador.acertou.emit(cabeca, true)
	get_tree().call_group("capangas", "acordar", 0.2)
	caiu.emit(self, texto)
	get_tree().create_timer(1.6).timeout.connect(func() -> void:
		if boneco.queda and not boneco.queda.corpos.is_empty():
			Efeitos.poca((boneco.queda.corpos["peito"] as Node3D).global_position))

func sumir() -> void:
	if boneco.queda:
		boneco.queda.limpar()
	queue_free()
