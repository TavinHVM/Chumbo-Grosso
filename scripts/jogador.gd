class_name Jogador
extends CharacterBody3D
## Movimento, camera atras do ombro, tiro, mergulho e rolamento.

signal morreu
signal acertou(cabeca: bool, matou: bool)

enum Estado { NORMAL, MERGULHO, CHAO, ROLANDO, MORTO }

# ---- numeros de sensacao: e aqui que se mexe pra deixar o jogo mais gostoso ----
const CORRIDA := 5.8
const ACELERACAO := 48.0
const FREADA := 58.0
const GRAVIDADE := 13.0
const MERGULHO_VEL := 7.6
const MERGULHO_PULO := 4.1
const ROLAR_VEL := 7.4
const ROLAR_TEMPO := 0.68
const CADENCIA := 0.155
const PENTE := 15
const RECARGA := 1.05
const BALA_VEL := 95.0
const DANO := 34.0
const FOLEGO_LIVRE := 15.0      ## % de camera lenta gasta por segundo real
const FOLEGO_MERGULHO := 9.0    ## % gasta por mergulho
const CAMERA_DIST := 2.35
const CAMERA_OMBRO := 0.52
const CAMERA_ALTURA := 1.58

var estado := Estado.NORMAL
var vida := 100.0
var folego := 70.0              ## o cigarro: 0 a 100
var balas := PENTE
var cafes := 2
var ativo := false              ## falso enquanto esta no menu

var boneco: Boneco
var camera: Camera3D
var guinada := 0.0
var inclinacao := -0.05
var abates_no_ar := 0
var olhar_do_robo := false      ## usado pelos testes automaticos

var _forma: CollisionShape3D
var _capsula: CapsuleShape3D
var _dir_acao := Vector3.FORWARD
var _tombo := 0.0               ## 0 em pe, 1 deitado
var _tempo_estado := 0.0
var _espera_tiro := 0.0
var _recarregando := 0.0
var _ombro := 1.0
var _ombro_suave := 1.0
var _dist := CAMERA_DIST
var _foco := Vector3.ZERO
var _tremor := 0.0
var _coice := Vector2.ZERO
var _passada := 0.0
var _lento_livre := false
var _lento_ate := 0.0
var _batida := 0.0
var _semente := FastNoiseLite.new()
var _relogio := 0.0
var _apertou_tiro := 0.0
var _mira_mundo := Vector3.ZERO

func _ready() -> void:
	collision_layer = 1 << 1
	collision_mask = 1 | (1 << 3) | (1 << 7)
	floor_snap_length = 0.25
	_capsula = CapsuleShape3D.new()
	_capsula.radius = 0.3
	_capsula.height = 1.7
	_forma = CollisionShape3D.new()
	_forma.shape = _capsula
	_forma.position.y = 0.85
	add_child(_forma)

	boneco = Boneco.new()
	add_child(boneco)
	boneco.montar("heroi", self, 1 << 5)
	boneco.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_ON
	var casaco := Sobretudo.new()
	boneco.add_child(casaco)
	casaco.vestir(boneco, Color("26231f"))

	camera = Camera3D.new()
	camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	camera.top_level = true
	camera.fov = 68.0
	camera.near = 0.05
	camera.far = 90.0
	add_child(camera)
	camera.make_current()
	_foco = global_position + Vector3.UP * CAMERA_ALTURA
	_semente.frequency = 9.0

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and ativo and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		var s := 0.0021 * Ajustes.sensibilidade
		guinada -= e.relative.x * s
		inclinacao = clampf(inclinacao - e.relative.y * s, -1.25, 1.15)

# ------------------------------------------------------------------ fisica

func _physics_process(delta: float) -> void:
	if estado == Estado.MORTO:
		return
	var v := Tempo.vantagem()
	var d := delta * v
	_tempo_estado += d
	_espera_tiro -= d

	var quer := Vector2.ZERO
	if ativo:
		quer = Input.get_vector("esquerda", "direita", "tras", "frente")
		_ler_acoes(quer)

	match estado:
		Estado.NORMAL: _andar(quer, d, v)
		Estado.MERGULHO: _mergulhar(d, v)
		Estado.CHAO: _no_chao(quer, d, v)
		Estado.ROLANDO: _rolar(d, v)

	_atualizar_corpo(quer, d)
	_mirar()
	if ativo:
		_atirar(d)

