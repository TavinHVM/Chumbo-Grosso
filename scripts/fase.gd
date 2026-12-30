class_name Fase
extends Node3D
## O que toda fase tem em comum: clima, chuva, jogador, tela, inimigos em ondas, recomeco e passagem pra proxima.

## luz que pinta so gente e coisa solta; o cenario ja tem essa luz assada
const SO_GENTE := 0xFFFFF & ~Cenario.CAMADA

static var pular_menu := false      ## recomeco e troca de fase entram direto no jogo
static var marco := 0               ## ate onde o jogador ja chegou nesta fase; quem morre volta daqui
## o que cada um carrega de uma fase pra outra, e como estava no ultimo ponto de volta: {"guto": [armas, na mao, cafes]}
static var mochila := {}
static var no_marco := {}
static var resolvidos: Array = []     ## segredo ja aberto nesta fase: quem morre depois nao abre de novo
static var sem_fim := false         ## bar em ondas pra sempre, sem historia

# ------------------------------------------------------------------ partida guardada

## Onde a campanha parou, pra quem fecha o jogo no meio. Grava ao entrar na fase, a cada ponto de volta e na passagem pra proxima.
## Teste nao grava por cima da partida de ninguem: so com PARTIDA=<arquivo>.
static func _arquivo_da_partida() -> String:
	if OS.has_environment("PARTIDA"):
		return OS.get_environment("PARTIDA")
	if DisplayServer.get_name() == "headless" or OS.has_environment("SEM_TELA_CHEIA"):
		return ""
	return "user://partida.cfg"

static func gravar_partida(cena: String, ate: int) -> void:
	var arq := _arquivo_da_partida()
	if arq == "" or sem_fim or cena == "":
		return
	var c := ConfigFile.new()
	c.set_value("partida", "versao", 1)
	c.set_value("partida", "cena", cena)
	c.set_value("partida", "marco", ate)
	c.set_value("partida", "mochila", mochila)
	c.set_value("partida", "no_marco", no_marco if ate > 0 else {})
	c.set_value("partida", "resolvidos", resolvidos if ate > 0 else [])
	c.save(arq)

static func apagar_partida() -> void:
	var arq := _arquivo_da_partida()
	if arq != "" and FileAccess.file_exists(arq):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(arq))

## Vazio se nao tem partida, ou se o arquivo e de outra versao
static func partida() -> Dictionary:
	var arq := _arquivo_da_partida()
	var c := ConfigFile.new()
	if arq == "" or c.load(arq) != OK or int(c.get_value("partida", "versao", 0)) != 1:
		return {}
	var cena := str(c.get_value("partida", "cena", ""))
	for i in FASES.size():
		if FASES[i][1] == cena and ResourceLoader.exists(cena):
			return {"cena": cena, "nome": FASES[i][0], "numero": i + 1, "marco": int(c.get_value("partida", "marco", 0)),
				"mochila": _so_o_que_existe(c.get_value("partida", "mochila", {})), "no_marco": _so_o_que_existe(c.get_value("partida", "no_marco", {})),
				"resolvidos": c.get_value("partida", "resolvidos", [])}
	return {}

static func _so_o_que_existe(m: Variant) -> Dictionary:
	var bom := {}
	if m is Dictionary:
		for quem: Variant in m:
			var x: Variant = m[quem]
			if x is Array and x.size() == 3 and x[0] is Dictionary:
				var tem := {}
				for t: Variant in x[0]:
					if Armas.T.has(t) and x[0][t] is Dictionary and (x[0][t] as Dictionary).has_all(["tem", "balas", "reserva"]):
						tem[t] = x[0][t]
				bom[quem] = [tem, x[1], int(x[2])]
	return bom

static func continuar(arvore: SceneTree) -> void:
	var p := partida()
	if p.is_empty():
		return
	sem_fim = false
	pular_menu = true
	marco = p["marco"]
	mochila = p["mochila"]
	no_marco = p["no_marco"]
	resolvidos = (p["resolvidos"] as Array).duplicate()
	Tempo.zerar()
	arvore.change_scene_to_file(p["cena"])

var jogador: Jogador
var tela: Tela
var onda := 0
var abates := 0
var _vivos := 0
var armas_da_turma: Array = []     ## de onde sai a arma de quem nao tem uma marcada; repetir o nome aumenta a chance
var _corpos: Array[Capanga] = []
var _ventiladores: Array[Node3D] = []
var _piscantes: Array = []
var _relogio := 0.0
var _regiao: NavigationRegion3D
var _ambiente: Environment
var _claridade := 1.0
var _tem_sonda := false
var _gatilhos: Array = []
var raio_de_andar := 0.4
var celula := 0.1                  ## malha de caminho: fase aberta e grande usa 0.2
var _usaveis: Array = []
var _falando := 0                  ## numero da conversa em andamento; conversa nova cala a velha

## Todas as fases, na ordem: [nome no menu, cena, quadrinho que vem antes]
const FASES := [
	["Bar do Tonho", "res://cenas/boteco.tscn", "abertura"], ["A Estação", "res://cenas/estacao.tscn", "lacre"],
	["Hotel Beira-Mar", "res://cenas/hotel.tscn", "hotel"], ["Frigorífico Boi Sereno", "res://cenas/frigorifico.tscn", "frigorifico"],
	["Praça Cívica", "res://cenas/praca.tscn", "praca"], ["Secretaria do Frio", "res://cenas/secretaria.tscn", "secretaria"],
	["Galeria do Botafogo", "res://cenas/galeria.tscn", "galeria"],
]

# ---- cada fase preenche a sua parte ----
func montar() -> void: pass
func nascimento() -> Array: return [Vector3.ZERO, 0.0]
func area_de_andar() -> AABB: return AABB(Vector3(-17, -0.5, -11), Vector3(34, 2.6, 27.5))
func abertura() -> void: pass
func aviso_de_espera() -> String: return "O Tonho está abrindo o bar..."
## De onde a camera olha enquanto o menu esta aberto: [lugar, pra onde olha, abertura da lente]
func camera_do_menu() -> Array: return []
## Com quem se joga: "guto" ou "celine"
func quem_joga() -> String: return "guto"
## Armas que o jogador ja traz: {tipo: quantas}. A municao vem cheia
func bagagem() -> Dictionary: return {"pistola": 1}
func soltar_onda() -> void: pass
func onda_limpa() -> void: nova_onda()
## Quem aparece no meio da fase: {tipo: quantos}. Ficam montados de antemao (ver Elenco); o resto e montado na hora
func elenco() -> Dictionary: return {9: 4, 10: 4, 11: 4, 12: 4}

