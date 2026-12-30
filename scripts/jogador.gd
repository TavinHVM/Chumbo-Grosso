class_name Jogador
extends CharacterBody3D
## Movimento, camera atras do ombro, tiro, mergulho e rolamento.

signal morreu
signal acertou(cabeca: bool, matou: bool)

enum Estado { NORMAL, MERGULHO, CHAO, ROLANDO, MORTO, LEVANTANDO }

# ---- numeros de sensacao: e aqui que se mexe pra deixar o jogo mais gostoso ----
const CORRIDA := 5.2
const ACELERACAO := 48.0
const FREADA := 58.0
const GRAVIDADE := 13.0
const MERGULHO_VEL := 6.6
const MERGULHO_PULO := 4.3
const MERGULHO_PESO := 11.5     ## gravidade durante o mergulho
const PULO := 4.7               ## espaco parado: pula reto pra cima
const PULO_ENCOLHE := 0.15      ## dobra o joelho antes de sair do chao
const LEVANTAR_TEMPO := 1.05
const DESCANSO_MERGULHO := 0.55  ## depois de ficar em pe, quanto espera ate poder mergulhar de novo
const AGACHADO := 0.42           ## quanto da corrida sobra agachado
const ROLAR_VEL := 6.4
const ROLAR_TEMPO := 0.80
const FOLEGO_LIVRE := 15.0      ## % de camera lenta gasta por segundo real
const FOLEGO_MERGULHO := 9.0    ## % gasta por mergulho
## Camera: longe, acima da cabeca e presa no boneco, que fica quase centrado e sempre no mesmo ponto da tela.
const CAMERA_DIST := 3.3
const CAMERA_OMBRO := 0.40
const CAMERA_ALTURA := 1.86

var estado := Estado.NORMAL
var vida := 100.0
var folego := 70.0              ## o cigarro: 0 a 100
var armas := {"pistola": {"balas": 15, "reserva": -1, "tem": 1}}      ## tem = quantas dela (2 deixa usar dupla)
var na_mao := "pistola"         ## vazio = arma guardada
var dupla := false
var balas: int:
	get: return armas[na_mao]["balas"] if na_mao != "" else 0
	set(v): armas[na_mao]["balas"] = v
var cafes := 2
var ativo := false              ## falso enquanto esta no menu

var boneco: Boneco
var camera: Camera3D
var guinada := 0.0
var inclinacao := -0.05
var abates_no_ar := 0

var _forma: CollisionShape3D
var _capsula: CapsuleShape3D
var _dir_acao := Vector3.FORWARD
var _tombo := 0.0               ## 0 em pe, 1 deitado
var _afunda := 0.0              ## 0 no ar, 1 encostado no chao
var _amassa := 0.0              ## a dobrada de joelho de quem cai do pulo
var _pulou := false
var _encolhe := 0.0             ## contando pra sair do chao
var _pulo_t := 0.0              ## ponto do clipe do pulo, em segundos
var _pulo_peso := 0.0
var _no_ar := 0.0
var _v_antes := 1.0
var _queda_lado := "frente"     ## como ele caiu: de brucos, de costas, de lado
var _rola_vira := 0.0
var _parafuso := 0.0            ## recarga no ar: 0 a 1 da volta em torno do proprio corpo
var _parafuso_de := 0.0
var _parafuso_ate := 0.0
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
var quem := "guto"
var _ultima := ["pistola", false]
var _mao_da_vez := false
var _da_vez := {}               ## ultima arma usada de cada familia
var filmando := false           ## uma cena esta mandando na camera
var _filmado: Capanga              ## camera que vai ate quem caiu
var _vitima_t := 0.0
var _vitima_lado := 1.0
var _vitima_dir := Vector3.FORWARD
var _proxima_vitima := 8.0       ## so depois disto pode ter outra
var luneta := 0.0               ## 1 = olho na luneta
var _quer_luneta := false
var _giro_recarga := false
var escolhendo := false         ## rodela de armas aberta: o mouse escolhe em vez de mirar
var dedo := Vector2.ZERO        ## pra onde o mouse foi desde que a rodela abriu
var _espera_golpe := 0.0
var agachado := false
var _abaixa := 0.0               ## 0 em pe, 1 agachado (suavizado)
var _espera_mergulho := 0.0
var _entalado := 0.0             ## ha quanto tempo esta no ar sem sair do lugar
var _sair_pra := Vector3.INF     ## canto apertado: pra onde o corpo escorrega enquanto levanta
var _perto_da_parede := 0.0
var _golpe_vale := 0.0
var _cansaco := 0.0              ## 1 = acabou de bater: anda pesado por um instante e volta ao normal
var _golpe := ""
var _combo := 0
var _giro_golpe := 0.0
var _desde_golpe := 9.0
var _vitima: Node3D

func _ready() -> void:
	add_to_group("abre_porta")
	collision_layer = 1 << 1
	collision_mask = 1 | (1 << 3) | (1 << 7) | (1 << 8)
	floor_snap_length = 0.25
	_capsula = CapsuleShape3D.new()
	_capsula.radius = 0.3
	_capsula.height = 1.7
	_forma = CollisionShape3D.new()
	_forma.shape = _capsula
	_forma.position.y = 0.85
	add_child(_forma)

	boneco = Boneco.new()
	boneco.completo = true
	add_child(boneco)
	boneco.som_da_recarga = func(n: String, vol: float, tom: float) -> void: Som.em(n, global_position + Vector3.UP * 1.2, vol, tom)
	boneco.montar({"guto": "heroi", "celine": "celine"}[quem], self, 1 << 5)
	boneco.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_ON
	# a fase pode comecar com outra arma na mao: o boneco tem que segurar a que a tela diz
	boneco.empunhar(na_mao, dupla)
	arrumar_costas()

	camera = Camera3D.new()
	camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	camera.top_level = true
	camera.fov = Ajustes.visao
	camera.near = 0.05
	camera.far = 260.0
	add_child(camera)
	camera.make_current()
	# um fio de luz que so pega em gente: o heroi nao vira uma mancha preta no canto escuro
	var cheia := OmniLight3D.new()
	cheia.light_cull_mask = Fase.SO_GENTE
	cheia.position = Vector3(1.3, 0.9, -1.2)
	cheia.omni_range = 5.0
	cheia.omni_attenuation = 1.1
	cheia.light_color = Color(0.72, 0.82, 1.0)
	cheia.light_energy = 0.22
	cheia.light_specular = 0.7
	camera.add_child(cheia)
	_foco = global_position + Vector3.UP * CAMERA_ALTURA
	_semente.frequency = 9.0

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and escolhendo:
		dedo = (dedo + e.relative * 0.9).limit_length(120.0)
		return
	if e is InputEventMouseMotion and ativo and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		var s := 0.0021 * Ajustes.sensibilidade * lerpf(1.0, 0.2, luneta)
		guinada -= e.relative.x * s
		inclinacao = clampf(inclinacao - e.relative.y * s * (-1.0 if Ajustes.inverter else 1.0), -1.25, 1.15)

# ------------------------------------------------------------------ fisica

