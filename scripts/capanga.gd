class_name Capanga
extends CharacterBody3D
## Inimigo: fica de boa, percebe o jogador, troca tiro em rajada e se reposiciona.

signal caiu(capanga: Capanga, texto: String)

enum Estado { FOLGADO, ALERTA, CACANDO, ATIRANDO, MORTO, COBERTO, ESQUIVA }

const TIPOS := ["capanga1", "capanga2", "capanga3", "capanga4", "capanga5", "capanga6", "capanga7", "capanga8", "capanga9",
	"tamandua1", "tamandua2", "tamandua3", "tamandua4", "bruto", "guarda", "guarda2"]
## um tom por cima da roupa, pra dois iguais nao parecerem gemeos
const TONS := [Color.WHITE, Color("e4d8c8"), Color("ccd6da"), Color("d8c8c4"), Color("bdc0b6")]

const VEL := 3.7
## como cada um atira: tiros por rajada, espera entre eles, dano, chumbos, abertura
const JEITOS := {
	"pistola": [2, 4, 0.17, 0.26, 9.0, 1, 0.0], "revolver": [1, 2, 0.42, 0.6, 17.0, 1, -0.008],
	"aguia": [1, 2, 0.45, 0.65, 19.0, 1, -0.004], "doze": [1, 1, 0.9, 1.1, 6.0, 6, 0.045], "spas": [1, 2, 0.5, 0.65, 5.5, 7, 0.05],
	"metralha": [5, 9, 0.085, 0.1, 5.5, 1, 0.02], "thompson": [6, 11, 0.09, 0.105, 6.0, 1, 0.022], "ak": [3, 6, 0.11, 0.13, 8.5, 1, 0.012],
	"m4": [3, 6, 0.09, 0.105, 7.5, 1, 0.006], "scar": [2, 4, 0.12, 0.14, 11.0, 1, 0.004], "awm": [1, 1, 1.9, 2.6, 36.0, 1, -0.028], "machete": [1, 1, 0.8, 1.0, 26.0, 0, 0.0],
}

var estado := Estado.FOLGADO
var vida := 100.0
var boneco: Boneco
var jogador: Jogador
var tipo := 0
var voz := _tira_voz()       ## a mesma a vida toda
var arma := ""               ## vazio = sorteia
var vista := 28.0              ## a que distancia um folgado repara em quem chega pela frente
var ouvido := 3.6              ## e por tras
var teimoso := false           ## a cena manda: nem vendo ele reage antes da hora
var _suspeita := 0.0           ## vai enchendo enquanto ele ve o jogador; perto enche na hora
var _passada_tiro := randf_range(0.5, 1.2)
var _empurra := Vector3.ZERO
var aguarda_entrada := false  ## Já ocupa a sala, mas espera a entrada do jogador.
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
## ---- vida propria
var gesto_fixo := ""         ## a fase manda: sentado, bebe, anota... Vazio = vai trocando de pose sozinho
var ronda: Array = []        ## pontos por onde anda quando esta de boa
var _vai_ronda := 0
var _troca_gesto := randf_range(0.0, 3.0)
var _falando := 0.0
var _olha_pra: Node3D
## ---- briga
var bruto := false
var _pente := 0
var _abrigo := Vector3.INF
var _abrigo_baixo := false
var _espia := Vector3.INF
var _vezes := 0
var _folga_esquiva := randf_range(1.5, 4.0)
var _lado_esquiva := Vector3.ZERO
var _carregando := 0.0
var _agachado := false
static var _abrigos := {}    ## abrigo -> quem esta nele, pra dois nao irem pro mesmo canto
const DE_BOA := ["espera1", "espera2", "olha", "espera3", "coca", "olha2", "espera1", "tosse", "boceja", "nervoso"]

static var _vozes_no_baralho: Array = []
## Como baralho: so repete voz depois que todas sairam, pra dois da mesma turma nao gritarem igual
static func _tira_voz() -> int:
	if _vozes_no_baralho.is_empty():
		_vozes_no_baralho = range(Som.VOZES_DE_INIMIGO)
		_vozes_no_baralho.shuffle()
	return _vozes_no_baralho.pop_back()