func _ready() -> void:
	Tempo.zerar()
	Balas.limpar()
	Efeitos.limpar()
	if marco == 0:
		no_marco.clear()
		resolvidos.clear()
	if scene_file_path == FASES[0][1]:
		mochila.clear()
	montar()
	if not _tem_sonda:
		push_error("a fase subiu sem o mapa de luz")     # o boteco ficou assim um dia inteiro sem ninguem notar
	_por_objetos()
	_por_marcas()
	_malha_de_caminho(area_de_andar())
	jogador = Jogador.new()
	jogador.quem = quem_joga()
	jogador.por_bagagem(bagagem())
	var traz: Dictionary = no_marco if marco > 0 and no_marco.has(quem_joga()) else mochila
	if traz.has(quem_joga()) and not sem_fim:
		jogador.abrir_mochila(traz[quem_joga()])
	jogador.position = nascimento()[0]
	jogador.guinada = nascimento()[1]
	add_child(jogador)
	var espelho := Espelho.new()
	add_child(espelho)
	espelho.ligar(jogador.camera)
	Grafico.preparar(_ambiente, jogador.camera, espelho)
	tela = Tela.new()
	tela.jogador = jogador
	tela.espera = aviso_de_espera()
	add_child(tela)
	tela.comecar.connect(_comecar)
	tela.de_novo.connect(_recomecar)
	jogador.acertou.connect(tela.acerto)
	jogador.morreu.connect(func() -> void: tela.fim(onda, abates))
	Som.ambiente()
	if OS.has_environment("GRAVA") and ResourceLoader.exists("res://ferramentas/teste/gravador.gd"):
		add_child((load("res://ferramentas/teste/gravador.gd") as GDScript).new())
	_aquecer()

## Cadeira, tambor, lixo, garrafa: a lista de cada fase fica em assets/cenario/<fase>_objetos.json (ferramentas/teste/semeia.gd)
func _por_objetos() -> void:
	var arq := Cenario.PASTA + scene_file_path.get_file().get_basename() + "_objetos.json"
	if not FileAccess.file_exists(arq):
		return
	var linha := 0
	for o: Array in JSON.parse_string(FileAccess.get_file_as_string(arq)):
		linha += 1
		por_objeto(o[0], Vector3(o[1], o[2], o[3]), Vector3(o[4], o[5], o[6]), int(o[7]), Color(o[8]) if o.size() > 8 else Color.WHITE).set_meta("linha", linha)

## Pichacao, cartaz rasgado, reboco caido, umidade, folha no chao: colado por cima da parede assada (ferramentas/espalha_marcas.py)
func _por_marcas() -> void:
	var arq := Cenario.PASTA + scene_file_path.get_file().get_basename() + "_marcas.json"
	if not FileAccess.file_exists(arq):
		return
	var tam: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(Cenario.PASTA + "marcas/marcas.json"))
	for m: Array in JSON.parse_string(FileAccess.get_file_as_string(arq)):
		if tam.has(m[0]):
			por_marca(m[0], tam[m[0]], Vector3(m[1], m[2], m[3]), Vector3(m[4], m[5], m[6]), deg_to_rad(m[7]), m[8], m[9])

func por_marca(nome: String, d: Dictionary, pos: Vector3, n: Vector3, giro := 0.0, escala := 1.0, forca := 1.0) -> Decal:
	var no_chao := n.y > 0.7
	var q := Decal.new()
	q.texture_albedo = load(Cenario.PASTA + "marcas/%s.png" % nome)
	if d["n"]:
		q.texture_normal = load(Cenario.PASTA + "marcas/%s_n.png" % nome)
	q.cull_mask = Cenario.CAMADA | (Espelho.CAMADA_CHAO | 1 if no_chao else 0)
	q.size = Vector3(float(d["l"]) * escala, 0.05 if no_chao else 0.18, float(d["a"]) * escala)
	q.modulate = Color(1, 1, 1, forca)
	q.normal_fade = 0.55
	q.upper_fade = 0.02
	q.lower_fade = 0.02
	q.distance_fade_enabled = true
	q.distance_fade_begin = 34.0
	q.distance_fade_length = 10.0
	var z := Vector3.BACK if no_chao else Vector3.DOWN
	var x := n.cross(z).normalized()
	add_child(q)
	q.global_transform = Transform3D(Basis(x, n, x.cross(n)).orthonormalized().rotated(n, giro), pos)
	return q

func por_objeto(nome: String, pos: Vector3, giro := Vector3.ZERO, modo := Objeto.Modo.SOLTO, cor := Color.WHITE) -> Objeto:
	var o := Objeto.novo(nome, Transform3D(Basis.from_euler(giro * PI / 180.0), pos), modo as Objeto.Modo, cor)
	add_child(o)
	if o.modo == Objeto.Modo.PRESO and pos.y < 100.0:
		# os capangas dao a volta no que nao sai do lugar
		var s := StaticBody3D.new()
		s.collision_layer = 1 << 8
		s.collision_mask = 0
		s.add_to_group("chao_nav")
		for c in o.get_children():
			if c is CollisionShape3D:
				s.add_child(c.duplicate())
		o.add_child(s)
	return o

func _exit_tree() -> void:
	Elenco.limpar()

func _montar_elenco() -> void:
	var antes := Time.get_ticks_msec()
	for t: String in Armas.T:
		Arma.peca(t, "corpo").free()
		Arma._material(t)
	var fila: Array[String] = []
	var e := elenco()
	for t: int in e:
		for i in int(e[t]):
			fila.append(Capanga.TIPOS[t])
	for nome in fila:
		Elenco.montar_um(nome, self)
		if Time.get_ticks_msec() - antes > 60:
			antes = Time.get_ticks_msec()
			await get_tree().process_frame
	# um de cada na frente da lente, com e sem a demao vermelha, pra placa conhecer todos antes do tiroteio
	var vistos: Array[Boneco] = []
	for t: int in e:
		var b := Elenco.pegar(Capanga.TIPOS[t])
		if b:
			add_child(b)
			b.global_position = jogador.camera.global_position - jogador.camera.global_basis.z * 3.0 + Vector3.DOWN
			b._marcar(vistos.size() % 2 == 0)
			vistos.append(b)
	for i in 3:
		await get_tree().process_frame
	for b in vistos:
		b._marcar(false)
		remove_child(b)
		Elenco.devolver(b)

## Desenha tudo uma vez por tras da tela preta antes de liberar o menu
func _aquecer() -> void:
	tela.cortina(true)
	var cam := jogador.camera
	await _montar_elenco()
	# na segunda rodada a placa ja conhece tudo, basta esperar a cena assentar
	var frio := not Efeitos.quente
	for i in 14 if frio else 6:
		await get_tree().process_frame
		if frio and (i == 3 or i == 7):
			var f := -cam.global_basis.z
			Efeitos.aquecer(cam.global_position + f * 2.4 + Vector3.UP * 0.2, f)
			Balas.disparar(cam.global_position + f, cam.global_position + f * 1.2, f, 40.0, 0.0, i == 3)
	Efeitos.limpar()
	Balas.limpar()
	tela.cortina(false)
	if pular_menu:
		tela._apertou()
	elif not jogador.ativo:
		_enquadrar_menu()