func _physics_process(delta: float) -> void:
	if estado == Estado.MORTO:
		return
	var v := Tempo.vantagem()
	# a camera lenta entrou ou saiu no meio do pulo: a velocidade acompanha, senao ele dispara pra cima quando ela acaba
	if not is_equal_approx(v, _v_antes):
		velocity *= v / _v_antes
		_v_antes = v
	var d := delta * v
	_tempo_estado += d
	_espera_tiro -= d
	_espera_mergulho -= d

	var quer := Vector2.ZERO
	if ativo:
		quer = Input.get_vector("esquerda", "direita", "tras", "frente")
		_ler_acoes(quer)

	if not _salto.is_empty():
		_saltando(d, v)
	else: match estado:
		Estado.NORMAL: _andar(quer, d, v)
		Estado.MERGULHO: _mergulhar(d, v)
		Estado.CHAO: _no_chao(quer, d, v)
		Estado.ROLANDO: _rolar(d, v)
		Estado.LEVANTANDO: _levantando(quer, d, v)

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
			rb.apply_impulse(-c.get_normal() * vel.length() * minf(0.9, rb.mass * 0.16), c.get_position() - rb.global_position)

func _ler_acoes(quer: Vector2) -> void:
	if Input.is_action_just_pressed("rodela"):
		escolhendo = true
		dedo = Vector2.ZERO
	elif escolhendo and not Input.is_action_pressed("rodela"):
		escolhendo = false
		var i := fatia()
		if i >= 0:
			var o: Array = opcoes_de_arma()[i]
			trocar_arma(o[0], o[1])
	if escolhendo:
		# com a roda de armas aberta, a rodinha do mouse anda de fatia em fatia
		var passo := int(Input.is_action_just_pressed("proxima_arma")) - int(Input.is_action_just_pressed("arma_anterior"))
		if passo != 0:
			var n := opcoes_de_arma().size()
			var de := fatia() if fatia() >= 0 else maxi(0, opcoes_de_arma().find([na_mao, dupla]))
			dedo = Vector2.from_angle(posmod(de + passo, n) * TAU / n - PI * 0.5) * 80.0
			Som.tocar("vazio", -16.0, 1.6)
		return
	var quer_baixo := Input.is_action_pressed("agachar") and estado == Estado.NORMAL
	if quer_baixo != agachado and (quer_baixo or _cabe(global_position, 1.7)):
		agachado = quer_baixo
		_tamanho(1.12 if agachado else 1.7)
	if Input.is_action_just_pressed("mergulhar") and estado == Estado.NORMAL and is_on_floor() and _espera_mergulho <= 0.0:
		agachado = false
		_comecar_mergulho(quer)
	elif Input.is_action_just_pressed("rolar") and (estado == Estado.NORMAL or estado == Estado.CHAO and _tempo_estado > 0.3):
		if quer.length() > 0.1:
			_comecar_rolar(quer)
		elif estado == Estado.NORMAL and is_on_floor() and _encolhe <= 0.0 and not _pulou:
			_encolhe = PULO_ENCOLHE
	if Input.is_action_just_pressed("camera_lenta"):
		_lento_livre = not _lento_livre and folego > 4.0
	if Input.is_action_just_pressed("recarregar"):
		_recarregar()
	if Input.is_action_just_pressed("guardar"):
		trocar_arma("" if na_mao != "" else _ultima[0], _ultima[1] if na_mao == "" else false)
	if Input.is_action_just_pressed("bater"):
		_bater()
	if Input.is_action_just_pressed("usar"):
		var f := get_tree().current_scene as Fase
		if f:
			f.usar()
	for i in range(1, 7):
		if Input.is_action_just_pressed("arma_%d" % i):
			_da_familia(i)
	if Input.is_action_just_pressed("proxima_arma") or Input.is_action_just_pressed("arma_anterior"):
		var l := opcoes_de_arma().filter(func(o: Array) -> bool: return o[0] != "")
		var k := l.find([na_mao, dupla])
		var o: Array = l[posmod(k + (1 if Input.is_action_just_pressed("proxima_arma") else -1), l.size())]
		trocar_arma(o[0], o[1])
	if Input.is_action_just_pressed("luneta") and na_mao != "" and Armas.T[na_mao].get("luneta", false) and _recarregando <= 0.0:
		_quer_luneta = not _quer_luneta
	if Input.is_action_just_pressed("trocar_ombro"):
		_ombro = -_ombro
	if Input.is_action_just_pressed("cafe") and cafes > 0 and vida < 100.0:
		cafes -= 1
		vida = minf(100.0, vida + 45.0)
		Som.tocar("cafe", -3.0)

## O numero do teclado escolhe a familia; apertar de novo passa pra proxima (e pra dupla, quando tem)
func _da_familia(i: int) -> void:
	var l := opcoes_de_arma().filter(func(o: Array) -> bool: return o[0] != "" and Armas.LUGAR[o[0]] == i)
	if l.is_empty():
		return
	var k := l.find([na_mao, dupla])
	var o: Array = l[(k + 1) % l.size()] if k >= 0 else l.back() if _da_vez.get(i) not in l else _da_vez[i]
	_da_vez[i] = o
	trocar_arma(o[0], o[1])

func _andar(quer: Vector2, d: float, v: float) -> void:
	var alvo := _dir_mundo(quer) * CORRIDA * (1.12 if na_mao == "" and _abaixa < 0.3 else 1.0) * (1.0 - _tombo * 0.7) * lerpf(1.0, AGACHADO, _abaixa)
	alvo *= 1.0 - 0.55 * _cansaco
	if _espera_golpe > 0.0:
		alvo *= 0.35
		if _golpe_vale > 0.0:
			# o passo da pancada
			var falta := 9.0
			var pra := _dir_mundo(Vector2(0, 1))
			if is_instance_valid(_vitima):
				pra = _vitima.global_position - global_position
				pra.y = 0.0
				falta = pra.length() - 0.85
				pra = pra.normalized()
			alvo = pra * clampf(falta / maxf(_golpe_vale, 0.05), 0.0, 6.5 if falta < 5.0 else 1.6)
	if quer.y < -0.1:
		alvo *= 0.86
	if _encolhe > 0.0:
		_encolhe -= d
		alvo *= 0.4
		if _encolhe <= 0.0:
			_pulou = true
			velocity.y = PULO * v
			Som.em("mergulho", global_position, -14.0, 1.4)
	var h := Vector3(velocity.x, 0, velocity.z) / v
	h = h.move_toward(alvo, (ACELERACAO if quer.length() > 0.1 else FREADA) * d)
	var y := velocity.y / v
	y = -0.5 if is_on_floor() and y <= 0.0 else y - GRAVIDADE * d
	var sobe := _na_escada(alvo)
	if sobe != Vector3.ZERO:
		h = Vector3(sobe.x, 0, sobe.z)
		y = sobe.y
	_mover(h + Vector3.UP * y, v)
	if is_on_floor() and y < 0.0:
		if _pulou or _no_ar > 0.3:
			_amassa = 1.0
			_pulo_t = PULO_CHAO
			Som.em("passo", global_position, -4.0, 0.8)
		_pulou = false
		_no_ar = 0.0
	else:
		_no_ar += d
	if is_on_floor() and h.length() > 1.0:
		_passada += h.length() * d
		if _passada > (1.78 if not agachado else 1.2):   # o som cai junto com o pe
			_passada = 0.0
			Som.em("passo", global_position, -9.0 if not agachado else -19.0)

