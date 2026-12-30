extends Fase
## Fase 2: a Estacao Ferroviaria, na Praca do Trabalhador. Praca, saguao, chefia, trem, plataforma e armazem.

const VOLTA := [
	[Vector3(4.6, 0.05, 11.2), 0.42],         # comeco, na praca
	[Vector3(0.0, 0.05, 2.0), 0.0],           # porta do saguao
	[Vector3(-8.4, 0.05, -8.5), 1.2],         # chefia
	[Vector3(-12.2, 0.05, -14.4), 0.3],       # plataforma, antes do trem
	[Vector3(3.2, 0.05, -17.0), -1.57],       # saiu do trem
	[Vector3(23.3, 0.05, -12.6), 3.14],       # portao do armazem
]
const VERDE := "porta_verde"

var _portao: Node3D
var _corpo_portao: StaticBody3D
var _etapa := ""
var _tem_chave := false
var _visitas_prof := 0
const T := [9, 10, 11, 12]

func nascimento() -> Array:
	return VOLTA[mini(marco, VOLTA.size() - 1)]

func area_de_andar() -> AABB:
	return AABB(Vector3(-16, -0.5, -21.6), Vector3(50.7, 6.0, 34.9))

func aviso_de_espera() -> String:
	return "O próximo trem não vem..."

func montar() -> void:
	raio_de_andar = 0.3
	armas_da_turma = ["pistola", "pistola", "revolver", "pistola"]
	clima(2.13, 5.3, 0.20)
	_ambiente.tonemap_exposure = 1.98
	_ambiente.glow_intensity = 0.52
	_ambiente.fog_density = 0.015
	carregar("estacao")
	Bagagem.estacao(self)
	luz(Vector3(-1.72, 2.25, 1.86), Color("efcc92"), 1.1, 4.3, false)
	luz(Vector3(-1.85, 2.56, -9.4), Color("efd097"), 0.82, 4.8, false)
	luz(Vector3(0.45, 3.1, -2.1), Color("8fb3da"), 1.55, 6.3, false)
	luz(Vector3(-12.09, 2.55, -15.96), Color("ddbe90"), 1.06, 4.7, false)
	_pisos()
	_portas()
	_gente()
	_roteiro()
	chuva(Vector3(-0.5, 0, 7.4), Vector3(15, 0, 6.6), 3000)
	chuva(Vector3(8, -1.0, -26.9), Vector3(24, 0, 4.6), 1500)
	sonda(Vector3(0, 2.4, -5.5), Vector3(14.2, 6.8, 11.2), true)
	sonda(Vector3(9.8, 1.8, -14.9), Vector3(48.6, 4.4, 7.6), true)
	sonda(Vector3(24.0, 2.4, -4), Vector3(20.4, 8.0, 14.2), true)
	sonda(Vector3(-10.6, 1.8, -5.5), Vector3(7, 4, 11.2), true)
	sonda(Vector3(0, 3.0, 8.6), Vector3(31, 9, 16), false)

func _pisos() -> void:
	var lad := Obra.chao("ladrilho", 1.15, Color(0.78, 0.76, 0.72), 0.0, 0.75)
	var taco := Obra.chao("taco", 1.7, Color(0.7, 0.66, 0.62), 0.0, 0.5)
	var cim := Obra.chao("concreto", 2.6, Color("8b8882"), 0.12, 0.55, 0.8)
	piso(-7.3, 7.3, -11.3, 0.4, lad)
	piso(-14.3, -7.3, -11.3, 0.4, taco)
	piso(7.3, 13.8, -8.3, 0.4, lad)
	piso(-14.6, 34.4, -18.42, -11.3, cim)
	piso(13.8, 34.4, -11.3, 3.4, cim)
	piso(-16, 14.8, 0.4, 10.3, Obra.chao("concreto", 1.9, Color("6f6e6d"), 0.8, 0.85, 1.0))
	piso(-16, 15, 10.3, 17.2, Obra.chao("asfalto_ruim", 4.2, Color(0.95, 0.96, 1.0), 1.0, 0.95, 1.0))
	# o carro de passageiro ja tem o assoalho desenhado
	solido(Vector3(19, 0.4, 3.0), Vector3(-4.8, -0.2, -19.9))
	solido(Vector3(11, 0.4, 3.0), Vector3(11, -0.2, -19.9))
	# ninguem desce pro asfalto alem do onibus
	solido(Vector3(31, 5, 0.3), Vector3(-0.5, 2.5, 12.55)).collision_layer = 1 << 7