func _ready() -> void:
	add_to_group("capangas")
	Balas.tiro_dado.connect(func() -> void:
		if aguarda_entrada:
			return
		if estado == Estado.FOLGADO and not teimoso and not de_paz:
			# ninguem ouve tiro e continua olhando pro nada
			var longe := global_position.distance_to(jogador.global_position)
			if longe < 48.0:
				acordar(longe / 60.0 + randf_range(0.1, 0.5))
			return
		if de_paz and estado == Estado.FOLGADO:
			de_paz = false
			acordar(randf_range(0.35, 0.9))
		elif estado != Estado.FOLGADO and randf() < 0.14 and _sem_ver < 0.3 and jogador._mira_mundo.distance_to(global_position + Vector3.UP * 1.2) < 1.3:
			_esquivar())
	collision_layer = 1 << 3
	collision_mask = 1 | (1 << 1) | (1 << 3) | (1 << 7) | (1 << 8)
	var c := CapsuleShape3D.new()
	c.radius = 0.3
	c.height = 1.7
	var f := CollisionShape3D.new()
	f.shape = c
	f.position.y = 0.85
	add_child(f)
	var nome: String = TIPOS[tipo % TIPOS.size()]
	boneco = Elenco.pegar(nome)
	if boneco:
		add_child(boneco)
		boneco.assumir(self, TONS.pick_random())
	else:
		boneco = Boneco.new()
		add_child(boneco)
		boneco.montar(nome, self, 1 << 2, TONS.pick_random())
	if arma == "":
		var r := randf()
		arma = "pistola" if de_paz or r < 0.5 else "revolver" if r < 0.7 else "metralha" if r < 0.87 else "spas"
	if arma != "pistola":
		boneco.empunhar(arma)
	vida *= Ajustes.dureza["vida"]
	bruto = TIPOS[tipo % TIPOS.size()] == "bruto"
	if bruto:
		voz = 3          # o parrudo tem a voz grossa
		vida = maxf(vida, 260.0)
	_pente = int(Armas.T[arma]["pente"])
	boneco.recarga.som.connect(func(n: String, vol: float, tom: float) -> void: Som.em(n, global_position + Vector3.UP * 1.2, vol - 5.0, tom))
	_nav = NavigationAgent3D.new()
	_nav.path_desired_distance = 0.5
	_nav.target_desired_distance = 0.6
	add_child(_nav)
	_giro = rotation.y
	rotation.y = 0.0
	_espera = randf_range(0.2, 0.5)
	_mira = boneco.posicao("Chest") + Basis(Vector3.UP, _giro) * Vector3(0, -0.6, 3)