func _enquadrar_menu() -> void:
	Som.musica_do_menu(true)
	Som.calar(true)
	var c := camera_do_menu()
	if c.is_empty():
		return
	jogador.set_process(false)
	jogador.camera.global_position = c[0]
	jogador.camera.look_at(c[1])
	jogador.camera.fov = c[2]

var _marco_gravado := -1

func _comecar() -> void:
	_marco_gravado = marco
	gravar_partida(scene_file_path, marco)
	jogador.camera.fov = Ajustes.visao
	jogador.set_process(true)
	jogador.guinada = nascimento()[1]
	jogador.ativo = true
	Som.musica_do_menu(false)
	Som.calar(false)
	nova_onda()
	abertura()

func _recomecar() -> void:
	Tempo.zerar()
	get_tree().paused = false
	pular_menu = true
	get_tree().reload_current_scene()

# ------------------------------------------------------------------ ondas

# ------------------------------------------------------------------ inimigos

func nova_onda() -> void:
	onda += 1
	while _corpos.size() > 6:
		(_corpos.pop_front() as Capanga).sumir()
	soltar_onda()
	tela.onda("ONDA %d" % onda)

func por_capanga(p: Vector3, giro: float, tipo: int, de_paz := false, arma := "", vida := 100.0) -> Capanga:
	var espera := false
	# no meio do jogo ninguem brota na frente do jogador: se ele esta vendo este ponto, o sujeito vem de outro canto
	if jogador and jogador.ativo and not jogador.filmando and is_inside_tree() and Engine.get_process_frames() > 60 and (a_vista(p) or p.distance_to(jogador.global_position) < 4.0):
		var outro := _canto_escondido(p)
		if outro != Vector3.INF:
			p = outro
		else:
			espera = true
	var c := Capanga.new()
	c.arma = arma if arma != "" else ("" if armas_da_turma.is_empty() else String(armas_da_turma.pick_random()))
	c.vida = vida
	c.tipo = tipo
	c.jogador = jogador
	c.de_paz = de_paz
	c.position = p + Vector3.UP * 0.05
	c.rotation.y = giro
	add_child(c)
	if OS.has_environment("GRAVA"):
		print("ELENCO %d no meio %s" % [tipo, jogador != null and jogador.ativo])
	c.caiu.connect(_caiu)
	_vivos += 1
	if espera:
		_so_quando_nao_olhar(c)
	return c

## O ponto pisavel mais perto deste: posto no olho, o lugar pode cair dentro de um movel
func _no_piso(p: Vector3) -> Vector3:
	var q := NavigationServer3D.map_get_closest_point(get_world_3d().navigation_map, p)
	return Vector3(q.x, p.y, q.z) if q.distance_to(p) < 3.0 and absf(q.y - p.y) < 0.8 else p

## Lugar aberto, sem canto pra se esconder: o sujeito so passa a existir quando o jogador olha pra outro lado
func _so_quando_nao_olhar(c: Capanga) -> void:
	c.visible = false
	c.process_mode = Node.PROCESS_MODE_DISABLED
	var camada := c.collision_layer
	c.collision_layer = 0
	for i in 120:
		await get_tree().create_timer(0.1, false).timeout
		if not is_instance_valid(c) or not is_inside_tree():
			return
		if i % 12 == 11:
			var p := _canto_escondido(c.global_position)
			if p != Vector3.INF:
				c.global_position = p + Vector3.UP * 0.05
		if not a_vista(c.global_position) and c.global_position.distance_to(jogador.global_position) > 4.0:
			break
	c.visible = true
	c.collision_layer = camada
	c.process_mode = Node.PROCESS_MODE_INHERIT

## O jogador esta vendo este ponto agora? (dentro da lente e sem parede na frente)
func a_vista(p: Vector3) -> bool:
	if jogador == null or not is_inside_tree():
		return false
	var cam := jogador.camera
	for h: float in [0.3, 1.0, 1.75]:
		var q := p + Vector3.UP * h
		if cam.is_position_in_frustum(q) and q.distance_to(cam.global_position) < 60.0:
			var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(cam.global_position, q, 1))
			if r.is_empty():
				return true
	return false

## Chegam um atras do outro, ja procurando briga. Ninguem brota na cara do jogador: cada um espera
## um dos lugares ficar fora de vista; se nenhum fica, entra pelo mais longe
func chegando(portas: Array, n: int, tipos := [3, 4, 5, 6, 7, 8, 4], ao_cair := Callable()) -> void:
	_vivos += n
	for i in n:
		_entrar(portas, i, tipos, ao_cair)

func _entrar(portas: Array, i: int, tipos: Array, ao_cair: Callable) -> void:
	await get_tree().create_timer(0.3 + i * 0.7).timeout
	var lugar := await _esperar_abrigo(portas, i)
	if not is_inside_tree() or lugar == Vector3.INF:
		return
	_vivos -= 1
	var cara := por_capanga(lugar, 0.0, tipos.pick_random())
	if ao_cair.is_valid():
		cara.caiu.connect(ao_cair)
	cara.acordar()

## O Frigorífico também conta os reforços que ainda estão por chegar.
func _esperar_abrigo(portas: Array, i: int, folga := 0.32) -> Vector3:
	var esperou := 0.0
	var lugar := Vector3.INF
	while is_inside_tree():
		for k in portas.size():
			# Teste a posicao final, ja com a folga que separa quem vem da mesma porta.
			var p: Vector3 = portas[(i + k) % portas.size()]
			p += Vector3(randf_range(-folga, folga), 0, randf_range(-folga, folga))
			if escondido(p, 9.0) and (_tapado(p) or p.distance_to(jogador.global_position) > 46.0):
				lugar = p
				break
		if lugar == Vector3.INF and esperou > 4.0:
			lugar = _canto_escondido(portas[i % portas.size()])
		if lugar != Vector3.INF:
			break
		esperou += 0.35
		await get_tree().create_timer(0.35, false).timeout
	return lugar

## Da pra alguem aparecer aqui sem o jogador perceber? Longe, e nem na tela nem a um giro de cabeca dela
func escondido(p: Vector3, longe := 9.0) -> bool:
	if jogador == null:
		return true
	var j := jogador.global_position
	if p.distance_to(j) < longe:
		# perto so vale com parede no meio
		return p.distance_to(j) > 5.0 and _tapado(p)
	return not a_vista(p) and (_tapado(p) or p.distance_to(j) > 26.0)