func _portas() -> void:
	porta(Vector3(-7.15, 0, -7.94), 90, false)                       # saguao > chefia
	porta(Vector3(-10.16, 0, -5.15), 0, false, "porta_clara")         # chefia > bilheteria
	porta(Vector3(-12.86, 0, -11.15), 0, marco < 3 and not resolvidos.has("Abrir a gaveta das chaves"), VERDE)           # chefia > plataforma
	_corpo_portao = StaticBody3D.new()
	_corpo_portao.position = Vector3(23.35, 0, -11.38)
	add_child(_corpo_portao)
	Obra.colisor(_corpo_portao, Vector3(3.3, 3.6, 0.1), Vector3(0, 1.8, 0))
	Cenario.por_peca(_corpo_portao, "portao", Transform3D.IDENTITY, "estacao_pecas")
	if marco >= 5:
		_corpo_portao.position.x = 26.7

func _abrir_portao() -> void:
	Som.em("portao", _corpo_portao.position + Vector3.UP * 1.5, 2.0)
	var t := create_tween()
	t.tween_property(_corpo_portao, "position:x", 26.7, 1.3).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)

## Os travados e o Professor
func _gente() -> void:
	var j := Travado.Jeito
	travado(Vector3(1.9, 0, 6.6), 200, 1, j.EM_PE, "trava1")
	travado(Vector3(-6.3, 0, 7.6), 60, 2, j.EM_PE, "trava2")
	travado(Vector3(9.4, 0, 1.0), 0, 0, j.SENTADO)
	travado(Vector3(-9.7, 0, 2.2), 130, 5, j.CAIDO)
	travado(Vector3(-6.62, 0, -9.5), 90, 3, j.SENTADO, "trava1")
	travado(Vector3(4.6, 0, -2.6), 215, 0, j.EM_PE, "trava2")
	travado(Vector3(-4.6, 0.12, -1.0), 88, 1, j.CAIDO, "trava1")
	travado(Vector3(9.0, 0, -7.6), 0, 4, j.SENTADO, "trava2")
	travado(Vector3(12.1, 0, -1.9), 250, 2, j.EM_PE, "trava1")
	travado(Vector3(9.4, 0, -3.8), 90, 5, j.SENTADO, "professor",
		"O Professor tinha escutado seis meses de conversa.\nNinguém mais ia poder contar.")
	travado(Vector3(-13.9, 0, -16.0), 90, 1, j.SENTADO, "trava2")
	travado(Vector3(10.0, 0, -11.75), 180, 2, j.SENTADO)

func abertura() -> void:
	if marco == 3:
		_ocupar_plataforma()
	if marco == 0:
		_tarefa("Entrar na Estação")
		tela.narrar("Meu pai trouxe a gente aqui uma vez, pra ver o trem.\nO Cido perguntou se dava pra ir embora nele.", 4.0)
	else:
		_tarefa(["", "Achar um jeito de chegar no armazém", "Sair pela plataforma", "Atravessar o vagão", "Chegar no armazém 2", "Armazém 2"][marco])

func _tarefa(t: String) -> void:
	tela.onda(t)

func nova_onda() -> void:
	pass       # aqui ninguem chega em onda: cada comodo tem os seus

func elenco() -> Dictionary: return super().merged({13: 1})

func camera_do_menu() -> Array:
	return [Vector3(3.4, 0.9, 10.6), Vector3(-0.6, 5.4, 0), 58.0]

# ------------------------------------------------------------------ o que acontece, em ordem de caminho

## cada um: [lugar, giro, tipo, arma, gesto]. de_paz = ainda nao sabem de nada
func _turma(nome: String, lista: Array, de_paz := false) -> Array[Capanga]:
	_etapa = nome
	var l: Array[Capanga] = []
	for c: Array in lista:
		var k := por_capanga(c[0], deg_to_rad(c[1]), c[2], de_paz, c[3] if c.size() > 3 else "")
		if c.size() > 4:
			k.gesto_fixo = c[4]
		l.append(k)
	return l

# Desde a porta da chefia já dá pra enxergar a plataforma pela janela do vagão.
var _plataforma: Array[Capanga] = []
var _restam := 0

func _ocupar_plataforma() -> void:
	if not _plataforma.is_empty():
		return
	var anterior := _etapa
	_plataforma = _turma("plataforma", [
		[Vector3(13.6, 0, -15.0), 60, 9, "pistola"], [Vector3(14.6, 0, -14.4), -120, 11, "pistola"], [Vector3(16.4, 0, -17.0), -100, 12, "revolver", "olha2"],
		[Vector3(23.4, 0, -15.8), -90, 10, "metralha"], [Vector3(27.2, 0, -14.4), -90, 9, "pistola"]])
	_plataforma[3].ronda = [Vector3(23.4, 0, -15.8), Vector3(29.6, 0, -16.2)]
	for c in _plataforma:
		c.aguarda_entrada = true
	_etapa = anterior