func _dir_mundo(q: Vector2) -> Vector3:
	return (Vector3(-sin(guinada), 0, -cos(guinada)) * q.y + Vector3(cos(guinada), 0, -sin(guinada)) * q.x)

func _mover(vel: Vector3, v: float) -> void:
	# velocity e em segundos do mundo; a vantagem do jogador entra so aqui
	velocity = vel * v
	move_and_slide()
	for i in get_slide_collision_count():
		var c := get_slide_collision(i)
		if estado == Estado.MERGULHO and c.get_collider().has_method("estourar"):
			c.get_collider().call("estourar", c.get_position(), _dir_acao)
			velocity = vel * v      # atravessa o vidro sem perder o embalo
		elif c.get_collider() is RigidBody3D:
			var rb := c.get_collider() as RigidBody3D
			rb.apply_impulse(-c.get_normal() * vel.length() * 0.9, c.get_position() - rb.global_position)

func _ler_acoes(quer: Vector2) -> void:
	if Input.is_action_just_pressed("mergulhar") and estado in [Estado.NORMAL, Estado.ROLANDO] and (is_on_floor() or _tempo_estado < 0.1):
		_comecar_mergulho(quer)
	elif Input.is_action_just_pressed("rolar") and estado in [Estado.NORMAL, Estado.CHAO]:
		_comecar_rolar(quer)
	if Input.is_action_just_pressed("camera_lenta"):
		_lento_livre = not _lento_livre and folego > 4.0
	if Input.is_action_just_pressed("recarregar"):
		_recarregar()
	if Input.is_action_just_pressed("trocar_ombro"):
		_ombro = -_ombro
	if Input.is_action_just_pressed("cafe") and cafes > 0 and vida < 100.0:
		cafes -= 1
		vida = minf(100.0, vida + 45.0)
		Som.tocar("cafe", -3.0)

func _andar(quer: Vector2, d: float, v: float) -> void:
	var alvo := _dir_mundo(quer) * CORRIDA * (1.0 - _tombo * 0.7)
	if quer.y < -0.1:
		alvo *= 0.86
	var h := Vector3(velocity.x, 0, velocity.z) / v
	h = h.move_toward(alvo, (ACELERACAO if quer.length() > 0.1 else FREADA) * d)
	var y := velocity.y / v
	y = -0.5 if is_on_floor() else y - GRAVIDADE * d
	_mover(h + Vector3.UP * y, v)
	if is_on_floor() and h.length() > 1.0:
		_passada += h.length() * d
		if _passada > 2.05:
			_passada = 0.0
			Som.em("passo", global_position, -9.0)

func _comecar_mergulho(quer: Vector2) -> void:
	_dir_acao = _dir_mundo(quer if quer.length() > 0.1 else Vector2(0, 1)).normalized()
	estado = Estado.MERGULHO
	_tempo_estado = 0.0
	abates_no_ar = 0
	var v := Tempo.vantagem()
	velocity = (_dir_acao * MERGULHO_VEL + Vector3.UP * MERGULHO_PULO) * v
	_tamanho(0.62)
	boneco.parar_rolar()
	Som.tocar("mergulho", -4.0)
	if folego >= FOLEGO_MERGULHO:
		folego -= FOLEGO_MERGULHO
		_lento_ate = INF
		_som_lento()

func _mergulhar(d: float, v: float) -> void:
	var vel := velocity / v
	vel.y -= GRAVIDADE * d
	_mover(vel, v)
	if is_on_wall() and _tempo_estado > 0.05:
		# bateu na parede: escorrega em vez de grudar
		velocity.x *= 0.8
		velocity.z *= 0.8
	if is_on_floor() and _tempo_estado > 0.12:
		estado = Estado.CHAO
		_tempo_estado = 0.0
		_lento_ate = _relogio + 0.45
		_tremer(0.35)
		Som.em("queda", global_position, -2.0)
		Efeitos.poeira_chao(global_position)

func _no_chao(quer: Vector2, d: float, v: float) -> void:
	var h := Vector3(velocity.x, 0, velocity.z) / v
	h = h.move_toward(Vector3.ZERO, 13.0 * d)
	_mover(h + Vector3.UP * -1.0, v)
	if not ativo or _tempo_estado < 0.16:
		return
	if Input.is_action_pressed("mergulhar"):
		return      # segurando: fica deitado atirando
	if quer.length() > 0.1:
		_comecar_rolar(quer)
	elif not Input.is_action_pressed("atirar") and _tempo_estado > 0.5:
		_levantar()