func _tapado(p: Vector3) -> bool:
	var olhos := [jogador.camera.global_position, jogador.global_position + Vector3.UP * 1.5]
	for o: Vector3 in olhos:
		# Um poste fino pode tapar o centro e deixar os dois ombros visiveis.
		var lado := (o - p).cross(Vector3.UP).normalized() * 0.38
		for ponto: Vector3 in [p + Vector3.UP, p + Vector3.UP * 0.3, p + Vector3.UP * 1.65, p + Vector3.UP * 1.85, p + lado + Vector3.UP * 1.4, p - lado + Vector3.UP * 1.4]:
			if get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(o, ponto, 1)).is_empty():
				return false
	return true

## Nenhum lugar combinado serve: acha outro na malha de caminho, atras de parede, perto de onde ele viria
func _canto_escondido(perto: Vector3) -> Vector3:
	var mapa := get_world_3d().navigation_map
	var melhor := Vector3.INF
	var nota := 1e9
	for i in 90:
		var a := randf() * TAU
		var p := NavigationServer3D.map_get_closest_point(mapa, jogador.global_position + Vector3(cos(a), 0, sin(a)) * randf_range(9.0, 30.0 if i < 50 else 48.0))
		if absf(p.y - jogador.global_position.y) > 4.5 or not escondido(p, 9.0):
			continue
		# A malha de navegação atravessa até portas trancadas. Não troque
		# o guarda de andar nem o ponha do outro lado de uma parede.
		if absf(p.y - perto.y) > 0.85:
			continue
		var alto := Vector3.UP * 1.28
		var divisoria := PhysicsRayQueryParameters3D.create(perto + alto, p + alto, 1)
		if not get_world_3d().direct_space_state.intersect_ray(divisoria).is_empty():
			continue
		var c := NavigationServer3D.map_get_path(mapa, p, jogador.global_position, true)
		if c.is_empty() or c[c.size() - 1].distance_to(jogador.global_position) > 1.5:
			continue
		# Prefere cobertura de verdade. So usa a retaguarda em patio sem abrigo.
		var n := p.distance_to(perto) + (0.0 if _tapado(p) else 100.0)
		if n < nota:
			nota = n
			melhor = p
	return melhor

func _caiu(c: Capanga, texto: String) -> void:
	_vivos -= 1
	abates += 1
	_corpos.append(c)
	tela.bonus(texto)
	if _vivos > 0:
		return
	# ultimo da onda: segura a camera lenta mais um pouco pra ver o tombo
	jogador._lento_ate = maxf(jogador._lento_ate, jogador._relogio + 0.9)
	await get_tree().create_timer(1.6, false, false, true).timeout
	if jogador.estado == Jogador.Estado.MORTO:
		return
	jogador.cafes = mini(3, jogador.cafes + 1)
	onda_limpa()

func depois(segundos: float, faz: Callable) -> void:
	await get_tree().create_timer(segundos, false, false, true).timeout
	if is_inside_tree() and jogador.estado != Jogador.Estado.MORTO:
		faz.call()

## Cena com o jogo rodando (ver Filme)
func filmar(planos: Array, no_fim := Callable()) -> void:
	var f := Filme.new()
	f.fase = self
	f.planos = planos
	f.no_fim = no_fim
	add_child(f)

## Escada de marinheiro: [pe da escada, altura do topo, pra que lado ela olha]. Sobe quem anda contra ela
var escadas: Array = []
func escada_de_mao(pe: Vector3, topo: float, olha: Vector3) -> void:
	escadas.append([pe, topo, olha])

func ir_para_fase(cena: String) -> void:
	marco = 0
	no_marco.clear()
	resolvidos.clear()
	mochila[jogador.quem] = jogador.fechar_mochila()
	pular_menu = true
	jogador.ativo = false
	await tela.escurecer(1.2)
	Tempo.zerar()
	var depois: String = Quadrinho.HISTORIAS[cena.trim_prefix("quadrinho:")][0] if cena.begins_with("quadrinho:") else cena
	if depois == "":
		apagar_partida()          # acabou a historia
	else:
		gravar_partida(depois, 0)
	if cena.begins_with("quadrinho:"):
		Quadrinho.abrir(get_tree(), cena.trim_prefix("quadrinho:"))
	else:
		get_tree().change_scene_to_file(cena)

## Faz alguma coisa uma vez so, quando o jogador entra na caixa. Com numero, vira ponto de volta.
func gatilho(centro: Vector3, tam: Vector3, faz: Callable, numero := 0) -> void:
	if numero > 0 and numero <= marco:
		return
	_gatilhos.append([AABB(centro - tam * 0.5, tam), faz, numero])

func _physics_process(_d: float) -> void:
	if jogador == null or not jogador.ativo or jogador.estado == Jogador.Estado.MORTO:
		return
	_procurar_usavel()
	if marco != _marco_gravado:
		_marco_gravado = marco
		gravar_partida(scene_file_path, marco)
	for g: Array in _gatilhos:
		if (g[0] as AABB).has_point(jogador.global_position + Vector3.UP * 0.5):
			_gatilhos.erase(g)
			if g[2] > 0:
				marco = maxi(marco, g[2])
				no_marco[jogador.quem] = jogador.fechar_mochila()
			(g[1] as Callable).call()
			return

# ------------------------------------------------------------------ usar, ler, conversar

## Coisa que se usa com E: gaveta, disjuntor, telefone, valvula. Devolve a ficha, pra apagar ou mudar o texto depois
func usavel(pos: Vector3, texto: String, faz: Callable, raio := 1.5, repete := false) -> Dictionary:
	var u := {"pos": pos, "texto": texto, "faz": faz, "raio": raio, "repete": repete, "ligado": true}
	_usaveis.append(u)
	return u

var _perto := {}

func _procurar_usavel() -> void:
	var melhor := {}
	var nota := 99.0
	var olho := jogador.global_position + Vector3.UP * 1.2
	for u: Dictionary in _usaveis:
		if not u["ligado"]:
			continue
		var ate: Vector3 = (u["pos"] as Vector3) - olho
		var d := Vector2(ate.x, ate.z).length()
		if d > u["raio"] or absf(ate.y) > 1.6:
			continue
		var ang := jogador._dir_mundo(Vector2(0, 1)).angle_to(Vector3(ate.x, 0, ate.z)) if d > 0.35 else 0.0
		if ang < 1.35 and d + ang < nota:
			nota = d + ang
			melhor = u
	_perto = melhor
	tela.dica(("%s   %s" % [Ajustes.nome_da_tecla("usar"), melhor["texto"]]) if not melhor.is_empty() else "")

## O jogador apertou E. Devolve true se tinha o que usar
var sem_usar_ate := 0

func usar() -> bool:
	# a mesma tecla fecha o papel: sem esta folga ela fechava e abria de novo no mesmo aperto
	if _perto.is_empty() or not _perto["ligado"] or Engine.get_physics_frames() < sem_usar_ate:
		return false
	var u := _perto
	if not u["repete"]:
		u["ligado"] = false
	(u["faz"] as Callable).call()
	return true