func acordar(atraso := 0.0) -> void:
	# O alerta coletivo não atravessa a porta da próxima sala.
	if aguarda_entrada:
		return
	if estado == Estado.FOLGADO:
		de_paz = false
		teimoso = false
		boneco.gesto("", 0.22)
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
	boneco.perigo(0.0 if estado == Estado.MORTO or de_paz else 1.0)
	if estado == Estado.MORTO:
		return
	if aguarda_entrada:
		# a turma espera o jogador chegar na sala. Mas ninguem fica de estatua com ele parado na frente
		if visible and jogador.ativo and not has_meta("cena") and Engine.get_physics_frames() % 6 == get_instance_id() % 6 and global_position.distance_to(jogador.global_position) < 13.0 and absf(global_position.y - jogador.global_position.y) < 2.6 and _enxerga():
			aguarda_entrada = false
			acordar(0.35)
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
			var d := ate.length()
			if ve and jogador.ativo and not teimoso and (d < vista and na_frente or d < ouvido):
				# de longe leva um instante pra ter certeza; de perto e na hora. Quem nao sabe de nada estranha antes de sacar
				_suspeita += delta / (lerpf(0.10, 0.75, clampf(d / 17.0, 0.0, 1.0)) * (2.2 if de_paz else 1.0))
				_giro = rotate_toward(_giro, atan2(ate.x, ate.z), delta * 3.0)
			else:
				_suspeita = maxf(0.0, _suspeita - delta * 0.4)
			if _suspeita >= 1.0:
				acordar()
				for c: Capanga in get_tree().get_nodes_in_group("capangas"):
					if not c.teimoso and c.global_position.distance_to(global_position) < 26.0:
						c.acordar(0.2)
				_gritar("viu", 1.0)
			else:
				quer = _de_boa(delta)
		Estado.COBERTO:
			_no_abrigo(delta, ve)
		Estado.ESQUIVA:
			quer = _lado_esquiva * 1.45
			if _espera <= 0.0:
				_escolher(ve)
		Estado.ALERTA:
			_apontar(delta, 5.0)
			if _espera <= 0.0:
				_escolher(ve)
		Estado.CACANDO when Armas.lamina(arma):
			quer = _na_faca()
			_apontar(delta, 9.0)
		Estado.CACANDO:
			_apontar(delta, Ajustes.dureza["pressa"] * 0.7)
			quer = _seguir_caminho()
			if ve:
				_atirar_andando(delta)
			var chegou := _nav.is_navigation_finished()
			if _abrigo != Vector3.INF:
				# correndo pro abrigo; atira de passagem se der de cara com ele
				if chegou or global_position.distance_to(_abrigo) < 0.55:
					_entrar_no_abrigo()
				elif _espera <= -4.0:
					_largar_abrigo()
			elif ve and (_espera <= 0.0 or chegou):
				_comecar_rajada()
			elif chegou and _espera <= -0.5:
				_escolher(false)
				_espera = 1.0
		Estado.ATIRANDO:
			_apontar(delta, Ajustes.dureza["pressa"])
			if _tonto <= 0.0 and _espera <= 0.0 and _cadencia <= 0.0:
				if _pente <= 0:
					_ir_recarregar()
				elif _rajada > 0 and _sem_ver < 0.5:
					_disparar()
				elif _abrigo != Vector3.INF:
					_voltar_pro_abrigo()
				else:
					_escolher(ve)

	if estado != Estado.FOLGADO and _sem_ver > 6.0:
		_nao_se_perde(delta)
	if _carregando > 0.0:
		_carregando -= delta
		boneco.recarga.u = 1.0 - maxf(_carregando, 0.0) / _tempo_recarga()
		if _carregando <= 0.0:
			boneco.recarga.parar()
			_pente = int(Armas.T[arma]["pente"])
	_folga_esquiva -= delta
	if estado != Estado.FOLGADO:
		quer += _afastar()
	var h := Vector3(velocity.x, 0, velocity.z).move_toward(quer * (0.0 if _tonto > 0.0 else (VEL if not bruto else VEL * 0.72)), 22.0 * delta)
	var y := -0.5 if is_on_floor() else velocity.y - 13.0 * delta
	velocity = h + Vector3.UP * y
	move_and_slide()
	for i in get_slide_collision_count():
		var c := get_slide_collision(i)
		if c.get_collider() is RigidBody3D:
			(c.get_collider() as RigidBody3D).apply_impulse(-c.get_normal() * minf(3.0, (c.get_collider() as RigidBody3D).mass * 0.5), c.get_position() - (c.get_collider() as Node3D).global_position)
	_corpo(delta)

func _apontar(delta: float, pressa: float) -> void:
	var alvo := _visto + Vector3.UP * 1.2
	if _sem_ver < 0.6:
		alvo = _peito_do_jogador() + jogador.velocity * Vector3(1, 0.3, 1) / Tempo.vantagem() * float(Ajustes.dureza["adianta"])
	_mira = _mira.lerp(alvo, 1.0 - exp(-pressa * delta))
	var ate := _mira - global_position
	_giro = rotate_toward(_giro, atan2(ate.x, ate.z), delta * 7.0)

func _corpo(delta: float) -> void:
	boneco.rotation.y = _giro
	var inv := Basis(Vector3.UP, _giro).inverse()
	var l := inv * velocity
	# olhando pra +Z, a direita do boneco e -X
	boneco.locomover(Vector2(-l.x, l.z) / 5.2)
	var acordado := estado != Estado.FOLGADO and estado != Estado.ESQUIVA and not (estado == Estado.COBERTO and _espera > 0.0 and _carregando <= 0.0)
	_peso_mira = move_toward(_peso_mira, 1.0 if acordado and _tonto <= 0.0 else 0.0, delta * 4.0)
	boneco.mira.alvo = _mira
	boneco.mira.peso_braco = 0.0 if Armas.lamina(arma) else _peso_mira
	boneco.mira.peso_tronco = _peso_mira
	boneco.mira.peso_apoio = _peso_mira if velocity.length() < 1.0 else 0.0