func _levantar() -> void:
	estado = Estado.NORMAL
	_tempo_estado = 0.0
	_lento_ate = 0.0
	_tamanho(1.7)

func _comecar_rolar(quer: Vector2) -> void:
	_dir_acao = _dir_mundo(quer if quer.length() > 0.1 else Vector2(0, 1)).normalized()
	estado = Estado.ROLANDO
	_tempo_estado = 0.0
	_lento_ate = 0.0
	_tamanho(0.9)
	boneco.rolar(ROLAR_TEMPO / Tempo.vantagem())
	Som.em("mergulho", global_position, -8.0, 1.25)

func _rolar(d: float, v: float) -> void:
	var p := _tempo_estado / ROLAR_TEMPO
	var y := velocity.y / v
	y = -0.5 if is_on_floor() else y - GRAVIDADE * d
	_mover(_dir_acao * ROLAR_VEL * lerpf(1.05, 0.72, p) + Vector3.UP * y, v)
	if p >= 1.0:
		_levantar()

func _tamanho(altura: float) -> void:
	_capsula.height = maxf(altura, _capsula.radius * 2.0)
	_forma.position.y = _capsula.height * 0.5

# ------------------------------------------------------------------ corpo e mira

func _atualizar_corpo(quer: Vector2, d: float) -> void:
	var deitado := 1.0 if estado in [Estado.MERGULHO, Estado.CHAO] else 0.0
	_tombo = move_toward(_tombo, deitado, d * (5.2 if deitado > 0.0 else 4.2))
	if estado == Estado.ROLANDO:
		_tombo = move_toward(_tombo, 0.0, d * 7.0)

	# o modelo olha pra +Z, por isso o PI
	var giro := guinada + PI
	if estado == Estado.ROLANDO:
		giro = atan2(_dir_acao.x, _dir_acao.z)
	var base := Basis(Vector3.UP, giro)
	var t := smoothstep(0.0, 1.0, _tombo)
	if t > 0.001:
		var ang := 1.45
		if estado == Estado.MERGULHO:
			ang += clampf(-velocity.y * 0.035, -0.22, 0.2)
		base = Basis(Vector3.UP.cross(_dir_acao).normalized(), ang * t) * base
	# gira em torno do quadril, e desce ate encostar no chao
	var quadril := Vector3(0, 0.9, 0)
	boneco.transform = Transform3D(base, quadril - base * quadril + Vector3.DOWN * 0.66 * t)

	boneco.voar(clampf(_tombo * 1.3, 0.0, 1.0))
	var local := Vector2(velocity.dot(Vector3(cos(guinada), 0, -sin(guinada))), velocity.dot(Vector3(-sin(guinada), 0, -cos(guinada)))) / (CORRIDA * Tempo.vantagem())
	boneco.locomover(local.limit_length(1.0), maxf(0.6, local.length()) * 1.12 * Tempo.vantagem())

	var m := boneco.mira
	var braco := 1.0
	if estado == Estado.ROLANDO:
		braco = 0.0
	elif _recarregando > 0.0:
		braco = 0.45
	m.peso_braco = move_toward(m.peso_braco, braco, d * 9.0)
	m.peso_tronco = move_toward(m.peso_tronco, 0.0 if estado == Estado.ROLANDO else 1.0, d * 8.0)
	m.peso_apoio = move_toward(m.peso_apoio, 0.0 if estado == Estado.ROLANDO or quer.length() > 0.1 and _tombo < 0.1 else 1.0, d * 6.0)

func _mirar() -> void:
	var olho := camera.global_position
	var frente := _frente_camera()
	# comeca o raio na altura do jogador pra nao mirar no que esta entre a camera e ele
	var pulo := maxf(0.3, (global_position + Vector3.UP - olho).dot(frente))
	var q := PhysicsRayQueryParameters3D.create(olho + frente * pulo, olho + frente * 80.0, 1 | (1 << 2) | (1 << 4))
	q.collide_with_areas = true
	var r := get_world_3d().direct_space_state.intersect_ray(q)
	_mira_mundo = r.position if not r.is_empty() else olho + frente * 80.0
	boneco.mira.alvo = _mira_mundo