## Papel que se le: bilhete, jornal, ficha. O jogo para enquanto le
func bilhete(pos: Vector3, titulo: String, corpo: String, giro := 0.0, depois_de_ler := Callable()) -> Node3D:
	var n := Node3D.new()
	n.position = pos
	n.rotation_degrees.y = giro
	add_child(n)
	Obra.caixa(n, Vector3(0.15, 0.002, 0.21), Obra.liso(Color("cfc5a8"), 0.9, 0.0, 0.05), Vector3.ZERO, Vector3.ZERO, false)
	for i in 6:
		Obra.caixa(n, Vector3(0.11 - 0.03 * (i % 3) * 0.6, 0.0005, 0.004), Obra.liso(Color("3a342c"), 0.9), Vector3(-0.005, 0.0014, -0.07 + i * 0.024), Vector3.ZERO, false)
	usavel(pos, "Ler", func() -> void: tela.ler(titulo, corpo, depois_de_ler), 1.6, true)
	return n

## Falas uma atras da outra: [[texto, segundos de folga], ...]. Uma conversa nova interrompe a anterior
func conversa(falas: Array, no_fim := Callable()) -> void:
	_falando += 1
	var eu := _falando
	for f: Array in falas:
		if eu != _falando or not is_inside_tree() or jogador.estado == Jogador.Estado.MORTO:
			return
		var tempo := Tela.tempo_da_frase(f[0], f[1])
		if String(f[0]).begins_with(jogador.quem.to_upper() + ":"):
			jogador.boneco.expressao.falar(tempo)
		else:
			var nome := String(f[0]).get_slice(":", 0).to_lower().replace("í", "i").replace("á", "a").replace("ã", "a").replace("é", "e")
			for t: Node in get_tree().get_nodes_in_group("parados"):
				if t is Travado and (t as Travado).corpo == nome and (t as Travado).jeito == Travado.Jeito.NORMAL:
					(t as Travado).falar(tempo)
		tela.narrar(f[0], f[1])
		await get_tree().create_timer(tempo + 0.3, false, false, true).timeout
	if eu == _falando and no_fim.is_valid() and is_inside_tree():
		no_fim.call()

## Conversa de inimigo distraido, ouvida de longe. Cala se o jogador se afasta ou se alguem percebe
func papo(quem: Array, falas: Array, alcance := 11.0) -> void:
	# quem conversa com uma voz grita com a mesma, mesmo que ninguem pare pra ouvir a conversa
	var donos: Array = []
	for f: Array in falas:
		var dono := (f[0] as String).get_slice(":", 0)
		if not donos.has(dono):
			donos.append(dono)
			if Som.VOZ_DE.has(dono):
				(quem[(donos.size() - 1) % quem.size()] as Capanga).voz = Som.VOZ_DE[dono]
	var p := (quem[0] as Node3D).global_position
	while is_inside_tree() and (not jogador.ativo or jogador.global_position.distance_to(p) > alcance):
		await get_tree().create_timer(0.3, false).timeout
	var nomes: Array = []      # quem fala primeiro e o primeiro da lista, e assim por diante
	for f: Array in falas:
		for c: Variant in quem:
			if not is_inside_tree() or not is_instance_valid(c) or (c as Capanga).estado != Capanga.Estado.FOLGADO:
				return
		if jogador.global_position.distance_to(p) > alcance * 1.6 or jogador.filmando:
			return
		var tempo := Tela.tempo_da_frase(f[0], f[1])
		var nome := (f[0] as String).get_slice(":", 0)
		if not nomes.has(nome):
			nomes.append(nome)
		var i: int = nomes.find(nome) % quem.size()
		# dois CAPANGA sem nome: um pergunta e o outro responde
		if quem.size() == 2 and falas.all(func(x: Array) -> bool: return (x[0] as String).begins_with(nome + ":")):
			i = falas.find(f) % 2
		var outro: Capanga = quem[(i + 1) % quem.size()]
		(quem[i] as Capanga).falar(tempo, outro if quem.size() > 1 else null)
		for k in quem.size():
			if k != i:
				(quem[k] as Capanga).escutar(tempo, quem[i])
		tela.narrar(f[0], f[1])
		await get_tree().create_timer(tempo + 0.3, false, false, true).timeout

## Fechadura de numero. faz roda quando acerta; errou roda a cada erro, com a conta de erros
func segredo(pos: Vector3, texto: String, codigo: String, faz: Callable, errou := Callable()) -> void:
	if resolvidos.has(texto):
		faz.call_deferred()
		return
	# a ficha nasce antes da conta: a conta guarda a ficha que existe na hora em que e escrita, e a vazia nunca desligava nada
	var u := usavel(pos, texto, Callable(), 1.5, true)
	var erros := [0]
	u["faz"] = func() -> void:
		tela.pedir_senha(codigo.length(), func(t: String) -> void:
			if t == codigo:
				u["ligado"] = false
				resolvidos.append(texto)
				gravar_partida(scene_file_path, marco)
				Som.tocar("recarga", -4.0, 0.8)
				faz.call()
			else:
				erros[0] += 1
				Som.tocar("vazio", -4.0, 0.7)
				if errou.is_valid():
					errou.call(erros[0]))

func arma_no_chao(tipo: String, pos: Vector3, giro := 0.0) -> ArmaSolta:
	var a := ArmaSolta.new()
	a.tipo = tipo
	a.fixa = true
	a.position = pos
	a.rotation_degrees = Vector3(88, giro, 0)
	a.freeze = true
	add_child(a)
	return a

## Apaga ou acende tudo: a luz assada e a viva. Sobra o que estiver em "menos" (letreiro, lanterna)
func apagao(apagado: bool, menos: Array = [], resto := 0.07) -> void:
	var alvo := _claridade * (resto if apagado else 1.0)
	var t := create_tween()
	t.tween_method(func(v: float) -> void: RenderingServer.global_shader_parameter_set("claridade", v), _claridade if apagado else _claridade * resto, alvo, 0.12 if apagado else 0.3)
	for l: Light3D in find_children("*", "Light3D", true, false):
		if l is DirectionalLight3D or l in menos or l.get_parent() is Jogador or l.get_parent() == Efeitos:
			continue
		if apagado and l.visible:
			l.visible = false
			l.set_meta("apagada", true)
		elif not apagado and l.has_meta("apagada"):
			l.visible = true
			l.remove_meta("apagada")

# ------------------------------------------------------------------ pecas prontas

## Colisao e luz que o modelador ja deixou anotadas junto com o cenario
func carregar(nome: String) -> void:
	Cenario.montar(self, nome)
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(Cenario.PASTA + nome + ".json"))
	_tem_sonda = Cenario.ligar_luz(nome, d)
	Cenario.tapar(self, nome)
	Cenario.cercar(self, nome)
	for s: Array in d["solidos"]:
		var b := solido(Vector3(s[3], s[4], s[5]), Vector3(s[0], s[1], s[2]), s[6])
		# guarda-corpo vazado: segura gente, mas a bala passa entre as barras
		if minf(s[3], s[5]) <= 0.081 and s[4] > 0.7 and s[4] <= 1.05:
			b.collision_layer = 1 << 8
	for c: Array in d["cilindros"]:
		solido_redondo(c[3], c[4], Vector3(c[0], c[1] - c[4] * 0.5, c[2]))
	for l: Dictionary in d["luzes"]:
		_luz_anotada(l)