# Quem ficou no mezanino da Estação não pode prender o jogador no armazém.
func _contar(turma: Array[Capanga]) -> void:
	_restam = turma.size()
	for c in turma:
		c.caiu.connect(_baixa.bind(_etapa))

func _baixa(_c: Capanga, _texto: String, sala: String) -> void:
	if sala != _etapa:
		return
	_restam -= 1
	if _restam == 0:
		depois(1.6, _liberar.bind(sala))

func _liberar(sala: String) -> void:
	if sala != _etapa:
		return
	match sala:
		"trem":
			tela.narrar("Fiquei ouvindo se vinha mais alguém.\nSó a chuva no teto do vagão.", 3.0)
		"armazem":
			_segunda_leva()
		"final":
			_voz_nas_costas()

func bagagem() -> Dictionary:
	return {"pistola": 1, "revolver": 1}

func _roteiro() -> void:
	gatilho(Vector3(1.9, 1, 6.4), Vector3(4.4, 3, 4.4), func() -> void:
		if marco == 0:
			tela.narrar("Contei quinze travados na praça.\nNa semana passada eram seis.", 3.2))
	gatilho(Vector3(0, 1, 1.4), Vector3(6, 3, 1.8), func() -> void:
		_tarefa("Achar um jeito de chegar no armazém")
		tela.narrar("O canhoto dizia armazém 2.\nFica do outro lado da plataforma.", 3.0)
		var t := _turma("saguao", [
			[Vector3(-1.2, 0, -7.4), 90, 9, "pistola"], [Vector3(0.4, 0, -7.2), -90, 11, "revolver"], [Vector3(5.4, 0, -4.4), -60, 10, "pistola", "bebe"],
			[Vector3(-4.0, 3.6, -9.6), 10, 12, "pistola"], [Vector3(4.2, 3.6, -9.9), -15, 9, "pistola"]])
		t[3].ronda = [Vector3(-4.0, 3.6, -9.6), Vector3(1.0, 3.6, -9.8)]
		papo([t[0], t[1]], [["MARRECO: O homem do casaco passou no Tonho.", 0.8], ["CANELA: E o pessoal que foi pra lá?", 0.6], ["MARRECO: Ninguém voltou.", 0.8], ["CANELA: O Dirceu tava com eles.", 0.7], ["MARRECO: Eu sei quem tava, Canela. Olha a porta.", 1.4]], 13.0), 1)
	gatilho(Vector3(-9.0, 1, -8.6), Vector3(2.6, 3, 4.0), func() -> void:
		_tarefa("Achar a chave da plataforma")
		_turma("chefia", [[Vector3(-12.6, 0, -7.6), 80, 11, "pistola"], [Vector3(-9.4, 0, -1.2), 160, 10, "revolver"]])
		# o Portao estava atras da porta da bilheteria com uma 12
		var p := por_capanga(Vector3(-10.4, 0, -3.4), PI, 13, false, "spas", 230.0)
		p.acordar(0.6)
		Som.em("porta", Vector3(-10.2, 1.2, -5.1), 3.0, 0.6)
		p.caiu.connect(func(_c: Capanga, _t: String) -> void: conversa([["Esse atirou antes de olhar quem era.\nFiquei com a 12 dele.", 2.4]])), 2)
	if marco < 3:
		_armario()
	gatilho(Vector3(-12.3, 1, -12.6), Vector3(3.4, 3, 2.2), func() -> void:
		_tarefa("Atravessar o vagão")
		tela.narrar("Fecharam a plataforma com caixote.\nDava pra passar por dentro do vagão.", 3.4)
		_ocupar_plataforma()
		_contar(_turma("trem", [[Vector3(-8.0, 0, -19.9), -90, 10, "pistola"], [Vector3(-3.0, 0, -19.8), -90, 9, "revolver"], [Vector3(1.4, 0, -20.0), -90, 12, "metralha", "espera3"]]))
		if not jogador.armas.has("metralha"):
			arma_no_chao("metralha", Vector3(1.9, 0.55, -19.2), 20), 3)
	gatilho(Vector3(1.4, 1, -19.6), Vector3(1.6, 3, 2.4), func() -> void:
		conversa([["Metralhadora dentro de engradado de guaraná.\nPassava em qualquer posto. Passava no meu.", 2.8]]))
	gatilho(Vector3(2.8, 1, -17.4), Vector3(2.6, 3, 1.8), func() -> void:
		_tarefa("Chegar no armazém 2")
		_ocupar_plataforma()
		_etapa = "plataforma"
		var t := _plataforma
		for c in t:
			if is_instance_valid(c):
				c.aguarda_entrada = false
		if is_instance_valid(t[0]) and is_instance_valid(t[1]):
			papo([t[0], t[1]], [["CRACHÁ: Esse povo parado aí não te incomoda?", 0.8], ["BONÉ: Acostuma. Aquele da ponta é meu vizinho de porta.", 1.2], ["CRACHÁ: E cê falou pra mulher dele?", 0.7], ["BONÉ: Falei que não tinha visto.", 1.4]], 13.0), 4)
	gatilho(Vector3(23.35, 1, -13.0), Vector3(4.6, 3, 2.4), _chegar_no_armazem, 5)
	if marco >= 5:
		depois.call_deferred(0.1, _dentro_do_armazem)
	bilhete(Vector3(-9.1, 0.83, -7.34), "CARGAS", "14/12.  Arm. 2.  24 vol.\nBoi Sereno.  Conferido.\n\n                         Finado", 12, func() -> void:
		conversa([["Caderno de carga, escrito à mão, tudo conferido.\nQuem assinava era o Finado.", 3.4]]))
	usavel(Vector3(6.6, 2.2, -2.0), "Ler o quadro de partidas", func() -> void:
		tela.narrar("VIANÓPOLIS, 07:15. SUPRIMIDO.\nFoi o último trem de passageiro que saiu daqui.", 3.2), 2.2, true)
	# conversa opcional com o Professor
	var falas := [
		["PROFESSOR: Moço. O das sete e quinze já passou?", 2.6],
		["GUTO: Já.", 1.4],
		["PROFESSOR: Minha mulher embarcou nele. Era só uma semana.\nEu dava aula no Liceu, não pude ir.", 3.6],
		["PROFESSOR: As geladeiras saem lacradas do armazém 2.\nEles conversam aqui do lado. Acham que eu não escuto.", 4.0],
		["GUTO: Lacre de quê?", 1.6],
		["PROFESSOR: De chumbo, moço. Numerado.", 3.0]]
	usavel(Vector3(9.3, 0.9, -3.8), "Falar com o Professor", func() -> void:
		_visitas_prof += 1
		match _visitas_prof:
			1: conversa(falas)
			2: conversa([["PROFESSOR: O chefe da estação acertava tudo por aquele trem.\nAté o segredo da gaveta.", 1.4], ["GUTO: Que trem?", 0.7], ["PROFESSOR: O das sete e quinze.", 2.0]])
			3: conversa([["PROFESSOR: Tem uma moça em cima da caixa-d'água.\nEu avisei os rapazes. Ninguém foi olhar.", 2.4]])
			_: conversa([["PROFESSOR: Moço. O das sete e quinze já passou?", 2.0]])
		, 2.0, true)
	cafezinho(Vector3(-9.75, 0.8, -7.35))
	cafezinho(Vector3(12.3, 0.02, -7.4))
	cafezinho(Vector3(-13.2, 0.47, -7.1))