func _frente_camera() -> Vector3:
	return Basis.from_euler(Vector3(inclinacao, guinada, 0)) * Vector3.FORWARD

func _atirar(d: float) -> void:
	_apertou_tiro -= d
	if Input.is_action_just_pressed("atirar"):
		_apertou_tiro = 0.16      # guarda o clique um tiquinho pra nenhum tiro se perder
	if _recarregando > 0.0:
		_recarregando -= d
		if _recarregando <= 0.0:
			balas = PENTE
			boneco.pistola.recarregou()
		return
	var quer := Input.is_action_pressed("atirar") or _apertou_tiro > 0.0
	if not quer or _espera_tiro > 0.0 or estado == Estado.ROLANDO or boneco.mira.peso_braco < 0.6:
		return
	if balas <= 0:
		Som.tocar("vazio", -6.0)
		_recarregar()
		return
	balas -= 1
	_apertou_tiro = 0.0
	_espera_tiro = CADENCIA
	var boca := boneco.boca_da_arma()
	var peito := boneco.posicao("Chest")
	var dir := (_mira_mundo - boca).normalized()
	if boca.distance_to(_mira_mundo) < 0.6:
		dir = _frente_camera()
	var erro := 0.003 if estado == Estado.MERGULHO else 0.006 + 0.012 * minf(velocity.length() / CORRIDA, 1.0)
	dir = (dir + Vector3(randf_range(-erro, erro), randf_range(-erro, erro), randf_range(-erro, erro))).normalized()
	Balas.disparar(peito, boca, dir, BALA_VEL, DANO, true)
	Efeitos.clarao(boca, dir)
	boneco.pistola.atirou(balas == 0)
	Efeitos.capsula(boneco.janela_da_arma(), dir.cross(Vector3.UP).normalized())
	Som.em("tiro", boca, 0.0)
	boneco.mira.recuo = minf(boneco.mira.recuo + 1.0, 1.5)
	_coice += Vector2(randf_range(-0.004, 0.004), 0.013)
	_tremer(0.12)
	if balas == 0:
		_recarregar()

func _recarregar() -> void:
	if _recarregando <= 0.0 and balas < PENTE:
		_recarregando = RECARGA
		Som.em("recarga", global_position + Vector3.UP, -3.0)

func recarga_feita() -> float:
	return 1.0 - clampf(_recarregando / RECARGA, 0.0, 1.0)

# ------------------------------------------------------------------ camera e camera lenta

func _process(delta: float) -> void:
	var real := minf(delta / maxf(Engine.time_scale, 0.001), 0.05)
	_relogio += real
	_cuidar_da_lentidao(real)
	_mover_camera(real)
	if estado != Estado.MORTO and vida < 35.0:
		_batida -= real
		if _batida <= 0.0:
			_batida = lerpf(0.75, 1.1, vida / 35.0)
			Som.tocar("coracao", -5.0)

func _cuidar_da_lentidao(real: float) -> void:
	if estado == Estado.MORTO:
		return
	if _lento_livre:
		folego = maxf(0.0, folego - FOLEGO_LIVRE * real)
		if folego <= 0.0:
			_lento_livre = false
	elif folego < 30.0 and estado == Estado.NORMAL:
		folego = minf(30.0, folego + 2.5 * real)
	var lento := _lento_livre or _relogio < _lento_ate
	if lento != Tempo.lento:
		Tempo.lento = lento
		if lento:
			_som_lento()
		else:
			Som.tocar("lento_sai", -8.0, 1.5)

func _som_lento() -> void:
	if not Tempo.lento:
		Tempo.lento = true
		Som.tocar("lento_entra", -5.0, 1.4)

func _tremer(q: float) -> void:
	_tremor = minf(_tremor + q, 1.0)