func _luz_anotada(l: Dictionary) -> void:
	var p := Vector3(l["p"][0], l["p"][1], l["p"][2])
	var cor := Color(l["cor"] as String)
	if not l["viva"]:
		if _tem_sonda:
			return      # gente e coisa solta ja recebem esta lampada pela sonda
		luz(p, cor, l["forca"] * l["gente"], l["alcance"])
		return
	if l.has("tubo"):
		fluorescente(p + Vector3.UP * 0.12, cor, l["forca"], l["alcance"], l.get("falha", 0.0))
		return
	var o: Light3D
	if l.has("alvo"):
		var s := holofote(p, Vector3.ZERO, cor, l["forca"], l["alcance"], l["angulo"], l.get("nevoa", 1.2))
		# A sombra dos postes altos marcava os dedos na empunhadura.
		if p.y >= 5.0:
			s.shadow_bias = 0.12
		s.spot_attenuation = l.get("atenua", 0.8)
		var a := Vector3(l["alvo"][0], l["alvo"][1], l["alvo"][2]) - p
		s.basis = Basis.looking_at(a.normalized(), Vector3.UP if absf(a.normalized().y) < 0.98 else Vector3.FORWARD)
		o = s
	else:
		o = luz(p, cor, l["forca"], l["alcance"], false, not l.get("sem_sombra", false))
		(o as OmniLight3D).omni_shadow_mode = OmniLight3D.SHADOW_CUBE
	o.set_meta("nota", l)
	o.distance_fade_enabled = true
	o.distance_fade_begin = 26.0
	o.distance_fade_length = 6.0
	o.distance_fade_shadow = 20.0
	if l.has("fogo"):
		var f := Fogo.new()
		f.luz = o
		f.tamanho = 1.0 if p.y > 0.9 else 0.16
		f.position = p + Vector3.DOWN * (0.42 if p.y > 0.9 else 0.05)
		add_child(f)
	elif l.get("falha", 0.0) > 0.0:
		piscar(o, l["falha"])

func piso(x0: float, x1: float, z0: float, z1: float, mat: Material) -> void:
	Obra.bloco(self, Vector3(x1 - x0, 0.4, z1 - z0), mat, Vector3((x0 + x1) * 0.5, -0.2, (z0 + z1) * 0.5), 8.0, Espelho.CAMADA_CHAO)

func porta(pos: Vector3, giro: float, trancada := false, peca := "porta_verde") -> Porta:
	var p := Porta.new()
	p.peca = peca
	p.trancada = trancada
	p.position = pos
	p.rotation_degrees.y = giro
	add_child(p)
	return p

func travado(p: Vector3, giro: float, tipo: int, jeito: Travado.Jeito, corpo := "", importante := "") -> Travado:
	var t := Travado.new()
	t.corpo = corpo
	t.tipo = tipo
	t.jeito = jeito
	t.importante = importante
	t.caiu.connect(_caiu_parado)
	t.position = p
	t.rotation_degrees.y = giro
	add_child(t)
	return t

## O doutor Quintela e o homem que anda com ele. Volta os dois; quem chamou some com eles depois
func doutor(p: Vector3, giro: float, na_chuva := false) -> Array[Boneco]:
	var l: Array[Boneco] = []
	var eixo := Basis(Vector3.UP, deg_to_rad(giro))
	for i in 2:
		var b := Boneco.new()
		add_child(b)
		b.montar(["quintela", "secretario"][i], self, 0)
		b.empunhar("")
		b.position = p + eixo * (Vector3.ZERO if i == 0 else Vector3(-0.54, 0, -0.16))
		b.rotation_degrees.y = giro
		b.gesto("espera1" if i == 0 else "telefone" if na_chuva else "espera2", 0.02)
		l.append(b)
	if na_chuva:
		add_child(GuardaChuva.novo(l[1], l[0]))
	return l

## Sorriso devagar, de quem tem tempo
func sorrir(b: Variant, dura := 0.9, ate := 1.0) -> void:
	create_tween().tween_method(func(q: float) -> void:
		if is_instance_valid(b):
			(b as Boneco).expressao.cara("sorriso", q), 0.0, ate, dura).set_trans(Tween.TRANS_SINE)

const PESO_MORTO := [
	"Esse podia ter voltado amanhã.", "Ele não viu de onde veio.\nEu vi.", "Não estava armado.\nNão estava nem aqui.",
	"Alguém devia estar esperando esse em casa.",
]
var _parados_mortos := 0

func _caiu_parado(quem: Travado) -> void:
	if quem.importante != "":
		jogador.ativo = false
		tela.perder("ACABOU AQUI", quem.importante)
		return
	if quem.corpo.begins_with("trava") or quem.corpo == "":
		tela.narrar(PESO_MORTO[_parados_mortos % PESO_MORTO.size()], 2.0)
		_parados_mortos += 1

## Garrafa termica: chegou perto, ganhou um cafe
func cafezinho(p: Vector3) -> void:
	var no := Node3D.new()
	no.position = p
	add_child(no)
	Cenario.por_peca(no, "termica", Transform3D.IDENTITY, "estacao_pecas")
	gatilho(Vector3(p.x, 1.0, p.z), Vector3(2.4, 3, 2.4), func() -> void:
		jogador.cafes = mini(3, jogador.cafes + 1)
		Som.tocar("cafe", -6.0)
		tela.bonus("CAFÉ PASSADO AGORA")
		no.queue_free())

## Parede ou movel que so existe pra bater e pra bala parar; o desenho vem do Blender
func solido(tam: Vector3, pos: Vector3, giro := 0.0) -> StaticBody3D:
	var s := StaticBody3D.new()
	s.position = pos
	s.rotation_degrees.y = giro
	s.add_to_group("chao_nav")
	add_child(s)
	Obra.colisor(s, tam, Vector3.ZERO)
	return s

func solido_redondo(raio: float, alt: float, pos: Vector3) -> void:
	var s := StaticBody3D.new()
	s.position = pos + Vector3.UP * alt * 0.5
	s.add_to_group("chao_nav")
	add_child(s)
	var f := CollisionShape3D.new()
	var c := CylinderShape3D.new()
	c.radius = raio
	c.height = alt
	f.shape = c
	s.add_child(f)