## Escada de marinheiro: andando contra ela, sobe; chegou em cima, passa pro piso
func _na_escada(alvo: Vector3) -> Vector3:
	var f := get_tree().current_scene as Fase
	if f == null or f.escadas.is_empty() or alvo.length() < 0.5:
		return Vector3.ZERO
	for e: Array in f.escadas:
		var pe: Vector3 = e[0]
		var olha: Vector3 = e[2]
		var ate := global_position - pe
		var fora := ate.dot(olha)
		var lado := absf(ate.dot(olha.cross(Vector3.UP)))
		if lado > 0.55 or fora > 0.75 or fora < -0.7 or ate.y < -0.6 or global_position.y > float(e[1]) + 0.12 or alvo.normalized().dot(-olha) < 0.35:
			continue
		if global_position.y > float(e[1]) - 0.25:
			return -olha * 2.4 + Vector3.UP * 2.4
		_passada += 0.03
		if _passada > 1.0:
			_passada = 0.0
			Som.em("ferrolho", global_position, -20.0, 0.6)
		return -olha * 0.6 + Vector3.UP * 2.1
	return Vector3.ZERO

func _comecar_mergulho(quer: Vector2) -> void:
	_dir_acao = _dir_mundo(quer if quer.length() > 0.1 else Vector2(0, 1)).normalized()
	estado = Estado.MERGULHO
	_tempo_estado = 0.0
	abates_no_ar = 0
	var v := Tempo.vantagem()
	velocity = (_dir_acao * MERGULHO_VEL + Vector3.UP * MERGULHO_PULO) * v
	_tamanho(0.62)
	boneco.parar_rolar()
	boneco.liga.ligar(0.16 / v)
	_encolhe = 0.0
	_pulou = false
	_pulo_peso = 0.0
	# pra que lado do corpo ele se jogou: e assim que ele cai, e e dali que ele levanta
	var q := quer.normalized() if quer.length() > 0.1 else Vector2(0, 1)
	_queda_lado = "frente" if q.y > 0.6 else "costas" if q.y < -0.6 else "dir" if q.x > 0.0 else "esq"
	_parafuso = 0.0
	_parafuso_ate = 0.0
	if _recarregando > 0.0 and _giro_recarga:
		_comecar_parafuso()
	Som.tocar("mergulho", -4.0)
	if folego >= FOLEGO_MERGULHO:
		folego -= FOLEGO_MERGULHO
		_lento_ate = INF
		_som_lento()

var _salto := {}
var _sem_cerca := 0.0
## Mergulho por dentro de uma janela: vai de onde esta ate o vao, passa pro lado de fora e dali segue caindo sozinho, tudo em camera lenta
func saltar(vao: Vector3, fora: Vector3, embalo: Vector3, olha: float) -> void:
	_levantar()
	agachado = false
	_salto = {"de": global_position, "vao": vao, "fora": fora, "embalo": embalo, "olha": olha, "t": 0.0, "guinada": guinada}
	_comecar_mergulho(Vector2(0, 1))
	_dir_acao = Vector3(fora.x - vao.x, 0, fora.z - vao.z).normalized()
	_forma.disabled = true
	_sem_cerca = _relogio + 1.7
	_lento_ate = INF
	_som_lento()

func _saltando(d: float, v: float) -> void:
	var s := _salto
	s["t"] = minf(1.0, float(s["t"]) + d / 0.46)
	var u: float = s["t"]
	guinada = lerp_angle(s["guinada"], s["olha"], smoothstep(0.0, 0.9, u))
	var antes := global_position
	# o primeiro pedaco sobe ate o parapeito, o segundo atravessa
	global_position = (s["de"] as Vector3).lerp(s["vao"], smoothstep(0.0, 1.0, u / 0.55)) if u < 0.55 else (s["vao"] as Vector3).lerp(s["fora"], (u - 0.55) / 0.45)
	velocity = (global_position - antes) / maxf(d, 0.0001) * v
	var pra := (_dir_acao as Vector3).slerp(Vector3((s["embalo"] as Vector3).x, 0, (s["embalo"] as Vector3).z).normalized(), clampf(u * 0.08, 0.0, 1.0))
	_dir_acao = pra.normalized()
	if u >= 1.0:
		_forma.disabled = false
		velocity = (s["embalo"] as Vector3) * v
		_tempo_estado = 0.0
		_salto = {}

## Recarregar voando: em vez de girar em pe, o corpo da uma volta so em torno dele mesmo, no compasso do voo, e chega no chao desvirado
func _comecar_parafuso() -> void:
	boneco.recarga.no_ar = true
	var vy := velocity.y / Tempo.vantagem()
	var chao := 0.55
	var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(global_position + Vector3.UP * 0.3, global_position + Vector3.DOWN * 6.0, 1))
	if not r.is_empty():
		chao = global_position.y - (r["position"] as Vector3).y
	var falta := (vy + sqrt(maxf(0.0, vy * vy + 2.0 * MERGULHO_PESO * maxf(chao, 0.0)))) / MERGULHO_PESO
	if falta < 0.34:
		return            # ja esta quase no chao: so recarrega
	_parafuso_de = _tempo_estado
	_parafuso_ate = _tempo_estado + falta * 0.94

func _mergulhar(d: float, v: float) -> void:
	var vel := velocity / v
	vel.y -= MERGULHO_PESO * d
	if _parafuso_ate > 0.0:
		_parafuso = smoothstep(0.0, 1.0, clampf(inverse_lerp(_parafuso_de, _parafuso_ate, _tempo_estado), 0.0, 1.0))
	_mover(vel, v)
	if is_on_wall() and _tempo_estado > 0.05:
		# bateu na parede: escorrega em vez de grudar
		velocity.x *= 0.8
		velocity.z *= 0.8
	# entalou entre um movel e a parede: nunca acha chao, entao cai deitado ali mesmo
	_entalado = _entalado + d if get_real_velocity().length() < 0.9 * v else 0.0
	if _tempo_estado > 0.12 and (is_on_floor() or _entalado > 0.16 or _tempo_estado > 2.6):
		_entalado = 0.0
		if _parafuso > 0.02 and _parafuso < 0.98:
			boneco.liga.ligar(0.22 / v)
		_parafuso = 0.0
		_parafuso_ate = 0.0
		boneco.recarga.no_ar = false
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
	# andar nao rola mais sozinho: quem quer sair rolando aperta espaco. O resto levanta, no tempo de quem caiu no chao
	if not Input.is_action_pressed("atirar") and _recarregando <= 0.0 and _tempo_estado > (0.40 if quer.length() > 0.1 else 0.62):
		_comecar_a_levantar()

## Tem espaco pra um corpo deste tamanho aqui?
func _cabe(onde: Vector3, altura: float) -> bool:
	var c := CapsuleShape3D.new()
	c.radius = 0.27
	c.height = altura - 0.12
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = c
	q.transform = Transform3D(Basis.IDENTITY, onde + Vector3.UP * (altura * 0.5 + 0.06))
	q.collision_mask = 1 | (1 << 8)
	q.exclude = [get_rid()]
	return get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty()