func onda_limpa() -> void:
	match _etapa:
		"saguao":
			tela.narrar("As portas da plataforma estavam na corrente.\nA chave devia ficar na sala do chefe.", 3.0)
		"chefia":
			if not _tem_chave:
				tela.narrar("A porta da plataforma estava trancada.\nA chave tinha que estar naquela sala.", 2.8)
		"plataforma":
			tela.narrar("Armazém 2. Portão azul.", 2.2)

func _chegar_no_armazem() -> void:
	_abrir_portao()
	_dentro_do_armazem()

func _dentro_do_armazem() -> void:
	_tarefa("Armazém 2")
	_contar(_turma("armazem", [
		[Vector3(25.2, 0, -2.4), 180, 10, "pistola"], [Vector3(18.6, 0, -2.6), 170, 12, "metralha", "anota"], [Vector3(30.8, 0, -5.6), 190, 9, "pistola"],
		[Vector3(22.4, 0, 0.6), 180, 11, "spas"]]))

func _segunda_leva() -> void:
	tela.narrar("Um caminhão parou lá fora.\nNão desligaram o motor.", 2.6)
	_etapa = "final"
	depois(3.2, func() -> void:
		_restam = 7  # seis do caminhão e o alvo do disparo de longe
		armas_da_turma = ["pistola", "metralha", "pistola", "spas"]
		chegando([Vector3(23.35, 0, -15.0), Vector3(26.2, 0, -16.2), Vector3(18.8, 0, -16.0)], 6, T, _baixa.bind("final"))
		depois(6.0, _tiro_de_longe))