## Nunca dois no mesmo palmo de chao: quem esta colado em outro abre pro lado
func _afastar() -> Vector3:
	if (Engine.get_physics_frames() + get_instance_id()) % 5 == 0:
		_empurra = Vector3.ZERO
		for c: Capanga in get_tree().get_nodes_in_group("capangas"):
			if c == self or c.estado == Estado.MORTO:
				continue
			var d := global_position - c.global_position
			d.y = 0.0
			var l := d.length()
			if l < 1.5:
				if l < 0.05:
					d = Vector3(randf() - 0.5, 0, randf() - 0.5)
				_empurra += d.normalized() * (1.5 - l) * 0.7
	return _empurra.limit_length(0.8)

## Correndo pro proximo canto ele nao para de atirar: menos tiro, menos pontaria
func _atirar_andando(delta: float) -> void:
	_passada_tiro -= delta
	if _passada_tiro > 0.0 or Armas.lamina(arma) or _carregando > 0.0 or _pente <= 0 or _tonto > 0.0 or _peso_mira < 0.8 or _cadencia > 0.0 or arma == "awm" or jogador._vitima_t > 0.0:
		return
	if global_position.distance_to(jogador.global_position) > 46.0:
		return
	if _rajada <= 0:
		_rajada = mini(int(JEITOS[arma][0]) + 1, _pente)
	_disparar(1.7)
	if _rajada <= 0:
		_passada_tiro = randf_range(0.5, 1.1) * float(Ajustes.dureza["andando"])

func _ir_para(p: Vector3) -> void:
	_nav.target_position = p

func _seguir_caminho() -> Vector3:
	if _nav.is_navigation_finished():
		return Vector3.ZERO
	var d := _nav.get_next_path_position() - global_position
	d.y = 0.0
	return d.normalized()

## Entre uma rajada e outra: procura onde se esconder, flanqueia ou segura a posicao
func _escolher(ve: bool) -> void:
	var ate := jogador.global_position - global_position
	var dist := ate.length()
	_levanta()
	if ve and randf() < (0.7 if bruto else 0.22) and _parado < 2.0:
		_parado += 1.0
		_comecar_rajada()
		return
	_parado = 0.0
	estado = Estado.CACANDO
	_espera = randf_range(0.7, 1.5)
	if not ve:
		if _sem_ver > 4.0 and _visto.distance_to(global_position) < 2.5:
			# chegou onde tinha visto e nada: vai no rumo do barulho
			_visto = jogador.global_position + Vector3(randf_range(-2.5, 2.5), 0, randf_range(-2.5, 2.5))
		_ir_para(_visto)
		_espera = 0.3
		if _sem_ver > 5.0:
			_gritar("perdeu", 0.12)
		return
	if not bruto and arma != "doze" and arma != "spas" and randf() < 0.62 and _achar_abrigo():
		_ir_para(_abrigo)
		_espera = 0.0
		return
	var lado := ate.normalized().cross(Vector3.UP) * (1.0 if randf() < 0.5 else -1.0)
	var passo := lado * randf_range(2.0, 4.0)
	var perto_bom := 4.5 if bruto or arma == "doze" or arma == "spas" else 9.0
	if dist > perto_bom:
		passo += ate.normalized() * 3.0
	elif dist < 3.5 and not bruto:
		passo -= ate.normalized() * 2.5
	_gritar("beirada", 0.12)
	_ir_para(global_position + passo)

# ------------------------------------------------------------------ abrigo