## O lugar em pe mais perto daqui: se ja cabe, e aqui mesmo; senao procura em volta, sem atravessar parede
func _lugar_pra_levantar() -> Vector3:
	if _cabe(global_position, 1.7):
		return Vector3.INF
	var espaco := get_world_3d().direct_space_state
	var alto := global_position + Vector3.UP * 0.5
	for r: float in [0.25, 0.45, 0.7, 1.0, 1.4, 1.9]:
		for i in 12:
			var p := global_position + Vector3(cos(i * TAU / 12.0), 0, sin(i * TAU / 12.0)) * r
			for sobe: float in [0.0, 0.5, 1.0]:
				var q := p + Vector3.UP * sobe
				if _cabe(q, 1.7) and espaco.intersect_ray(PhysicsRayQueryParameters3D.create(alto + Vector3.UP * sobe, q + Vector3.UP * 0.9, 1)).is_empty():
					var chao := espaco.intersect_ray(PhysicsRayQueryParameters3D.create(q + Vector3.UP * 0.5, q + Vector3.DOWN * 3.0, 1))
					if not chao.is_empty():
						return chao["position"] if _cabe(chao["position"], 1.7) else q
	return Vector3.INF

## Do chao pra em pe, do jeito que ele caiu: de brucos empurra o chao, de costas senta primeiro, de lado apoia o braco
func _comecar_a_levantar() -> void:
	estado = Estado.LEVANTANDO
	_tempo_estado = 0.0
	_lento_ate = 0.0
	_sair_pra = _lugar_pra_levantar()
	if _sair_pra == Vector3.INF:
		_tamanho(1.7)
	boneco.liga.ligar(0.30 / Tempo.vantagem())
	_tombo = 0.0
	_afunda = 0.0
	boneco.levantar(LEVANTAR_TEMPO / Tempo.vantagem(), _queda_lado)
	Som.em("mergulho", global_position, -16.0, 0.8)

func _levantando(quer: Vector2, d: float, v: float) -> void:
	var p := _tempo_estado / LEVANTAR_TEMPO
	if _sair_pra != Vector3.INF:
		# escorrega pra fora do aperto enquanto sobe; a colisao so volta quando chega
		global_position = global_position.lerp(_sair_pra, 1.0 - exp(-7.0 * d))
		velocity = Vector3.ZERO
		if p >= 0.75:
			global_position = _sair_pra
			_sair_pra = Vector3.INF
			_tamanho(1.7)
		return
	# enquanto apoia a mao e o joelho o corpo anda o que o clipe anda; no fim ja sai pro lado que a pessoa quer
	var agora := Boneco.andou_levantando(_queda_lado, p)
	var antes := Boneco.andou_levantando(_queda_lado, p - d / LEVANTAR_TEMPO)
	var alvo := _dir_mundo((agora - antes) / maxf(d, 0.0001)).limit_length(2.5)
	alvo = alvo.lerp(_dir_mundo(quer) * CORRIDA * 0.75, smoothstep(0.74, 1.0, p))
	var h := (Vector3(velocity.x, 0, velocity.z) / v).move_toward(alvo, 40.0 * d)
	_mover(h + Vector3.UP * (-0.5 if is_on_floor() else velocity.y / v - GRAVIDADE * d), v)
	if p >= 1.0:
		_espera_mergulho = DESCANSO_MERGULHO
		_levantar()

func _levantar() -> void:
	estado = Estado.NORMAL
	_tempo_estado = 0.0
	_lento_ate = 0.0
	_tamanho(1.7)

func _comecar_rolar(quer: Vector2) -> void:
	agachado = false
	_encolhe = 0.0
	_pulou = false
	_pulo_peso = 0.0
	var q := quer.normalized() if quer.length() > 0.1 else Vector2(0, 1)
	_dir_acao = _dir_mundo(q).normalized()
	# quatro rolamentos: de frente, de costas e um pra cada lado. Na diagonal o corpo vira so o que falta
	var a := atan2(q.x, q.y)
	var pra := "frente" if absf(a) < 0.95 else "tras" if absf(a) > 2.2 else "dir" if a > 0.0 else "esq"
	_rola_vira = -angle_difference({"frente": 0.0, "tras": PI, "dir": PI * 0.5, "esq": -PI * 0.5}[pra], a)
	boneco.liga.ligar(0.14 / Tempo.vantagem())
	_tombo = 0.0
	_afunda = 0.0
	estado = Estado.ROLANDO
	_tempo_estado = 0.0
	_lento_ate = 0.0
	_tamanho(0.9)
	boneco.rolar(ROLAR_TEMPO / Tempo.vantagem(), pra)
	Som.em("mergulho", global_position, -8.0, 1.25)

func _rolar(d: float, v: float) -> void:
	var p := _tempo_estado / ROLAR_TEMPO
	var y := velocity.y / v
	y = -0.5 if is_on_floor() else y - GRAVIDADE * d
	_mover(_dir_acao * ROLAR_VEL * lerpf(1.05, 0.72, p) + Vector3.UP * y, v)
	if p >= 1.0:
		_espera_mergulho = maxf(_espera_mergulho, 0.25)
		_levantar()
		var livre := _lugar_pra_levantar()
		if livre != Vector3.INF:
			global_position = livre

func _tamanho(altura: float) -> void:
	_capsula.height = maxf(altura, _capsula.radius * 2.0)
	_forma.position.y = _capsula.height * 0.5

# ------------------------------------------------------------------ corpo e mira