func luz(pos: Vector3, cor: Color, forca: float, alcance: float, so_gente := true, sombra := false) -> OmniLight3D:
	var o := OmniLight3D.new()
	o.position = pos
	o.light_color = cor
	o.light_energy = forca
	o.omni_range = alcance
	o.shadow_enabled = sombra
	o.shadow_normal_bias = 3.0
	o.omni_shadow_mode = OmniLight3D.SHADOW_DUAL_PARABOLOID if Grafico.forte else OmniLight3D.SHADOW_CUBE
	if sombra and not so_gente:
		_vivas.append(o)
	if so_gente:
		o.light_cull_mask = SO_GENTE
		o.light_volumetric_fog_energy = 0.0
		# so gente e objeto solto entram na conta da sombra: sai quase de graca
		o.shadow_caster_mask = SO_GENTE
		o.shadow_bias = 0.06
		_luzes_de_gente.append(o)
	add_child(o)
	return o

func holofote(pos: Vector3, giro: Vector3, cor: Color, forca: float, alcance: float, angulo: float, nevoa := 1.6) -> SpotLight3D:
	var s := SpotLight3D.new()
	s.position = pos
	s.rotation_degrees = giro
	s.light_color = cor
	s.light_energy = forca
	s.spot_range = alcance
	s.spot_angle = angulo
	s.spot_attenuation = 0.8
	s.shadow_enabled = true
	s.shadow_normal_bias = 3.0
	s.light_volumetric_fog_energy = nevoa
	s.light_size = 0.06
	_holofotes.append(s)
	add_child(s)
	return s

func sonda(pos: Vector3, tam: Vector3, dentro: bool) -> void:
	var p := ReflectionProbe.new()
	p.position = pos
	p.size = tam
	p.box_projection = true
	p.interior = dentro
	p.enable_shadows = false
	p.max_distance = 30.0
	p.update_mode = ReflectionProbe.UPDATE_ONCE
	p.ambient_mode = ReflectionProbe.AMBIENT_DISABLED
	add_child(p)

func piscar(l: Light3D, falha: float) -> void:
	_piscantes.append([l, l.light_energy, falha])

## Tubo de luz que quebra com tiro e apaga a lampada junto
func fluorescente(pos: Vector3, cor: Color, forca: float, alcance: float, falha := 0.0) -> void:
	var q := Quebravel.new()
	q.cor = Color(0.9, 1.0, 0.95)
	q.cacos = 3
	q.area = Vector3(1.2, 0.05, 0.05)
	q.position = pos
	add_child(q)
	Obra.colisor(q, Vector3(1.3, 0.1, 0.14), Vector3.ZERO)
	Cenario.por_peca(q, "fluorescente")
	var o := luz(pos + Vector3.DOWN * 0.12, cor, forca, alcance, false, true)
	o.omni_attenuation = 1.1
	o.shadow_bias = 0.06
	o.light_volumetric_fog_energy = 1.3
	o.light_size = 0.05
	q.luz = o
	if falha > 0.0:
		piscar(o, falha)

func halo(pos: Vector3, tam: Vector2, cor: Color) -> void:
	var q := QuadMesh.new()
	q.size = tam
	var m := StandardMaterial3D.new()
	m.albedo_texture = load("res://assets/texturas/brilho.png")
	m.albedo_color = cor
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.disable_fog = true
	Obra.malha(self, q, m, pos, Vector3.ZERO, false)

func movel(pos: Vector3, giro: float, massa: float) -> RigidBody3D:
	var r := RigidBody3D.new()
	r.mass = massa
	r.position = pos
	r.rotation_degrees.y = giro
	r.angular_damp = 1.2
	r.linear_damp = 0.4
	var f := PhysicsMaterial.new()
	f.friction = 0.7
	r.physics_material_override = f
	add_child(r)
	return r

## claridade = quanto a luz assada no Blender vale; molhada = z a partir do qual chove
func clima(claridade: float, molhada: float, lua_forte := 0.32, giro_da_cidade := 0.0) -> void:
	RenderingServer.global_shader_parameter_set("claridade", claridade)
	_claridade = claridade
	RenderingServer.global_shader_parameter_set("rua_molhada", molhada)
	var e := Environment.new()
	# luz baseada em imagem: um panorama HDR da noite ilumina e reflete em tudo
	var pano := PanoramaSkyMaterial.new()
	pano.panorama = load("res://assets/texturas/noite.hdr")
	var ceu := Sky.new()
	ceu.sky_material = pano
	ceu.radiance_size = Sky.RADIANCE_SIZE_256
	e.sky = ceu
	e.background_mode = Environment.BG_SKY
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	e.ambient_light_color = Color("8fa4cc")
	e.ambient_light_sky_contribution = 0.55
	e.ambient_light_energy = 0.7
	e.ssao_radius = 0.7
	e.ssao_intensity = 2.2
	e.volumetric_fog_density = 0.0052
	e.volumetric_fog_albedo = Color("c9d2e0")
	e.volumetric_fog_anisotropy = 0.45
	e.volumetric_fog_length = 26.0
	e.volumetric_fog_ambient_inject = 0.0
	e.volumetric_fog_sky_affect = 0.0
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.tonemap_exposure = 2.6
	if Grafico.forte:
		e.tonemap_agx_contrast = 1.5
	e.fog_enabled = true
	e.fog_light_color = Color("141c2c")
	e.fog_density = 0.022
	e.glow_enabled = true
	e.glow_intensity = 0.8
	e.glow_bloom = 0.03
	e.glow_hdr_threshold = 1.0 if Grafico.forte else 0.9
	e.glow_hdr_scale = 2.0
	_ambiente = e
	var w := WorldEnvironment.new()
	w.environment = e
	add_child(w)
	var cupula := Ceu.new()
	cupula.preparar(giro_da_cidade)
	add_child(cupula)
	var lua := DirectionalLight3D.new()
	lua.light_color = Color("7f9ed8")
	lua.light_energy = lua_forte
	lua.rotation_degrees = Vector3(-58, 24, 0)
	lua.shadow_enabled = true
	lua.shadow_normal_bias = 3.0
	lua.directional_shadow_max_distance = 32.0
	lua.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	add_child(lua)

## Quanto o jogador esta longe da chuva: 0 debaixo dela, 1 a cinco metros pra dentro
func _longe_da_chuva() -> float:
	var p := jogador.global_position
	var d := 5.0
	for a: Array in _areas_de_chuva:
		var fora := (Vector2(p.x - a[0].x, p.z - a[0].z).abs() - Vector2(a[1].x, a[1].z)).max(Vector2.ZERO)
		d = minf(d, fora.length() + (6.0 if p.y < (a[0] as Vector3).y - 2.5 else 0.0))
	return d / 5.0

var _areas_de_chuva: Array = []