## Um deles aparece nas costas do Guto e cai antes de atirar. O tiro nao foi nosso
func _tiro_de_longe() -> void:
	var frente := jogador._dir_mundo(Vector2(0, 1))
	var p := NavigationServer3D.map_get_closest_point(get_world_3d().navigation_map, jogador.global_position - frente * 5.0)
	if a_vista(p) or p.distance_to(jogador.global_position) < 2.5:
		p = Vector3(31.6, 0, 1.6)
	var c := por_capanga(p, 0.0, 11, true, "pistola", 40.0)
	c.caiu.connect(_baixa.bind("final"))
	c.gesto_fixo = "espera1"
	c.look_at(Vector3(jogador.global_position.x, c.global_position.y, jogador.global_position.z))
	depois(0.7, func() -> void:
		if not is_instance_valid(c) or c.estado == Capanga.Estado.MORTO:
			return
		Som.em("tiro_awm", Vector3(6.5, 9.0, -31.4), 6.0, 0.9)
		var dir := (c.global_position - Vector3(6.5, 9.0, -31.4)).normalized()
		Balas.disparar(c.global_position + Vector3.UP * 1.6 - dir * 9.0, c.global_position + Vector3.UP * 1.6 - dir * 9.0, dir, 300.0, 0.0, false)
		Balas.tipo = "awm"
		Balas.andou = 30.0
		c.levar_tiro(999.0, "cabeca", "Head", c.global_position + Vector3.UP * 1.65, dir)
		jogador.folego = 100.0
		jogador._lento_ate = jogador._relogio + 1.8
		conversa([["Esse não fui eu.", 2.6], ["Tinha alguém na caixa-d'água.\nNo relâmpago seguinte, não tinha.", 3.0]]))

## Gaveta com segredo no arquivo de aco da chefia: quatro numeros. O chefe usou alguma coisa que nao esquecia
func _armario() -> void:
	segredo(Vector3(-7.95, 1.1, -10.39), "Abrir a gaveta das chaves", "0715", func() -> void:
		_tem_chave = true
		tela.bonus("CHAVE DA PLATAFORMA")
		_tarefa("Sair pela plataforma")
		for p: Node in get_children():
			if p is Porta:
				(p as Porta).trancada = false
		depois(1.4, _telefone_da_chefia),
		func(erros: int) -> void:
			if erros == 1:
				tela.narrar("Quatro números.\nO chefe usou alguma coisa que não esquecia.", 2.8)
			elif erros >= 3:
				tela.narrar("O velho lá fora só fala do trem das sete e quinze.", 2.6))

## Quem atirou da viga fala com ele antes de ele saber quem e
func _voz_nas_costas() -> void:
	Som.em("passo", jogador.global_position + jogador.global_basis.z * 2.2, -4.0, 0.8)
	conversa([["MULHER: Não se vire.", 1.8], ["GUTO: Foi você que atirou.", 1.4], ["MULHER: Conte até vinte antes de sair daí.", 2.6],
		["Contei até vinte.\nQuando virei não tinha ninguém.", 3.0]], _fim_da_fase)
	depois(24.0, _fim_da_fase)        # se outra fala cortou a conversa

func _telefone_da_chefia() -> void:
	var toca := func() -> void: Som.em("hot_telefone", Vector3(-8.78, 0.95, -7.1), 0.0)
	var u := usavel(Vector3(-8.78, 0.95, -7.1), "Atender", Callable())
	u["faz"] = func() -> void:
		u["ligado"] = false
		conversa([["VOZ: Moço, não vai pela plataforma. Vai por dentro do vagão.", 1.8], ["GUTO: Quem é?", 1.0],
			["VOZ: Um amigo. Cê me deve uma. Sem compromisso.", 2.0], ["Eu conhecia aquela voz.\nNão sabia de onde.", 2.8]])
	for i in 4:
		if not u["ligado"] or not is_inside_tree():
			return
		toca.call()
		await get_tree().create_timer(4.2, false).timeout

var _acabou := false
func _fim_da_fase() -> void:
	if _acabou:
		return
	_acabou = true
	_tarefa("Abrir o freezer")
	gatilho(Vector3(24.3, 1, 1.2), Vector3(2.8, 3, 1.8), func() -> void:
		jogador.ativo = false
		tela.narrar("Caroço pra travar o Centro inteiro.\nE em cada saco um lacre dos meus.", 1.4)
		await get_tree().create_timer(3.1, false, false, true).timeout
		ir_para_fase("quadrinho:hotel"))