func _atualizar_corpo(quer: Vector2, d: float) -> void:
	var deitado := 1.0 if estado in [Estado.MERGULHO, Estado.CHAO] else 0.0
	_tombo = move_toward(_tombo, deitado, d * (4.4 if deitado > 0.0 else 3.4))
	# no ar o corpo fica na altura do pulo; so encosta no chao quando cai
	_afunda = move_toward(_afunda, 1.0 if estado == Estado.CHAO else 0.0, d * (9.0 if estado == Estado.CHAO else 3.4))
	_amassa = move_toward(_amassa, 0.0, d * 1.9)
	if estado == Estado.ROLANDO:
		_tombo = move_toward(_tombo, 0.0, d * 7.0)

	# o modelo olha pra +Z, por isso o PI
	var giro := guinada + PI
	if estado == Estado.ROLANDO:
		giro += _rola_vira
	if _espera_golpe > 0.0 and is_instance_valid(_vitima):
		var pra := _vitima.global_position - global_position
		if Vector2(pra.x, pra.z).length() > 0.2:
			_giro_golpe = lerp_angle(_giro_golpe, angle_difference(giro, atan2(pra.x, pra.z)), minf(1.0, d * 22.0))
	else:
		_giro_golpe = move_toward(_giro_golpe, 0.0, d * 7.0)
	giro += _giro_golpe + boneco.recarga.volta
	var base := Basis(Vector3.UP, giro)
	var t := smoothstep(0.0, 1.0, _tombo)
	if t > 0.001:
		var ang := 1.45
		if estado == Estado.MERGULHO:
			ang += clampf(-velocity.y / Tempo.vantagem() * 0.055, -0.34, 0.2)
		base = Basis(Vector3.UP.cross(_dir_acao).normalized(), ang * t) * base
		if _parafuso > 0.0:
			base = Basis(base.y.normalized(), TAU * _parafuso) * base
	# gira em torno do quadril, e desce ate encostar no chao
	var quadril := Vector3(0, 0.9, 0)
	boneco.transform = Transform3D(base, quadril - base * quadril + Vector3.DOWN * (lerpf(0.30, 0.66, _afunda) * t + 0.13 * boneco.recarga.agacha))

	boneco.voar(clampf(_tombo * 1.3, 0.0, 1.0))
	boneco.pernas.solta = estado in [Estado.ROLANDO, Estado.LEVANTANDO]
	_pose_do_pulo(d)
	var local := Vector2(velocity.dot(Vector3(cos(guinada), 0, -sin(guinada))), velocity.dot(Vector3(-sin(guinada), 0, -cos(guinada)))) / (CORRIDA * Tempo.vantagem())
	_abaixa = move_toward(_abaixa, 1.0 if agachado else 0.0, d * 5.0)
	boneco.abaixado = _abaixa
	# girando na recarga o pe acompanha: passinho cruzado em vez de rodar feito boneco em cima de prato
	if boneco.recarga.volta > 0.02 and boneco.recarga.volta < TAU - 0.02 and local.length() < 0.2:
		local = Vector2(-0.22, 0.0)
	boneco.locomover(local.limit_length(1.05), Tempo.vantagem())

	var m := boneco.mira
	boneco.recarga.pausa = estado == Estado.ROLANDO or boneco.golpeando > 0.0
	var braco := 1.0
	if boneco.saque.mexendo() and boneco.arma_tipo != "" and estado != Estado.ROLANDO:
		braco = 1.0
	elif estado == Estado.ROLANDO or estado == Estado.LEVANTANDO and _tempo_estado < LEVANTAR_TEMPO * (0.40 if Input.is_action_pressed("atirar") else 0.70):
		braco = 0.0
	elif na_mao == "" or Armas.lamina(na_mao) or boneco.golpeando > 0.08:
		braco = 0.0
	elif _recarregando > 0.0:
		braco = 1.0
	m.peso_braco = move_toward(m.peso_braco, braco, d * (9.0 if boneco.golpeando <= 0.0 else 26.0))
	m.peso_tronco = move_toward(m.peso_tronco, 0.0 if estado == Estado.ROLANDO or _giro_recarga and _recarregando > 0.0 else 0.25 if boneco.golpeando > 0.0 else 1.0, d * 8.0)
	# ninguem por perto e sem atirar faz tempo: a arma desce. Sobe no mesmo instante em que ele aperta o gatilho
	_calmo += d
	if Input.is_action_pressed("atirar") or _quer_luneta or estado != Estado.NORMAL or Tempo.lento or _recarregando > 0.0 or boneco.golpeando > 0.0:
		_calmo = 0.0
	elif _calmo > 0.6 and Engine.get_physics_frames() % 20 == 0 and _tem_briga():
		_calmo = 0.6
	m.descanso = move_toward(m.descanso, 1.0 if _calmo > 3.6 else 0.0, d * (2.2 if _calmo > 3.6 else 15.0))
	m.peso_apoio = move_toward(m.peso_apoio, 0.0 if estado == Estado.ROLANDO or na_mao == "" or quer.length() > 0.1 and _tombo < 0.1 else 1.0, d * 6.0)

var _calmo := 0.0                 ## ha quanto tempo ele nao atira nem tem ninguem atras dele

func _tem_briga() -> bool:
	for c: Capanga in get_tree().get_nodes_in_group("capangas"):
		if c.estado != Capanga.Estado.FOLGADO and c.global_position.distance_to(global_position) < 26.0:
			return true
	return false

func _mirar() -> void:
	var olho := camera.global_position
	var frente := _frente_camera()
	# comeca o raio na altura do jogador pra nao mirar no que esta entre a camera e ele
	var pulo := maxf(0.3, (global_position + Vector3.UP - olho).dot(frente))
	var q := PhysicsRayQueryParameters3D.create(olho + frente * pulo, olho + frente * 80.0, 1 | (1 << 2) | (1 << 4))
	q.collide_with_areas = true
	var r := get_world_3d().direct_space_state.intersect_ray(q)
	_mira_mundo = r.position if not r.is_empty() else olho + frente * 80.0
	# de cara pra parede o ponto fica colado no corpo e o tronco se torcia pra cima: ai o corpo aponta pra frente, e so a bala vai no ponto
	var ombro := global_position + Vector3.UP * lerpf(1.42, 0.95, _abaixa)
	var longe := smoothstep(1.3, 3.0, ombro.distance_to(_mira_mundo))
	boneco.mira.alvo = (ombro + frente * 9.0).lerp(_mira_mundo, longe)

func _frente_camera() -> Vector3:
	return Basis.from_euler(Vector3(inclinacao, guinada, 0)) * Vector3.FORWARD

# ------------------------------------------------------------------ armas

func por_bagagem(b: Dictionary) -> void:
	armas.clear()
	for t: String in b:
		armas[t] = {"balas": Armas.T[t]["pente"], "reserva": Armas.T[t]["reserva"], "tem": b[t]}
	na_mao = "pistola" if armas.has("pistola") else ("" if armas.is_empty() else String(armas.keys()[0]))
	_usadas.clear()

## Tudo que ele carrega, pra passar de fase ou voltar do ultimo ponto
func fechar_mochila() -> Array:
	return [armas.duplicate(true), na_mao, cafes]

## Junta o que veio da fase passada com o que esta fase garante. Nunca volta seco
func abrir_mochila(m: Array) -> void:
	for t: String in m[0]:
		var a: Dictionary = (m[0][t] as Dictionary).duplicate()
		var f: Dictionary = Armas.T[t]
		if armas.has(t):
			a["tem"] = maxi(a["tem"], armas[t]["tem"])
		a["balas"] = f["pente"]
		if a["reserva"] >= 0:
			a["reserva"] = maxi(a["reserva"], f["pente"])
		armas[t] = a
	if armas.has(m[1]):
		na_mao = m[1]
	cafes = maxi(cafes, m[2])

func tem_dupla(t: String) -> bool:
	return armas.has(t) and armas[t]["tem"] >= 2 and Armas.T[t]["dupla"]

## Qual fatia da rodela o mouse esta apontando; -1 = nenhuma
func fatia() -> int:
	if dedo.length() < 26.0:
		return -1
	var n := opcoes_de_arma().size()
	return posmod(roundi((dedo.angle() + PI * 0.5) / TAU * n), n)

## O que cabe na rodela, em ordem: [tipo, dupla]
func opcoes_de_arma() -> Array:
	var l := [["", false]]
	for t: String in Armas.ORDEM:
		if armas.has(t):
			l.append([t, false])
			if tem_dupla(t):
				l.append([t, true])
	return l

func pente() -> int:
	return 0 if na_mao == "" else int(Armas.T[na_mao]["pente"]) * (2 if dupla else 1)

func trocar_arma(t: String, duas := false) -> void:
	if t == na_mao and duas == dupla or estado == Estado.MORTO:
		return
	if na_mao != "":
		_ultima = [na_mao, dupla]
	_parar_recarga()
	_quer_luneta = false
	# guardou a segunda pistola: a municao que passa do pente volta pro bolso
	na_mao = t
	dupla = duas
	if t != "":
		var sobra := balas - pente()
		if sobra > 0:
			balas -= sobra
			if armas[t]["reserva"] >= 0:
				armas[t]["reserva"] += sobra
		elif duas and armas[t]["reserva"] < 0 and not armas[t].get("abriu", false):
			armas[t]["abriu"] = true
			balas = pente()
	_usadas.erase(t)
	if t != "":
		_usadas.push_front(t)
	_espera_tiro = boneco.saque.trocar(t, duas) + 0.05
	arrumar_costas()

var _usadas: Array[String] = []   ## da mais recente pra mais velha