func chuva(centro: Vector3, meio: Vector3, gotas := 2600) -> void:
	if meio.x > 2.0:          # goteira nao conta
		_areas_de_chuva.append([centro, meio])
	var gota := QuadMesh.new()
	gota.size = Vector2(0.0045, 0.4)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color = Color(0.7, 0.8, 1.0, 0.11)
	# gota colada na camera virava uma faixa atravessando a tela
	m.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_ALPHA
	m.distance_fade_min_distance = 0.8
	m.distance_fade_max_distance = 3.5
	m.billboard_mode = BaseMaterial3D.BILLBOARD_FIXED_Y
	gota.material = m
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = Vector3(meio.x, 0.5, meio.z)
	pm.direction = Vector3(0.05, -1, 0)
	pm.spread = 1.0
	pm.initial_velocity_min = 11.0
	pm.initial_velocity_max = 13.0
	var c := GPUParticles3D.new()
	c.draw_pass_1 = gota
	c.process_material = pm
	c.amount = gotas if Grafico.forte else gotas / 2
	c.lifetime = 0.62
	c.preprocess = 1.0
	c.fixed_fps = 0
	c.interpolate = false
	c.position = centro + Vector3.UP * 7.6
	c.visibility_aabb = AABB(Vector3(-meio.x - 1, -9, -meio.z - 1), Vector3(meio.x * 2 + 2, 11, meio.z * 2 + 2))
	c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(c)
	var pingo := QuadMesh.new()
	pingo.size = Vector2(0.045, 0.045)
	var mp := StandardMaterial3D.new()
	mp.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mp.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mp.albedo_texture = load("res://assets/texturas/brilho.png")
	mp.albedo_color = Color(0.75, 0.85, 1.0, 0.24)
	mp.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	pingo.material = mp
	var ps := ParticleProcessMaterial.new()
	ps.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	ps.emission_box_extents = Vector3(meio.x, 0.0, meio.z)
	ps.gravity = Vector3(0, -4, 0)
	ps.direction = Vector3.UP
	ps.spread = 40.0
	ps.initial_velocity_min = 0.3
	ps.initial_velocity_max = 0.9
	var s := GPUParticles3D.new()
	s.draw_pass_1 = pingo
	s.process_material = ps
	s.amount = gotas / 4 if Grafico.forte else gotas / 9
	s.lifetime = 0.22
	s.fixed_fps = 0
	s.interpolate = false
	s.position = centro + Vector3.UP * 0.03
	s.visibility_aabb = AABB(Vector3(-meio.x - 1, -1, -meio.z - 1), Vector3(meio.x * 2 + 2, 3, meio.z * 2 + 2))
	s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(s)

func _malha_de_caminho(area: AABB) -> void:
	var n := NavigationMesh.new()
	n.geometry_parsed_geometry_type = NavigationMesh.PARSED_GEOMETRY_STATIC_COLLIDERS
	n.geometry_source_geometry_mode = NavigationMesh.SOURCE_GEOMETRY_GROUPS_EXPLICIT
	n.geometry_source_group_name = "chao_nav"
	n.geometry_collision_mask = 1 | (1 << 8)
	n.cell_size = celula
	n.cell_height = 0.1
	n.agent_radius = raio_de_andar
	n.agent_height = 1.7
	n.agent_max_climb = 0.2
	n.filter_baking_aabb = area
	NavigationServer3D.map_set_cell_size(get_world_3d().navigation_map, celula)
	NavigationServer3D.map_set_cell_height(get_world_3d().navigation_map, 0.1)
	_regiao = NavigationRegion3D.new()
	_regiao.navigation_mesh = n
	add_child(_regiao)
	_regiao.bake_navigation_mesh(false)

var _luzes_de_gente: Array[OmniLight3D] = []
var _holofotes: Array[SpotLight3D] = []
var _vivas: Array[OmniLight3D] = []      ## lampada de verdade com sombra: cada uma desenha a sala seis vezes
var _rever_sombra := 0.0

## As lampadas mais fortes em volta do jogador fazem sombra no rosto e na roupa; as de longe nao precisam
func _escolher_sombras() -> void:
	if jogador == null:
		return
	var p := jogador.global_position + Vector3.UP
	var notas: Array = []
	for l in _luzes_de_gente:
		if is_instance_valid(l):
			var d := l.global_position.distance_to(p)
			# quem ja faz sombra leva folga: duas lampadas parecidas ficavam se revezando e a sombra piscava
			notas.append([l.light_energy * maxf(0.0, 1.0 - d / l.omni_range) / (0.6 + d) * (1.25 if l.shadow_enabled else 1.0) if d < l.omni_range else -d * 0.01, l])
	notas.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
	var quantas: int = [1, 2, 4][Ajustes.sombra] if Grafico.forte else 1
	for i in notas.size():
		(notas[i][1] as OmniLight3D).shadow_enabled = i < quantas and notas[i][0] > 0.0
	# cada holofote com sombra desenha a rua inteira de novo: so os que mandam no que esta na tela
	var olho := jogador.camera.global_position
	var frente := -jogador.camera.global_basis.z
	notas.clear()
	for s in _holofotes:
		if is_instance_valid(s) and not s.has_meta("sem_sombra"):
			var meio := s.global_position - s.global_basis.z * s.spot_range * 0.4
			var d := minf(meio.distance_to(p), s.global_position.distance_to(p))
			var n := s.light_energy * maxf(0.0, 1.0 - d / (s.spot_range + 9.0)) * (1.25 if s.shadow_enabled else 1.0)
			if (meio - olho).normalized().dot(frente) < 0.1 and d > 6.0:
				n *= 0.3
			notas.append([n if s.is_visible_in_tree() else -1.0, s])
	notas.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
	var perto: Array = []
	for l in _vivas:
		if is_instance_valid(l) and l.is_visible_in_tree():
			perto.append([l.global_position.distance_to(p) - l.omni_range * 0.5 - (1.5 if l.shadow_enabled else 0.0), l])
	perto.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	var teto: int = [2, 4, 6][Ajustes.sombra]
	for i in perto.size():
		(perto[i][1] as OmniLight3D).shadow_enabled = i < teto and perto[i][0] < 12.0
	quantas = [3, 4, 6][Ajustes.sombra]
	for i in notas.size():
		(notas[i][1] as SpotLight3D).shadow_enabled = i < quantas and notas[i][0] > 0.0

func _process(delta: float) -> void:
	_relogio += delta
	if jogador:
		Som.abrigar(_longe_da_chuva(), delta)
	_rever_sombra -= delta
	if _rever_sombra <= 0.0:
		_rever_sombra = 0.35
		_escolher_sombras()
	for v in _ventiladores:
		v.rotation.y += delta * 4.2
	for p: Array in _piscantes:
		if is_instance_valid(p[0]):
			var falha: float = p[2]
			var l: Light3D = p[0]
			var alvo: float = p[1]
			if sin(_relogio * 2.3) + sin(_relogio * 5.7) > 1.55 - falha and randf() < 1.0 - pow(0.5, delta * 60.0):
				alvo *= 0.25
			l.light_energy = lerpf(l.light_energy, alvo, 0.6)