## Olha em volta por um canto onde o jogador nao acerta, de preferencia com fresta pra espiar
func _achar_abrigo() -> bool:
	_largar_abrigo()
	var mapa := get_world_3d().navigation_map
	var esp := get_world_3d().direct_space_state
	var olho := jogador.global_position + Vector3.UP * 1.45
	var melhor := INF
	var giro := randf() * TAU
	for i in 16:
		var p := NavigationServer3D.map_get_closest_point(mapa, global_position + Vector3(cos(giro + i * 2.4), 0, sin(giro + i * 2.4)) * (1.6 + 0.38 * i))
		p.y -= 0.2 if p.y > global_position.y + 0.1 else 0.0
		var d := p.distance_to(jogador.global_position)
		if d < 4.0 or absf(p.y - global_position.y) > 1.0:
			continue
		var dono: Variant = _abrigos.get(Vector3i((p * 1.2).round()))
		if is_instance_valid(dono) and dono != self and (dono as Capanga).estado != Estado.MORTO:
			continue
		var peito := not esp.intersect_ray(PhysicsRayQueryParameters3D.create(olho, p + Vector3.UP * 0.75, 1)).is_empty()
		if not peito:
			continue
		var cabeca := not esp.intersect_ray(PhysicsRayQueryParameters3D.create(olho, p + Vector3.UP * 1.55, 1)).is_empty()
		var fresta := Vector3.INF
		if cabeca:
			var l := (jogador.global_position - p).normalized().cross(Vector3.UP)
			for k: float in [0.9, -0.9, 1.4, -1.4]:
				var e := NavigationServer3D.map_get_closest_point(mapa, p + l * k)
				if e.distance_to(p) < 1.7 and esp.intersect_ray(PhysicsRayQueryParameters3D.create(olho, Vector3(e.x, p.y + 1.45, e.z), 1)).is_empty():
					fresta = Vector3(e.x, p.y, e.z)
					break
			if fresta == Vector3.INF:
				continue
		var nota := p.distance_to(global_position) + absf(d - 9.0) * 0.4 + (0.0 if not cabeca else 1.0)
		if nota < melhor:
			melhor = nota
			_abrigo = p
			_abrigo_baixo = not cabeca
			_espia = fresta
	if _abrigo == Vector3.INF:
		return false
	_abrigos[Vector3i((_abrigo * 1.2).round())] = self
	_vezes = randi_range(2, 4)
	return true

var _confere := 0.0
var _estava := Vector3.INF
## Sem ver o jogador faz tempo: vai atras do barulho. Se nem saiu do lugar, enganchou em movel, e volta pro chao de andar mais perto.
## Sem isto um so perdido segurava a porta da fase fechada
func _nao_se_perde(delta: float) -> void:
	_confere -= delta
	if _confere > 0.0:
		return
	_confere = 2.5
	_visto = jogador.global_position
	var parado := _estava.distance_to(global_position) < 0.35
	_estava = global_position
	if estado == Estado.CACANDO and not parado:
		return
	if parado and not is_zero_approx(_sem_ver):
		var q := NavigationServer3D.map_get_closest_point(get_world_3d().navigation_map, global_position + Vector3(randf_range(-1.2, 1.2), 0.1, randf_range(-1.2, 1.2)))
		if absf(q.y - global_position.y) < 0.8 and q.distance_to(global_position) < 2.5:
			global_position = q + Vector3.UP * 0.05
	_largar_abrigo()
	estado = Estado.CACANDO
	_ir_para(_visto)
	_espera = 0.3

func _largar_abrigo() -> void:
	if _abrigo != Vector3.INF:
		_abrigos.erase(Vector3i((_abrigo * 1.2).round()))
	_abrigo = Vector3.INF
	_espia = Vector3.INF
	_volta_pra = Vector3.INF
	_levanta()

func _agacha() -> void:
	if not _agachado:
		_agachado = true
		boneco.gesto("agachado", 0.28)

func _levanta() -> void:
	if _agachado:
		_agachado = false
		boneco.gesto("", 0.25)

func _entrar_no_abrigo() -> void:
	estado = Estado.COBERTO
	_espera = randf_range(0.5, 1.6)
	if _abrigo_baixo:
		_agacha()
	if _pente <= int(Armas.T[arma]["pente"]) / 3:
		_recarrega()

func _no_abrigo(delta: float, ve: bool) -> void:
	_apontar(delta, 5.0)
	# jogador deu a volta: o abrigo nao serve mais
	if ve and not _abrigo_baixo or global_position.distance_to(jogador.global_position) < 2.8:
		_largar_abrigo()
		_comecar_rajada()
		return
	if _carregando > 0.0 or _espera > 0.0:
		return
	if _vezes <= 0:
		_largar_abrigo()
		_escolher(ve)
		return
	_vezes -= 1
	if _abrigo_baixo:
		_levanta()
		_comecar_rajada()
		_sem_ver = 0.0
		_visto = jogador.global_position
		_espera = 0.42
	else:
		var volta := _abrigo
		_ir_para(_espia)
		estado = Estado.CACANDO
		_espera = 0.0
		_abrigo = Vector3.INF      # sai pra fresta como quem caca; atirou, volta
		_volta_pra = volta

var _volta_pra := Vector3.INF

func _voltar_pro_abrigo() -> void:
	_rajada = 0
	if _abrigo_baixo and global_position.distance_to(_abrigo) < 0.9:
		_entrar_no_abrigo()
	else:
		_ir_para(_abrigo)
		estado = Estado.CACANDO
		_espera = 0.0