## As compridas que ele tem e nao estao na mao aparecem nas costas
func arrumar_costas() -> void:
	var l: Array[String] = []
	for t: String in _usadas + Armas.ORDEM:
		if t != "" and t != na_mao and t != boneco.arma_tipo and armas.has(t) and Armas.T[t].get("longa", false) and t not in l:
			l.append(t)
	boneco.saque.pendurar(l)

## Passou por cima de uma arma no chao: guarda, mas nao troca o que esta na mao. Devolve o que escrever na tela.
func pegar_arma(t: String, balas_dela: int) -> String:
	var f: Dictionary = Armas.T[t]
	Som.em("pegar_arma", global_position + Vector3.UP, -3.0)
	var tecla: int = Armas.LUGAR[t]
	if not armas.has(t):
		armas[t] = {"balas": f["pente"], "reserva": f["reserva"], "tem": 1}
		arrumar_costas()
		return "%s   (%d)" % [(f["nome"] as String).to_upper(), tecla]
	var a: Dictionary = armas[t]
	if f["dupla"] and a["tem"] < 2:
		a["tem"] = 2
		if a["reserva"] >= 0:
			a["reserva"] += f["pente"]
		return "SEGUNDA %s   (%d)" % [(f["nome"] as String).to_upper(), tecla]
	if Armas.lamina(t):
		return ""
	if a["reserva"] >= 0:
		a["reserva"] = mini(a["reserva"] + maxi(balas_dela, int(f["pente"])), int(f["pente"]) * 8)
	return "MUNIÇÃO: %s" % (f["nome"] as String).to_upper()

## Sequencia de pancada de cada tipo de arma, e quanto cada uma machuca
const SEQUENCIA := {"": ["soco_e", "soco_d", "gancho"], "curta": ["soco_e", "gancho"], "dupla": ["soco_e", "soco_d", "gancho"], "longa": ["coronhada"], "lamina": ["corte", "corte_b", "corte_c"]}
const MACHUCA := {"soco_e": 38.0, "soco_d": 48.0, "gancho": 62.0, "coronhada": 92.0, "corte": 110.0, "corte_b": 120.0, "corte_c": 260.0}

func _bater() -> void:
	if estado != Estado.NORMAL or _espera_golpe > 0.0:
		return
	if _desde_golpe > 1.5:
		_combo = 0
	var f: Dictionary = Armas.T.get(na_mao, {})
	var tipo := "" if na_mao == "" else "lamina" if f.get("lamina", false) else "longa" if f["longa"] else "dupla" if dupla else "curta"
	var lista: Array = SEQUENCIA[tipo]
	bater_com(lista[_combo % lista.size()])

func bater_com(qual: String) -> void:
	_golpe = qual
	_combo += 1
	_desde_golpe = 0.0
	_parar_recarga()
	_vitima = _quem_na_frente()
	var t := boneco.golpear(_golpe, Vector2(velocity.x, velocity.z).length() > 1.5)
	_golpe_vale = t[0]
	_espera_golpe = t[1] - 0.10
	Som.em("facao" if qual.begins_with("corte") else "vento", global_position + Vector3.UP * 1.3, -4.0, 1.15 if _golpe.begins_with("soco") else 0.95)

## Quem esta mais na cara, ate dois passos e meio. A pancada puxa o Guto pra cima dele
func _quem_na_frente() -> Node3D:
	var frente := _dir_mundo(Vector2(0, 1))
	var melhor: Node3D = null
	var nota := 2.7
	for c: Node3D in get_tree().get_nodes_in_group("capangas") + get_tree().get_nodes_in_group("parados"):
		var ate := c.global_position - global_position
		if absf(ate.y) > 1.2:
			continue
		ate.y = 0.0
		var ang := frente.angle_to(ate) if ate.length() > 0.1 else 0.0
		if ang < 1.1 and ate.length() + ang * 0.8 < nota:
			nota = ate.length() + ang * 0.8
			melhor = c
	return melhor

## O golpe chega
func _golpear() -> void:
	var frente := _dir_mundo(Vector2(0, 1))
	var alguem := is_instance_valid(_vitima) and (_vitima.global_position - global_position).length() < 1.75
	if alguem:
		frente = _vitima.global_position - global_position
		frente.y = 0.0
		frente = frente.normalized()
	var onde := global_position + Vector3.UP * 1.45 + frente * 0.8
	var bateu := false
	if alguem:
		# de costas ou distraido, uma basta
		var folgado := _vitima is Capanga and (_vitima as Capanga).estado == Capanga.Estado.FOLGADO
		_vitima.call("levar_golpe", 200.0 if folgado else MACHUCA[_golpe], frente)
		if _golpe.begins_with("corte") or _combo % 2 == 0:
			Efeitos.sangue(onde, frente)
		bateu = true
	var e := SphereShape3D.new()
	e.radius = 0.5
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = e
	q.transform = Transform3D(Basis.IDENTITY, onde)
	q.collision_mask = 1 | (1 << 4) | (1 << 7)
	q.exclude = [get_rid()]
	for r: Dictionary in get_world_3d().direct_space_state.intersect_shape(q, 8):
		var o: Object = r["collider"]
		if o.has_method("estourar"):
			o.call("estourar", onde, frente)
			bateu = true
		elif o is RigidBody3D:
			(o as RigidBody3D).apply_impulse((frente * 16.0 + Vector3.UP * 4.0) * minf(1.0, (o as RigidBody3D).mass * 0.22), Vector3.UP * 0.2)
			bateu = true
	if bateu:
		if _golpe.begins_with("corte") and alguem:
			Som.em("lamina", onde, 1.0)
		else:
			Som.em("soco", onde, 2.0)
		_tremer(0.42 if alguem else 0.25)
		_coice += Vector2(randf_range(-0.012, 0.012), -0.02)
		Tempo.congelar(0.085 if alguem else 0.04)