func _mover_camera(real: float) -> void:
	if olhar_do_robo:
		pass
	var pos := get_global_transform_interpolated().origin
	var altura := lerpf(CAMERA_ALTURA, 0.72, smoothstep(0.0, 1.0, _tombo))
	if estado == Estado.ROLANDO:
		altura = 1.15
	if estado == Estado.MORTO and boneco.queda and not boneco.queda.corpos.is_empty():
		pos = (boneco.queda.corpos["peito"] as RigidBody3D).get_global_transform_interpolated().origin
		altura = 0.9
	var alvo := pos + Vector3.UP * altura
	var k := 1.0 - exp(-22.0 * real)
	_foco = Vector3(lerpf(_foco.x, alvo.x, k), lerpf(_foco.y, alvo.y, 1.0 - exp(-11.0 * real)), lerpf(_foco.z, alvo.z, k))

	_coice = _coice.lerp(Vector2.ZERO, 1.0 - exp(-11.0 * real))
	_tremor = maxf(0.0, _tremor - real * 1.9)
	_ombro_suave = lerpf(_ombro_suave, _ombro, 1.0 - exp(-9.0 * real))
	var t := _relogio
	var s := _tremor * _tremor * 0.05
	var balanco := Vector3(_semente.get_noise_2d(t, 0) * s, _semente.get_noise_2d(t, 50) * s, _semente.get_noise_2d(t, 90) * s)
	var rot := Basis.from_euler(Vector3(inclinacao + _coice.y, guinada + _coice.x, 0) + balanco)

	var espaco := get_world_3d().direct_space_state
	var ombro := _foco + rot.x * CAMERA_OMBRO * _ombro_suave
	ombro = _parar_na_parede(espaco, _foco, ombro)
	var longe := CAMERA_DIST + (0.7 if estado == Estado.MORTO else 0.0) + 0.25 * _tombo
	var fundo := _parar_na_parede(espaco, ombro, ombro + rot.z * longe)
	var dist := ombro.distance_to(fundo)
	_dist = dist if dist < _dist else lerpf(_dist, dist, 1.0 - exp(-7.0 * real))
	camera.global_transform = Transform3D(rot, ombro + rot.z * _dist)
	var fov := lerpf(68.0, 61.0, Tempo.intensidade()) + clampf(velocity.length() / Tempo.vantagem() - CORRIDA, 0.0, 3.0) * 1.2
	camera.fov = lerpf(camera.fov, fov, 1.0 - exp(-8.0 * real))
	# some com o boneco se a camera entrar nele
	boneco.visible = estado == Estado.MORTO or camera.global_position.distance_to(_foco) > 0.55

func _parar_na_parede(espaco: PhysicsDirectSpaceState3D, de: Vector3, ate: Vector3) -> Vector3:
	var e := SphereShape3D.new()
	e.radius = 0.16
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = e
	q.transform = Transform3D(Basis.IDENTITY, de)
	q.motion = ate - de
	q.collision_mask = 1
	var r := espaco.cast_motion(q)
	return de.lerp(ate, r[0])

# ------------------------------------------------------------------ dano e abates

func levar_tiro(dano: float, _parte: String, osso: String, pos: Vector3, dir: Vector3) -> void:
	if estado == Estado.MORTO or not ativo:
		return
	if estado == Estado.ROLANDO:
		dano *= 0.25
	elif estado == Estado.MERGULHO:
		dano *= 0.6
	vida -= dano
	boneco.sentir()
	_tremer(0.45)
	Som.em("carne", pos, -2.0)
	Som.tocar("dor", -8.0)
	if vida <= 0.0:
		vida = 0.0
		_morrer(osso, dir)

func _morrer(osso: String, dir: Vector3) -> void:
	estado = Estado.MORTO
	ativo = false
	_lento_livre = false
	Tempo.lento = true
	Som.tocar("lento_entra", -2.0, 1.1)
	boneco.derrubar(velocity, osso, dir * 130.0)
	collision_layer = 0
	morreu.emit()

## Chamado pelo capanga na hora que ele cai. Devolve o texto do bonus.
func registrar_abate(cabeca: bool, distancia: float) -> String:
	var bonus := 14.0
	var texto := ""
	if cabeca:
		bonus += 10.0
		texto = "NA TESTA"
		Tempo.congelar(0.07)
	if estado in [Estado.MERGULHO, Estado.CHAO]:
		abates_no_ar += 1
		bonus += 12.0
		if abates_no_ar >= 2:
			texto = "CHUMBO GROSSO x%d" % abates_no_ar
			bonus += 10.0 * (abates_no_ar - 1)
		else:
			texto = "NA TESTA, VOANDO" if cabeca else "VOANDO"
	elif distancia < 2.2 and texto == "":
		texto = "À QUEIMA-ROUPA"
		bonus += 6.0
	folego = minf(100.0, folego + bonus)
	return texto