func _tempo_recarga() -> float:
	var f: Dictionary = Armas.T[arma]
	return maxf(1.2, f["recarga"] * (1.0 if f["jeito"] != "tubo" else 2.4))

func _recarrega() -> void:
	if _carregando > 0.0 or Armas.lamina(arma):
		return
	_carregando = _tempo_recarga()
	if Armas.T[arma]["jeito"] != "tubo":
		boneco.recarga.comecar(arma, false)
	_gritar("carrega", 0.3)

func _ir_recarregar() -> void:
	_rajada = 0
	if _abrigo == Vector3.INF and _achar_abrigo():
		_ir_para(_abrigo)
		estado = Estado.CACANDO
		_espera = 0.0
	elif _abrigo != Vector3.INF:
		_voltar_pro_abrigo()
	else:
		estado = Estado.CACANDO
		_espera = 1.4
		_ir_para(global_position + (global_position - jogador.global_position).normalized() * 2.5)
	_recarrega()

## Levou susto ou esta na mira: rola pro lado que tiver espaco
func _esquivar() -> void:
	if bruto or _folga_esquiva > 0.0 or estado not in [Estado.ATIRANDO, Estado.CACANDO, Estado.ALERTA] or _carregando > 0.0 or _agachado:
		return
	_folga_esquiva = randf_range(3.5, 7.0)
	var ate := (jogador.global_position - global_position).normalized()
	var l := ate.cross(Vector3.UP).normalized() * (1.0 if randf() < 0.5 else -1.0)
	for k: float in [1.0, -1.0]:
		if not test_move(global_transform.translated(Vector3.UP * 0.1), l * k * 2.6):
			_lado_esquiva = l * k
			_largar_abrigo()
			estado = Estado.ESQUIVA
			_espera = 0.6
			_giro = atan2(_lado_esquiva.x, _lado_esquiva.z)
			boneco.rolar(0.62)
			Som.em("mergulho", global_position, -10.0, 1.2)
			return

## Quem vem de facao: corre pra cima e corta
func _na_faca() -> Vector3:
	var ate := jogador.global_position - global_position
	ate.y = 0.0
	_ir_para(jogador.global_position)
	if ate.length() > 1.45 or jogador.estado == Jogador.Estado.MORTO:
		return _seguir_caminho() * 1.3
	if _cadencia <= 0.0:
		_cadencia = randf_range(0.9, 1.3)
		var t := boneco.golpear(["corte", "corte_b"].pick_random(), false)
		Som.em("vento", global_position + Vector3.UP * 1.3, -4.0, 0.9)
		get_tree().create_timer(t[0], false).timeout.connect(func() -> void:
			if estado != Estado.MORTO and _tonto <= 0.0 and jogador.global_position.distance_to(global_position) < 1.9:
				jogador.levar_tiro(JEITOS["machete"][4], "tronco", "Torso", jogador.global_position + Vector3.UP * 1.3, ate.normalized()))
	return Vector3.ZERO

# ------------------------------------------------------------------ de boa

## Sem saber de nada: troca de pose, olha em volta, faz a ronda, conversa
func _de_boa(delta: float) -> Vector3:
	_falando -= delta
	if is_instance_valid(_olha_pra) and _falando > 0.0:
		var pra := _olha_pra.global_position - global_position
		_giro = rotate_toward(_giro, atan2(pra.x, pra.z), delta * 1.6)
	if not ronda.is_empty() and _falando <= 0.0:
		var p: Vector3 = ronda[_vai_ronda % ronda.size()]
		var falta := Vector3(p.x - global_position.x, 0, p.z - global_position.z)
		if falta.length() > 0.35:
			if _espera <= 0.0:
				boneco.gesto("", 0.35)
				_ir_para(p)
				var c := _seguir_caminho()
				if c.length() > 0.1:
					_giro = rotate_toward(_giro, atan2(c.x, c.z), delta * 4.0)
				return c * 0.36
		else:
			_vai_ronda += 1
			_espera = randf_range(2.0, 5.0)
			_troca_gesto = 0.0
	if gesto_fixo != "":
		boneco.gesto(gesto_fixo, 0.5)
		return Vector3.ZERO
	_troca_gesto -= delta
	if _troca_gesto <= 0.0 and _falando <= 0.0:
		var g: String = DE_BOA.pick_random()
		boneco.gesto(g, 0.6)
		_troca_gesto = clampf(boneco.duracao_do_gesto(g), 3.0, 9.0)
	return Vector3.ZERO