func _atirar(d: float) -> void:
	_espera_golpe -= d
	_desde_golpe += d
	if _golpe_vale > 0.0 or _espera_golpe > 0.0:
		_cansaco = 1.0
	else:
		_cansaco = move_toward(_cansaco, 0.0, d * 3.2)
		if boneco.golpeando > 0.0 and Input.get_vector("esquerda", "direita", "tras", "frente").length() > 0.1:
			boneco.soltar_golpe()
	if _golpe_vale > 0.0:
		_golpe_vale -= d
		if _golpe_vale <= 0.0:
			_golpear()
	_apertou_tiro -= d
	if Input.is_action_just_pressed("atirar"):
		_apertou_tiro = 0.16      # guarda o clique um tiquinho pra nenhum tiro se perder
	if escolhendo:
		_apertou_tiro = 0.0
		return
	if na_mao == "" or Armas.lamina(na_mao):
		if _apertou_tiro > 0.0:   # sem arma de fogo, o botao de atirar bate
			_apertou_tiro = 0.0
			_bater()
		return
	var f: Dictionary = Armas.T[na_mao]
	if _recarregando > 0.0:
		_recarregando -= d
		boneco.recarga.u = recarga_feita()
		var tubo: bool = f["jeito"] == "tubo"
		if tubo and _apertou_tiro > 0.0 and balas > 0:
			_parar_recarga()      # tem cartucho dentro: larga tudo e atira
			_espera_tiro = 0.12
			return
		if _recarregando <= 0.0:
			var falta := pente() - balas
			if tubo:
				falta = mini(falta, 1)
			if armas[na_mao]["reserva"] >= 0:
				falta = mini(falta, armas[na_mao]["reserva"])
				armas[na_mao]["reserva"] -= falta
			balas += falta
			if tubo and balas < pente() and armas[na_mao]["reserva"] != 0:
				_recarregando = _duracao_recarga()
				boneco.recarga.mais_um()
				return
			if tubo:
				boneco.pistola.atirou(false)      # a bomba fecha
				boneco.recarga.fechar()
				Som.em("bomba", global_position + Vector3.UP * 1.2, -3.0)
				_espera_tiro = 0.35
			_parar_recarga()
			boneco.pistola.recarregou()
			if boneco.pistola_e:
				boneco.pistola_e.recarregou()
		return
	var quer := Input.is_action_pressed("atirar") or _apertou_tiro > 0.0
	if not quer or _espera_tiro > 0.0 or _espera_golpe > 0.0 or estado == Estado.ROLANDO or boneco.mira.peso_braco < 0.6 or boneco.mira.descanso > 0.4:
		return
	if balas <= 0:
		_apertou_tiro = 0.0
		_espera_tiro = 0.25
		Som.tocar("vazio", -6.0)
		_recarregar()
		return
	balas -= 1
	_apertou_tiro = 0.0
	_espera_tiro = f["cadencia"] * (0.58 if dupla else 1.0)
	_mao_da_vez = dupla and not _mao_da_vez
	var arma := boneco.pistola_e if _mao_da_vez else boneco.pistola
	var boca := boneco.boca_da_arma(_mao_da_vez)
	var peito := boneco.posicao("Chest")
	if f.has("luneta") and luneta > 0.0:
		# Ao encostar o olho na luneta, o cano segue o visor por baixo.
		# Balas.disparar ainda testa o trecho do peito até a ponta da arma.
		var eixo := _frente_camera()
		var ponta := camera.global_position + eixo * 0.83 - camera.global_basis.y * 0.07
		boca = boca.lerp(ponta, smoothstep(0.75, 1.0, luneta))
	var dir := (_mira_mundo - boca).normalized()
	if boca.distance_to(_mira_mundo) < 0.6:
		dir = _frente_camera()
	var erro: float = f["erro"] * (0.5 if estado == Estado.MERGULHO else 1.0) + (0.0 if estado == Estado.MERGULHO else 0.010 * minf(velocity.length() / CORRIDA, 1.0)) + (0.006 if dupla else 0.0) + (0.035 * (1.0 - luneta) if f.has("luneta") else 0.0)
	for i in int(f["chumbos"]):
		var x := (dir + Vector3(randf_range(-erro, erro), randf_range(-erro, erro), randf_range(-erro, erro))).normalized()
		Balas.disparar(peito, boca, x, f["vel"] * randf_range(0.92, 1.0) if f["chumbos"] > 1 else f["vel"], f["dano"], true, na_mao)
	Efeitos.clarao(boca, dir, 1.0 if f["chumbos"] == 1 else 1.7)
	arma.atirou(balas == 0)
	if f.has("janela") and na_mao != "awm":
		Efeitos.capsula(boneco.janela_da_arma(_mao_da_vez), dir.cross(Vector3.UP).normalized())
	Som.em(f["som"], boca, 0.0)
	if na_mao in ["doze", "spas"]:
		get_tree().create_timer(0.3).timeout.connect(func() -> void: Som.em("bomba", global_position + Vector3.UP * 1.2, -3.0))
	elif na_mao == "awm":
		get_tree().create_timer(0.42).timeout.connect(func() -> void:
			Som.em("ferrolho", global_position + Vector3.UP * 1.2, -3.0, 0.85)
			if is_instance_valid(boneco.pistola):
				Efeitos.capsula(boneco.janela_da_arma(false), boneco.global_transform.basis.x * -1.0))
	if _mao_da_vez:
		boneco.mira.recuo_e = minf(boneco.mira.recuo_e + 1.0, 1.5)
	else:
		boneco.mira.recuo = minf(boneco.mira.recuo + 1.0, 1.5)
	_coice += Vector2(randf_range(-0.3, 0.3) * f["coice"], f["coice"])
	_tremer(f["tremor"])
	if balas == 0:
		_recarregar()

func _recarregar() -> void:
	if na_mao == "" or _recarregando > 0.0 or balas >= pente() or boneco.saque.mexendo():
		return
	if armas[na_mao]["reserva"] == 0:
		# acabou de vez: volta pra pistola
		if balas == 0 and na_mao != "pistola" and armas.has("pistola"):
			trocar_arma("pistola", tem_dupla("pistola"))
		return
	_quer_luneta = false
	# em camera lenta, de pe e com uma arma de pente: a recarga vira um giro
	var pente_so: bool = not dupla and Armas.T[na_mao]["jeito"] == "pente"
	_giro_recarga = Tempo.lento and pente_so and (estado == Estado.NORMAL and is_on_floor() or estado == Estado.MERGULHO)
	_recarregando = _duracao_recarga()
	boneco.recarga.comecar(na_mao, _giro_recarga, dupla)
	if _giro_recarga and estado == Estado.MERGULHO:
		_comecar_parafuso()

func _duracao_recarga() -> float:
	return Armas.T[na_mao]["recarga"] * (1.5 if dupla else 1.12 if _giro_recarga else 1.0)

func _parar_recarga() -> void:
	_recarregando = 0.0
	_giro_recarga = false
	boneco.recarga.parar()