## A cena assume o olhar e as mãos até acabar ou ser pulada.
func interromper_conversa() -> void:
	_olha_pra = null
	_falando = 0.0
	_troca_gesto = 5.0
	gesto_fixo = ""
	boneco.expressao.falar(0.0)
	boneco.gesto("")

## Fala com alguem: gesticula enquanto dura o texto
func falar(segundos: float, pra: Node3D = null) -> void:
	boneco.expressao.falar(segundos)
	_falando = segundos
	_olha_pra = pra
	if gesto_fixo == "" or gesto_fixo.begins_with("fala"):
		boneco.gesto(["fala1", "fala2", "fala3", "fala_animada"].pick_random(), 0.35)

func escutar(segundos: float, quem: Node3D) -> void:
	boneco.expressao.falar(0.0)
	_falando = segundos
	_olha_pra = quem
	if gesto_fixo == "":
		boneco.gesto(["ouve", "concorda", "ouve", "nega"].pick_random(), 0.5)

const GRITOS := {
	"viu": ["Ali! Tá ali!", "Tá armado! Atira!", "Achei! Aqui, ó!", "Gente! Aqui!", "Larga essa arma!"],
	"ferido": ["Me acertou! Me acertou!", "Ai, caralho!", "Tô sangrando, gente!", "Minha perna, ai!"],
	"morreu": ["Caiu! Caiu mais um!", "Levanta, rapaz! Levanta!", "Fecha! Não deixa sair!", "Cê vai pagar por isso!"],
	"carrega": ["Carregando!", "Segura aí, acabou a bala!", "Me cobre aqui!"],
	"perdeu": ["Perdi de vista.", "Sumiu. Olha do outro lado.", "Cês tão vendo alguma coisa?"],
	"beirada": ["Vou pela beirada!", "Dá a volta! Por trás!", "Vai, vai, vai!"],
	"so_eu": ["Moço, eu tenho família.", "Tem alguém aí ainda?", "Hoje nem era o meu turno."],
}
static var _calado_ate := 0

func _gritar(tipo_: String, chance: float) -> void:
	var agora := Time.get_ticks_msec()
	if agora < _calado_ate or randf() > chance or estado == Estado.MORTO or not jogador.ativo:
		return
	if global_position.distance_to(jogador.global_position) > 22.0:
		return
	_calado_ate = agora + 4200
	var f := get_tree().current_scene as Fase
	if f and f.tela:
		var g: String = (GRITOS[tipo_] as Array).pick_random()
		var dura: float = Som.grito(g, voz, boneco.posicao("Head"))
		if dura > 0.0:
			boneco.expressao.falar(dura, true)
		f.tela.fala(g, 1.7, dura)

func _comecar_rajada() -> void:
	if Armas.lamina(arma):
		estado = Estado.CACANDO
		return
	if _volta_pra != Vector3.INF:
		_abrigo = _volta_pra
		_volta_pra = Vector3.INF
	if _carregando > 0.0:
		_ir_para(global_position)
		return
	estado = Estado.ATIRANDO
	if _abrigo == Vector3.INF and not bruto and randf() < 0.25 and global_position.distance_to(jogador.global_position) > 6.0:
		_agacha()          # ajoelha pra atirar melhor
	_rajada = randi_range(JEITOS[arma][0], JEITOS[arma][1])
	_espera = randf_range(0.22, 0.45) * float(Ajustes.dureza["espera"])     # tempinho pro jogador reagir

func _disparar(solto := 1.0) -> void:
	if not jogador.ativo and jogador.estado != Jogador.Estado.MORTO:
		_rajada = 0       # o Guto esta em cena, conversando: ninguem atira em cima da conversa
		return
	_rajada -= 1
	_pente -= 1
	var j: Array = JEITOS[arma]
	_cadencia = randf_range(j[2], j[3])
	if _rajada == 0:
		_cadencia = 0.45
	var boca := boneco.boca_da_arma()
	# a bala deles corre igual a do Guto: quem salva e nao ficar parado, porque a mira demora a acompanhar
	var erro: float = (maxf(j[6] + 0.030, 0.004) + 0.016 * minf(jogador.velocity.length() / 6.0, 1.4)) * float(Ajustes.dureza["erro"]) * solto
	var corre: float = Armas.T[arma]["vel"]
	var dano: float = j[4] * float(Ajustes.dureza["dano"])
	var dir := (_mira - boca).normalized()
	for i in int(j[5]):
		var x := (dir + Vector3(randf_range(-erro, erro), randf_range(-erro, erro) * 0.7, randf_range(-erro, erro))).normalized()
		Balas.disparar(boneco.posicao("Chest"), boca, x, corre * randf_range(0.9, 1.0) if j[5] > 1 else corre, dano, false)
	Efeitos.clarao(boca, dir, 0.85)
	boneco.pistola.atirou(false)
	Efeitos.capsula(boneco.janela_da_arma(), dir.cross(Vector3.UP).normalized())
	Som.em("tiro_inimigo" if arma == "pistola" else Armas.T[arma]["som"], boca, -4.0)
	boneco.mira.recuo = 1.0

var _ultimo_susto := -9999

func levar_tiro(dano: float, parte: String, osso: String, pos: Vector3, dir: Vector3) -> void:
	aguarda_entrada = false
	if estado == Estado.MORTO:
		return
	var mult: float = {"cabeca": 4.0, "tronco": 1.25, "membro": 0.75}[parte]
	vida -= dano * mult
	# escopeta de perto na cabeca nao deixa ninguem de pe, nem que so um chumbo tenha pegado ali
	var some := parte == "cabeca" and Armas.estoura(Balas.tipo, Balas.andou)
	if some and not bruto and Armas.T.get(Balas.tipo, {}).get("chumbos", 1) > 1:
		vida = 0.0
	Som.em("carne", pos, 0.0)
	if parte == "cabeca":
		Som.tocar("cabeca", -7.0)
	if vida <= 0.0:
		_morrer(parte == "cabeca", osso, dir, some)
		Efeitos.golfada(pos, dir, Armas.quanto_sangra(Balas.tipo, Balas.andou) * (1.5 if parte == "cabeca" else 1.0))
		return
	boneco.sentir()
	Som.em("dor", pos, -5.0)
	# o primeiro tiro tranca; os seguintes nao seguram ele pra sempre no lugar
	var agora := Time.get_ticks_msec()
	_tonto = 0.08 if bruto else 0.28 if agora - _ultimo_susto > 900 or parte == "cabeca" else 0.07
	if _tonto > 0.2:
		_ultimo_susto = agora
	velocity += dir * 1.6 * (0.3 if bruto else 1.0)
	_gritar("ferido", 0.4)
	jogador.acertou.emit(false, false)
	if estado == Estado.FOLGADO:
		acordar()
		get_tree().call_group("capangas", "acordar", 0.2)

## Coronhada, soco ou pontape
func levar_golpe(dano: float, dir: Vector3) -> void:
	aguarda_entrada = false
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

func _morrer(cabeca: bool, osso: String, dir: Vector3, some := false) -> void:
	_largar_abrigo()
	boneco.recarga.parar()
	boneco.recarga.peso = 0.0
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
	if some and boneco.queda:
		boneco.queda.estourar_cabeca(dir)
	var texto := jogador.registrar_abate(cabeca, global_position.distance_to(jogador.global_position))
	jogador.acertou.emit(cabeca, true)
	jogador.talvez_filmar(self, cabeca, get_tree().get_nodes_in_group("capangas").filter(func(c: Capanga) -> bool: return c.estado != Estado.FOLGADO).is_empty())
	get_tree().call_group("capangas", "acordar", 0.2)
	var outros := get_tree().get_nodes_in_group("capangas").filter(func(c: Capanga) -> bool: return c.estado != Estado.FOLGADO and c.global_position.distance_to(global_position) < 14.0)
	if not outros.is_empty():
		(outros.pick_random() as Capanga)._gritar("so_eu" if outros.size() == 1 and randf() < 0.35 else "morreu", 0.6)
	caiu.emit(self, texto)
	get_tree().create_timer(1.6).timeout.connect(func() -> void:
		if boneco.queda and not boneco.queda.corpos.is_empty():
			Efeitos.poca((boneco.queda.corpos["peito"] as Node3D).global_position))

func sumir() -> void:
	if boneco.queda:
		boneco.queda.limpar()
	queue_free()