func recarga_feita() -> float:
	return 1.0 if na_mao == "" or Armas.lamina(na_mao) else 1.0 - clampf(_recarregando / _duracao_recarga(), 0.0, 1.0)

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
	var lento := _lento_livre or _relogio < _lento_ate or escolhendo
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
	if filmando:
		return
	if _vitima_t > 0.0:
		_filmar_vitima(real)
		return
	var pos := get_global_transform_interpolated().origin
	# no mergulho e no chao a camera quase nao desce: quem se mexe e o boneco, nao a tela
	var altura := lerpf(CAMERA_ALTURA - 0.52 * smoothstep(0.0, 1.0, _abaixa), 1.35, smoothstep(0.0, 1.0, _tombo))
	if estado == Estado.MORTO and boneco.queda and not boneco.queda.corpos.is_empty():
		pos = (boneco.queda.corpos["peito"] as RigidBody3D).get_global_transform_interpolated().origin
		altura = 0.9
	var alvo := pos + Vector3.UP * altura
	# grudada no chao (x e z sem atraso nenhum); so a altura e suavizada
	_foco = Vector3(alvo.x, lerpf(_foco.y, alvo.y, 1.0 - exp(-7.0 * real)), alvo.z)

	_coice = _coice.lerp(Vector2.ZERO, 1.0 - exp(-11.0 * real))
	_tremor = maxf(0.0, _tremor - real * 1.9)
	_ombro_suave = lerpf(_ombro_suave, _ombro, 1.0 - exp(-9.0 * real))
	var t := _relogio
	var s := _tremor * _tremor * 0.016
	var balanco := Vector3(_semente.get_noise_2d(t, 0) * s, _semente.get_noise_2d(t, 50) * s, _semente.get_noise_2d(t, 90) * s)
	var rot := Basis.from_euler(Vector3(inclinacao + _coice.y, guinada + _coice.x, 0) + balanco)

	var espaco := get_world_3d().direct_space_state
	# de costas pra parede nao cabe a camera atras: ela sobe, abre pro lado do ombro e a lente abre junto, em vez de entrar no boneco
	var aperto := _perto_da_parede
	var ombro := _foco + rot.x * lerpf(CAMERA_OMBRO, 0.62, aperto) * _ombro_suave + Vector3.UP * 0.16 * aperto
	# no pulo o olho passaria da laje: sobe do peito ate onde der
	var olho_ate := _parar_na_parede(espaco, Vector3(_foco.x, pos.y + minf(0.95, altura), _foco.z), _foco)
	ombro = _parar_na_parede(espaco, olho_ate, ombro + olho_ate - _foco)
	var longe := CAMERA_DIST + (0.6 if estado == Estado.MORTO else 0.0)
	var fundo := _parar_na_parede(espaco, ombro, ombro + rot.z * longe)
	var dist := ombro.distance_to(fundo)
	_perto_da_parede = lerpf(_perto_da_parede, 1.0 - smoothstep(0.7, 2.1, dist), 1.0 - exp(-9.0 * real))
	_dist = lerpf(_dist, dist, 1.0 - exp(-(26.0 if dist < _dist else 7.0) * real))
	if _dist > dist + 0.25:
		_dist = dist + 0.25
	camera.global_transform = Transform3D(rot, ombro + rot.z * _dist)
	luneta = move_toward(luneta, 1.0 if _quer_luneta and estado in [Estado.NORMAL, Estado.CHAO, Estado.MERGULHO] else 0.0, real * 6.0)
	if luneta > 0.0:
		var olho := boneco.posicao("Head") + Vector3.UP * 0.1 - rot.z * 0.25
		var l := smoothstep(0.0, 1.0, luneta)
		camera.global_position = camera.global_position.lerp(olho, l)
	camera.fov = lerpf(Ajustes.visao + 9.0 * aperto, 11.0, smoothstep(0.35, 1.0, luneta))
	# some com o boneco se a camera entrar nele
	boneco.visible = luneta < 0.55
	boneco.sumico(0.0 if estado == Estado.MORTO else 1.0 - smoothstep(0.55, 1.25, camera.global_position.distance_to(global_position + Vector3.UP * minf(altura, 1.5))))

const VITIMA_TEMPO := 1.15

## Abate bonito de longe: a camera vai ate ele por um segundo e volta. Rara, e nunca com alguem atirando na sua cara
func talvez_filmar(c: Capanga, cabeca: bool, ultimo: bool) -> void:
	var d := c.global_position.distance_to(global_position)
	if _relogio < _proxima_vitima or _vitima_t > 0.0 or filmando or d < 4.0 or estado == Estado.MORTO or luneta > 0.3 and not cabeca:
		return
	# tiro na testa, o ultimo da turma ou abate no ar sempre valem; o resto, as vezes
	if not (cabeca or ultimo or estado == Estado.MERGULHO) and randf() > 0.22:
		return
	var pra_ca := (global_position - c.global_position).slide(Vector3.UP).normalized()
	var espaco := get_world_3d().direct_space_state
	for lado: float in [1.0, -1.0]:
		var o := c.global_position + Vector3.UP * 1.45
		var dir := pra_ca.rotated(Vector3.UP, 0.75 * lado)
		if espaco.intersect_ray(PhysicsRayQueryParameters3D.create(o, o + dir * 2.3, 1)).is_empty():
			_filmado = c
			_vitima_lado = lado
			_vitima_dir = dir
			_vitima_t = VITIMA_TEMPO
			_proxima_vitima = _relogio + randf_range(11.0, 19.0)
			Som.tocar("lento_entra", -6.0, 0.8)
			return

func _filmar_vitima(real: float) -> void:
	_vitima_t -= real
	if _vitima_t <= 0.0 or not is_instance_valid(_filmado) or _filmado.boneco.queda == null or _filmado.boneco.queda.corpos.is_empty():
		_vitima_t = 0.0
		Tempo.drama = 1.0
		get_tree().call_group("tela", "torcer", 0.0)
		return
	var k := 1.0 - _vitima_t / VITIMA_TEMPO
	Tempo.drama = 0.30
	boneco.visible = true
	var cabeca: Vector3 = (_filmado.boneco.queda.corpos.get("cabeca", _filmado.boneco.queda.corpos["peito"]) as Node3D).global_position
	var o := _filmado.global_position + Vector3.UP * 1.25 + _vitima_dir.rotated(Vector3.UP, 0.35 * k * _vitima_lado) * lerpf(2.1, 1.65, k)
	camera.global_transform = Transform3D(Basis.looking_at(cabeca + Vector3.DOWN * 0.08 - o), o)
	camera.rotate_object_local(Vector3.BACK, 0.10 * _vitima_lado * (1.0 - k))
	camera.fov = lerpf(62.0, 44.0, smoothstep(0.0, 1.0, k))
	get_tree().call_group("tela", "torcer", 0.30 * (1.0 - k))

func _parar_na_parede(espaco: PhysicsDirectSpaceState3D, de: Vector3, ate: Vector3) -> Vector3:
	var e := SphereShape3D.new()
	e.radius = 0.16
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = e
	q.transform = Transform3D(Basis.IDENTITY, de)
	q.motion = ate - de
	# pulando a janela a lente passa pelo vao junto com ele
	q.collision_mask = 1 if _relogio < _sem_cerca else 1 | (1 << 7) | Cenario.SO_CAMERA
	var r := espaco.cast_motion(q)
	return de.lerp(ate, r[0])

# ------------------------------------------------------------------ dano e abates

## Onde o clipe do pulo tira o pe do chao, passa pelo alto e encosta de novo (segundos)
const PULO_SAI := 0.60
const PULO_ALTO := 0.95
const PULO_CHAO := 1.27
const PULO_FIM := 1.80

func _pose_do_pulo(d: float) -> void:
	var quer := 0.0
	if estado == Estado.NORMAL:
		if _encolhe > 0.0:
			_pulo_t = lerpf(0.24, PULO_SAI, 1.0 - _encolhe / PULO_ENCOLHE)
			quer = 1.0
		elif _pulou or _no_ar > 0.22:
			var vy := velocity.y / Tempo.vantagem()
			_pulo_t = lerpf(PULO_ALTO, PULO_SAI, clampf(vy / PULO, 0.0, 1.0)) if vy > 0.0 else lerpf(PULO_ALTO, PULO_CHAO - 0.02, clampf(-vy / PULO, 0.0, 1.0))
			quer = 1.0
		elif _amassa > 0.0:
			# amortece: rapido na descida, com calma na volta. Quem ja saiu correndo larga antes
			_pulo_t = lerpf(PULO_FIM, PULO_CHAO, _amassa)
			quer = 1.0 - smoothstep(0.2, 2.5, Vector2(velocity.x, velocity.z).length())
	_pulo_peso = move_toward(_pulo_peso, quer, d * (14.0 if quer > _pulo_peso else 6.0))
	boneco.pular(_pulo_t, _pulo_peso)

func levar_tiro(dano: float, _parte: String, osso: String, pos: Vector3, dir: Vector3) -> void:
	if estado == Estado.MORTO or not ativo or _vitima_t > 0.0:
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
	_parar_recarga()
	_quer_luneta = false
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
