extends Fase
## Fase 7: Galeria do Botafogo. Tunel redondo, galeria reta no escuro, deposito da obra, salao dos travados, casa de bombas e a grade.
## Planta no comeco de ferramentas/gal_tunel.py.

const VOLTA := [
	[Vector3(0.0, 0.05, 0.6), 0.0],              # pe da escada de marinheiro
	[Vector3(0.0, 0.05, -27.0), 0.0],            # boca da galeria reta
	[Vector3(6.0, 0.05, -54.0), -1.57],          # deposito da obra
	[Vector3(0.0, 0.05, -67.2), 0.0],            # beira do salao
	[Vector3(0.0, 0.05, -97.6), 0.0],            # porta da casa de bombas
	[Vector3(0.0, 0.05, -132.6), 0.0],           # tunel final
]
const PECAS := "galeria_pecas"
const T := [9, 10, 11, 12]
const FUNDO := -0.9
const COMECA := -0.18             ## nivel da agua quando ele chega
const AFOGA := 0.42
const TEMPO := 190.0              ## segundos ate encher
const MEIO := Vector3(0, 0, -79)

var _mapa: Dictionary
var _etapa := ""
var _agua_salao: MeshInstance3D
var _nivel := COMECA
var _enchendo := false
var _tem_volante := false
var _aberta := {"GOIÁS": true, "ARAGUAIA": true, "TOCANTINS": false}
var _tampas := {}
var _volante_no: Node3D
var _onde_volante := ""
var _porta_saida: Node3D
var _tampa_saida: StaticBody3D
var _ronco: AudioStreamPlayer3D
var _cido: Boneco
var _fim := false

func bagagem() -> Dictionary:
	return {"pistola": 1, "spas": 1, "ak": 1}

func nascimento() -> Array:
	return VOLTA[mini(marco, VOLTA.size() - 1)]

func area_de_andar() -> AABB:
	return AABB(Vector3(-14, -3.4, -152), Vector3(36, 6.4, 156))

func aviso_de_espera() -> String:
	return "Choveu dois dias..."

func elenco() -> Dictionary: return super().merged({13: 1, 14: 2})

func camera_do_menu() -> Array:
	return [Vector3(1.0, 1.2, -4.0), Vector3(-0.4, 1.4, -26), 62.0]

func montar() -> void:
	raio_de_andar = 0.35
	celula = 0.15
	armas_da_turma = ["ak", "metralha", "pistola", "ak"]
	clima(7.6, 0.9, 0.3, 1.2)
	_ambiente.ambient_light_energy = 0.75
	_ambiente.fog_density = 0.013
	_ambiente.fog_light_color = Color("172629")
	_ambiente.tonemap_exposure = 2.46
	_ambiente.glow_intensity = 0.64
	carregar("galeria")
	DetalhesGaleria.montar(self)
	# o facho do salao nasce no encontro das nervuras do teto: a sombra delas apagava a luz inteira. So gente e coisa solta fazem sombra nele
	for l: SpotLight3D in find_children("*", "SpotLight3D", true, false):
		if l.position.distance_to(Vector3(MEIO.x, 7.9, MEIO.z)) < 0.3:
			l.shadow_caster_mask = 0xFFFFF & ~Cenario.CAMADA
			l.light_energy = 17.0
			l.light_volumetric_fog_energy = 1.7
	# Painéis junto ao guarda-corpo do fundo. Fica livre a passagem atrás deles.
	for lado: float in [-1.0, 1.0]:
		solido(Vector3(3.12, 2.4, 0.51), Vector3(6.55 * lado, 1.2, -128.02))
		solido(Vector3(0.34, 2.4, 1.46), Vector3(5.16 * lado, 1.2, -128.96))
	luz(Vector3(-0.9, 2.2, -4.6), Color("9cb9cb"), 0.91, 6.8, false)
	luz(Vector3(-0.7, 2.1, -23.1), Color("7896ab"), 0.63, 6.2, false)
	luz(Vector3(1.75, 1.9, -34.6), Color("f3ad69"), 1.43, 7.6, false)
	luz(Vector3(-2.4, 2.28, -51.5), Color("91c4d3"), 1.65, 8.8, false)
	luz(Vector3(0.9, 1.78, -63.1), Color("e9ac6b"), 1.03, 6.6, false)
	_mapa = JSON.parse_string(FileAccess.get_file_as_string(Cenario.PASTA + "galeria_mapa.json"))
	for r: Array in _mapa["rampas"]:
		var a := Vector3((r[0] + r[1]) * 0.5, r[3], r[2])
		var b := Vector3((r[0] + r[1]) * 0.5, r[5], r[4])
		# O piso seco começa 20 cm antes do último degrau. A rampa termina na quina.
		if b.y > a.y:
			b.z += 0.20
		var s := StaticBody3D.new()
		s.add_to_group("chao_nav")
		add_child(s)
		s.look_at_from_position((a + b) * 0.5, b, Vector3.UP)
		Obra.colisor(s, Vector3(r[1] - r[0], 0.24, a.distance_to(b) + 0.1), Vector3(0, -0.12, 0))
	_aguas()
	_comportas()
	_gente()
	_roteiro()
	chuva(Vector3(0, -1.0, -164), Vector3(12, 0, 9), 900)
	sonda(Vector3(0, 1.6, -13), Vector3(4.8, 3.4, 31), true)
	sonda(Vector3(0, 1.9, -47), Vector3(8.4, 4, 38), true)
	sonda(Vector3(12.6, 2.2, -55), Vector3(17, 4.6, 18), true)
	sonda(Vector3(0, 3.4, -79), Vector3(23, 9.5, 23), true)
	sonda(Vector3(0, 2.0, -115), Vector3(27, 10.5, 33), true)
	sonda(Vector3(0, 1.5, -142), Vector3(4.6, 3.2, 23), true)

# ------------------------------------------------------------------ agua

func _lamina(x0: float, x1: float, z0: float, z1: float, y: float, corre := 0.03) -> MeshInstance3D:
	var p := PlaneMesh.new()
	p.size = Vector2(x1 - x0, z1 - z0)
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/agua.gdshader")
	m.set_shader_parameter("ruido", load("res://assets/texturas/reboco_n.jpg"))
	m.set_shader_parameter("correnteza", corre)
	m.set_shader_parameter("espuma", load("res://assets/texturas/mancha.jpg"))
	p.material = m
	var mi := MeshInstance3D.new()
	mi.mesh = p
	mi.position = Vector3((x0 + x1) * 0.5, y, (z0 + z1) * 0.5)
	add_child(mi)
	return mi

func _aguas() -> void:
	_lamina(-2.3, 2.3, -28.1, 2.2, 0.07, 0.12)
	_lamina(-4.0, 4.0, -66.0, -28.1, 0.05, 0.09)
	_agua_salao = _lamina(-11, 11, -91.4, -68.3, COMECA, 0.05)
	# a camera nao mergulha: por baixo a agua e so uma folha vista do avesso
	var tampa := StaticBody3D.new()
	tampa.collision_layer = Cenario.SO_CAMERA
	tampa.collision_mask = 0
	var forma := CollisionShape3D.new()
	var caixa := BoxShape3D.new()
	caixa.size = Vector3(22, 0.3, 23)
	forma.shape = caixa
	forma.position.y = -0.09
	tampa.add_child(forma)
	_agua_salao.add_child(tampa)
	_lamina(-13, 13, -131, -99, -1.5, 0.06)
	_lamina(-2.2, 2.2, -153.6, -131.0, 0.06, 0.14)
	_ronco = _voz("pra_fonte", MEIO + Vector3.UP, -6.0, true, 10.0)
	_ronco.pitch_scale = 0.62
	_ronco.play()
	var c := _voz("pra_fonte", Vector3(0, 0.3, -20), -16.0, true, 7.0)
	c.pitch_scale = 0.8
	c.play()
	var f := _voz("pra_fonte", Vector3(0, 0.5, -156), -4.0, true, 9.0)
	f.pitch_scale = 0.7
	f.play()
	if marco >= 4:
		_nivel = FUNDO + 0.08
		_agua_salao.position.y = _nivel
	else:
		# a passagem pra casa de bombas fica fechada por uma comporta de verdade, que sobe quando a agua desce
		_tampa_saida = solido(Vector3(3.4, 4.0, 0.3), Vector3(0, 0.6, -90.1))
		_porta_saida = Node3D.new()
		_porta_saida.position = Vector3(0, 0.55, -90.12)
		add_child(_porta_saida)
		Cenario.por_peca(_porta_saida, "comporta", Transform3D.IDENTITY, PECAS)

func _voz(nome: String, pos: Vector3, db: float, laco := false, alcance := 9.0) -> AudioStreamPlayer3D:
	var p := AudioStreamPlayer3D.new()
	var s := (load("res://assets/sons/%s.wav" % nome) as AudioStreamWAV).duplicate() as AudioStreamWAV
	if laco:
		s.loop_mode = AudioStreamWAV.LOOP_FORWARD
		s.loop_end = int(s.get_length() * s.mix_rate)
	p.stream = s
	p.volume_db = db
	p.unit_size = alcance
	p.bus = "Lugar"
	p.position = pos
	add_child(p)
	return p

# ------------------------------------------------------------------ comportas

func _na_comporta(nome: String, q: Vector3) -> Vector3:
	var c: Array = _mapa["comportas"][nome]
	return Vector3(c[0], 0, c[1]) + Basis(Vector3.UP, deg_to_rad(c[2])) * q

func _comportas() -> void:
	if marco >= 4:
		_aberta = {"GOIÁS": false, "ARAGUAIA": false, "TOCANTINS": true}
	for nome: String in _aberta:
		var t := Node3D.new()
		t.position = _na_comporta(nome, Vector3(0, 0.5 + (2.7 if _aberta[nome] else 0.0), -0.12))
		t.rotation_degrees.y = _mapa["comportas"][nome][2]
		add_child(t)
		Cenario.por_peca(t, "comporta", Transform3D.IDENTITY, PECAS)
		_tampas[nome] = t
		if marco < 4:
			usavel(_na_comporta(nome, Vector3(2.2, 0.75, 0.5)), "Comporta " + nome, _mexer.bind(nome), 1.7, true)
	_volante_no = Node3D.new()
	add_child(_volante_no)
	Cenario.por_peca(_volante_no, "volante", Transform3D.IDENTITY, PECAS)
	_volante_no.visible = false

## So existe um volante: tem que tirar de uma e levar pra outra
func _mexer(nome: String) -> void:
	if not _tem_volante:
		if _onde_volante == nome:
			_onde_volante = ""
			_tem_volante = true
			_volante_no.visible = false
			Som.em("cartucho", _na_comporta(nome, Vector3(2.2, 0.75, 0.5)), 2.0, 0.7)
			tela.bonus("VOLANTE NA MÃO")
		else:
			tela.narrar("O eixo estava ali. Faltava o volante." if _onde_volante == "" else "O volante ficou na " + _onde_volante + ".", 2.2)
		return
	_tem_volante = false
	_onde_volante = nome
	_volante_no.visible = true
	_volante_no.position = _na_comporta(nome, Vector3(2.2, 0.75, 0.6))
	_volante_no.rotation_degrees = Vector3(0, _mapa["comportas"][nome][2], 0)
	_aberta[nome] = not _aberta[nome]
	Som.em("portao", _na_comporta(nome, Vector3(0, 1, 0)), 6.0, 0.5)
	create_tween().tween_property(_volante_no, "rotation:z", TAU * 2.0, 2.4)
	create_tween().tween_property(_tampas[nome], "position:y", 0.5 + (2.7 if _aberta[nome] else 0.0), 2.4).set_trans(Tween.TRANS_SINE)
	if _aberta == {"GOIÁS": false, "ARAGUAIA": false, "TOCANTINS": true}:
		_desceu()
	elif nome == "GOIÁS" or nome == "ARAGUAIA":
		if not _aberta[nome]:
			conversa([["Essa eu sabia por que estava fechando.", 2.4]])

func _desceu() -> void:
	_aguardar_bombas()
	_enchendo = false
	marco = 4
	no_marco[jogador.quem] = jogador.fechar_mochila()
	for u: Dictionary in _usaveis:
		if (u["texto"] as String).begins_with("Comporta"):
			u["ligado"] = false
	_tarefa("Seguir pela passagem da casa de bombas")
	var t := create_tween()
	t.tween_method(func(v: float) -> void:
		_nivel = v
		_agua_salao.position.y = v, _nivel, FUNDO + 0.08, 9.0).set_trans(Tween.TRANS_SINE)
	t.parallel().tween_property(_ronco, "volume_db", 4.0, 2.0)
	# a comporta da saida sobe junto: da pra passar com a agua ainda baixando
	Som.em("portao", _porta_saida.global_position + Vector3.UP, 4.0, 0.45)
	var s := create_tween()
	s.tween_property(_porta_saida, "position:y", 3.35, 3.2).set_trans(Tween.TRANS_SINE).set_delay(0.6)
	s.tween_callback(func() -> void:
		_tampa_saida.free()
		_regiao.bake_navigation_mesh(true))
	t.tween_callback(func() -> void:
		_ronco.volume_db = -14.0
		conversa([["A água foi baixando.\nUm deles tossiu.", 3.0]]))

func _process(delta: float) -> void:
	super(delta)
	if not _enchendo or not jogador.ativo:
		return
	_nivel += (AFOGA - COMECA) / TEMPO * delta
	_agua_salao.position.y = _nivel + sin(_relogio * 0.9) * 0.012
	if _nivel >= AFOGA:
		_enchendo = false
		jogador.ativo = false
		tela.perder("A ÁGUA SUBIU", "Eram vinte e três pessoas.\nNenhuma podia sair andando.")

# ------------------------------------------------------------------ gente

func _gente() -> void:
	var j := Travado.Jeito
	var corpos := ["trava1", "trava2", "trava3", "trava4"]
	var r := RandomNumberGenerator.new()
	r.seed = 23
	var n := 0
	for anel: Array in [[3.2, 5, 0.3], [5.6, 8, 0.0], [8.0, 9, 0.2]]:
		for i: int in anel[1]:
			var a: float = TAU * i / anel[1] + anel[2] + r.randf_range(-0.14, 0.14)
			var p: Vector3 = MEIO + Vector3(cos(a), 0, sin(a)) * (anel[0] + r.randf_range(-0.4, 0.4))
			p.y = FUNDO
			if absf(p.x) < 1.5 and anel[0] > 4.0:
				p.x = 2.2 if p.x >= 0.0 else -2.2
			travado(p, r.randf_range(0, 360), r.randi() % 6, j.EM_PE, corpos[n % 4])
			n += 1
	travado(MEIO + Vector3(0.5, FUNDO, 1.4), 8, 5, j.EM_PE, "professor", "O Professor ia contar tudo quando acordasse.\nNão vai acordar.")

func _lanterna(c: Capanga) -> void:
	var l := SpotLight3D.new()
	l.light_color = Color("ffe9c0")
	l.light_energy = 4.2
	l.light_specular = 0.15
	l.spot_range = 17.0
	l.spot_angle = 19.0
	l.spot_attenuation = 0.6
	l.light_volumetric_fog_energy = 0.64
	l.position = Vector3(-0.2, 1.15, 0.35)
	l.rotation_degrees = Vector3(-17.0 - 2.5 * (c.tipo % 3), 180.0 + signf(c.position.x) * 13.0, 0)
	c.boneco.add_child(l)
	c.caiu.connect(func(_c: Capanga, _t: String) -> void:
		if is_instance_valid(l):
			l.light_energy = 1.0)

func _turma(nome: String, lista: Array) -> Array[Capanga]:
	_etapa = nome
	var l: Array[Capanga] = []
	for c: Array in lista:
		var k := por_capanga(c[0], deg_to_rad(c[1]), c[2], false, c[3], c[4] if c.size() > 4 else 100.0)
		l.append(k)
	return l

# ------------------------------------------------------------------ roteiro

func _tarefa(t: String) -> void:
	tela.onda(t)

func nova_onda() -> void:
	pass

func onda_limpa() -> void:
	match _etapa:
		"reta":
			tela.narrar("RÁDIO: Garapa. Boleto. Responde.\nRÁDIO: Alguém viu esses dois hoje?", 3.6)
			_tarefa("Seguir o Cido")
		"bombas":
			_etapa = "chefe"
			tela.narrar("RÁDIO: O magro foi pra grade. Segura quem vier.", 2.4)
			armas_da_turma = ["ak", "metralha", "spas", "ak"]
			chegando([Vector3(-6.9, 0, -129.2), Vector3(6.9, 0, -129.2)], 4, T)
			depois(1.2, func() -> void:
				# Entra atrás das bombas, fora do eixo do corredor comprido.
				var lugar := Vector3(-6.3, 0, -128.95)
				if not _tapado(lugar) and _tapado(Vector3(6.3, 0, -128.95)):
					lugar.x = 6.3
				var c := por_capanga(lugar, 0.0, 13, false, "m4", 240.0)
				c.acordar(0.4)
				c.caiu.connect(func(_c: Capanga, _t: String) -> void: conversa([["Rifle novo, ainda com a etiqueta de importação.", 2.6]])))
		"chefe":
			_etapa = ""
			_tarefa("Alcançar o Cido")
			tela.narrar("Depois do último tiro sobrou a bomba batendo.\nE, mais longe, uma corrente.", 3.0)

var _guardas: Array[Capanga] = []

func _aguardar_bombas() -> void:
	_guardas = _turma("bombas", [[Vector3(-11.0, 0, -107.6), 0, 9, "ak"], [Vector3(11.0, 0, -108.4), 0, 12, "metralha"], [Vector3(0.4, 0, -119.4), 0, 10, "ak"], [Vector3(-11.0, 0, -122.4), 20, 11, "spas"], [Vector3(11.0, 0, -121.0), -10, 14, "ak"]])
	for c in _guardas:
		c.aguarda_entrada = true

func _liberar_guardas() -> void:
	for c in _guardas:
		if is_instance_valid(c):
			c.aguarda_entrada = false
	_guardas.clear()

func abertura() -> void:
	if marco == 0:
		# Do túnel já se veem as lanternas lá no fundo.
		_guardas = _turma("reta", [[Vector3(-2.2, 0, -43.8), 0, 9, "ak"], [Vector3(2.0, 0, -45.6), 0, 12, "metralha"], [Vector3(-2.4, 0, -55.0), 10, 10, "pistola"], [Vector3(2.4, 0, -59.6), -5, 11, "ak"]])
		for c in _guardas:
			c.aguarda_entrada = true
			_lanterna(c)
	elif marco == 4:
		_aguardar_bombas()
	match marco:
		0:
			_tarefa("Seguir o Cido")
			tela.narrar("A galeria leva a água da praça pro córrego.\nFazia dois dias que chovia.", 3.4)
		1: _tarefa("Seguir o Cido")
		2: _tarefa("Procurar um jeito de passar pelo salão")
		3:
			_tem_volante = true
			_tarefa("Baixar a água")
			_encher()
		4: _tarefa("Atravessar a casa de bombas")
		5: _tarefa("Alcançar o Cido")

func _encher() -> void:
	_nivel = COMECA
	_enchendo = true

func _roteiro() -> void:
	gatilho(Vector3(0, 1, -29.5), Vector3(7, 3, 2.4), func() -> void:
		tela.narrar("Escuro fechado.\nDava pra mirar nas lanternas.", 2.6)
		_liberar_guardas(), 1)
	gatilho(Vector3(6.0, 1, -54.0), Vector3(3.0, 3, 4.0), func() -> void:
		tela.narrar("Três capacetes e três marmitas cheias.\nSaíram dali correndo.", 3.0), 2)
	var k: Array = _mapa["carta"]
	if marco < 3:
		usavel(Vector3(k[0] - 0.5, 1.2, k[2]), "Ler a carta pregada na Kombi", func() -> void:
			tela.ler("PEDIDO DE DEMISSÃO", "Geladeira eu carreguei seis anos. Gente eu não carrego.\nTem vinte e três no salão aí embaixo e a água tá subindo.\nO volante da comporta tá amarrado nesta carta.\nEu não tive coragem de descer. Quem ler, desce.\n\nO consórcio pode descontar.\n\n                    Fabrício (Boleto)\n                    O Garapa também.", func() -> void:
				_tem_volante = true
				tela.bonus("VOLANTE DA COMPORTA")
				_tarefa("Baixar a água")
				conversa([["Ele deixou a ferramenta.\nO resto era comigo.", 2.8]])), 1.8)
	gatilho(Vector3(0, 0.6, -67.0), Vector3(3.4, 3, 2.2), func() -> void:
		if not _tem_volante:
			_tarefa("Achar o volante das comportas")
			tela.narrar("Três comportas e nenhum volante.\nAlguém tinha levado.", 2.8)
			_encher_sem_pressa()
			return
		marco = 3
		no_marco[jogador.quem] = jogador.fechar_mochila()
		_entra_no_salao())
	var m: Array = _mapa["mapa"]
	usavel(Vector3(m[0], 1.0, m[2]), "Olhar o mapa", func() -> void:
		tela.ler("GALERIAS PLUVIAIS, SETOR CENTRAL", "GOIÁS ......... traz água da praça\nARAGUAIA ...... traz água da praça\nTOCANTINS ..... leva pro córrego\n\nEm caso de cheia: fecha quem traz,\nabre quem leva."), 2.0, true)
	usavel(MEIO + Vector3(0.5, 0.6, 1.4), "Falar com o Professor", func() -> void:
		conversa([["PROFESSOR: Moço. O das sete e quinze está atrasado.", 1.2], ["PROFESSOR: Está entrando água na estação.", 1.4], ["GUTO: Eu vou ver isso pro senhor.", 1.2], ["PROFESSOR: Obrigado. O senhor é da Rede?", 1.0], ["GUTO: Do posto.", 2.0]]), 1.9)
	gatilho(Vector3(0, 1, -100.8), Vector3(5, 3, 2.6), func() -> void:
		_tarefa("Atravessar a casa de bombas")
		_liberar_guardas())
	gatilho(Vector3(0, 1, -133.0), Vector3(4.4, 3, 2.4), func() -> void:
		_tarefa("Alcançar o Cido")
		conversa([["O Cido estava de costas. Ele sempre sentou assim,\ncom um pé em cima do outro.", 3.2]]), 5)
	_cido = Boneco.new()
	add_child(_cido)
	_cido.montar("cido", self, 0)
	_cido.empunhar("")
	_cido.position = Vector3(-0.5, 0, -149.6)
	_cido.rotation.y = PI
	_cido.gesto("nervoso")
	gatilho(Vector3(0, 1, -143.4), Vector3(4.4, 3, 2.4), _na_grade)
	cafezinho(Vector3(11.6, 0.8, -58.0))
	cafezinho(Vector3(8.0, 0.8, -62.4))
	cafezinho(Vector3(-11.6, 0.95, -111.8))
	cafezinho(Vector3(1.0, 0.05, -96.0))
	arma_no_chao("spas", Vector3(13.2, 0.85, -58.0), 30)

func _encher_sem_pressa() -> void:
	gatilho(Vector3(0, 0.6, -67.0), Vector3(3.4, 3, 2.2), func() -> void:
		if _tem_volante:
			marco = 3
			no_marco[jogador.quem] = jogador.fechar_mochila()
			_entra_no_salao()
		else:
			depois(2.0, _encher_sem_pressa))

## A lanterna passa e acha um rosto, depois outro, depois o Professor
func _entra_no_salao() -> void:
	var olho := Vector3(0, 1.7, -67.6)
	filmar([
		{"de": olho, "ate": olho + Vector3(0, 0, -0.8), "pra": MEIO + Vector3(-5.2, 0.7, 0), "pra2": MEIO + Vector3(4.6, 0.7, 1.0), "lente": [46, 40], "dur": 4.2, "fala": "Contei vinte e três.\nA água estava na cintura do mais baixo.", "folga": 1.4},
		{"de": MEIO + Vector3(1.5, 0.75, 3.4), "ate": MEIO + Vector3(1.1, 0.75, 2.9), "pra": MEIO + Vector3(0.5, 0.62, 1.4), "lente": [36, 28], "torce": [0.0, 0.25], "dur": 3.0},
	], func() -> void:
		_tarefa("Baixar a água")
		_encher())

# ------------------------------------------------------------------ a grade

func _na_grade() -> void:
	if _fim:
		return
	_fim = true
	_tarefa("")
	jogador.trocar_arma("")
	jogador.ativo = false
	var g := jogador.boneco
	jogador.global_position = Vector3(0.35, 0.02, -146.6)
	jogador.guinada = 0.0
	g.rotation.y = PI
	var c := _cido
	var rosto_c := Vector3(-0.35, 1.62, -148.6)
	var perto_c := {"de": Vector3(0.15, 1.6, -147.9), "ate": Vector3(0.02, 1.61, -148.05), "pra": c, "lente": [34, 28]}
	var perto_g := {"de": Vector3(0.02, 1.66, -147.52), "ate": Vector3(0.06, 1.67, -147.46), "pra": g, "lente": [46, 40]}
	var p := func(base: Dictionary, fala: String, dur: float, extra := {}) -> Dictionary:
		var d := base.duplicate()
		d["fala"] = fala
		d["dur"] = dur
		d["folga"] = maxf(dur - 1.2, 0.8)
		d.merge(extra, true)
		return d
	# quem ficou vivo la atras nao entra na conversa dos dois
	for x: Node in get_tree().get_nodes_in_group("capangas"):
		(x as Capanga).sumir()
	var vira := func() -> void:
		c.gesto("ouve")
		create_tween().tween_property(c, "rotation:y", 0.0, 0.9)
	var homens: Array[Boneco] = []
	filmar([
		{"de": Vector3(0.9, 1.7, -144.6), "ate": Vector3(0.6, 1.6, -145.4), "pra": Vector3(-0.4, 1.3, -149.4), "lente": [50, 42], "dur": 3.4, "faz": func() -> void: Som.em("fri_gelo", rosto_c, -8.0, 1.5)},
		p.call(perto_c, "CIDO: Trouxe meu casaco?", 2.6, {"faz": vira}),
		p.call(perto_g, "GUTO: Trouxe.", 2.0),
		p.call(perto_c, "CIDO: Tá todo furado.", 2.2),
		p.call(perto_g, "GUTO: Cê tá vivo.", 2.4),
		p.call(perto_c, "CIDO: Mais ou menos.", 3.0, {"faz": func() -> void: c.gesto("ri")}),
		p.call(perto_c, "CIDO: Entrega isso pra moça. A estrangeira.\nO Tião ia te levar até ela.", 4.2, {"de": Vector3(0.5, 1.45, -148.0), "pra": Vector3(-0.2, 1.25, -149.2), "faz": func() -> void: c.gesto("fala1")}),
		p.call(perto_g, "", 1.8),
		p.call(perto_c, "CIDO: Ele te mostrou o lacre? Eu falei:\nmeu irmão não acredita em conversa. Mostra o lacre.", 4.6),
		p.call(perto_g, "GUTO: Eu achei o lacre.", 2.4),
		p.call(perto_c, "CIDO: Achou como?", 2.6, {"faz": func() -> void: c.gesto("ouve")}),
		p.call(perto_g, "", 2.6, {"lente": [38, 34]}),
		p.call(perto_c, "CIDO: O Lourival guardou um pastel pra você.\nO Quirino nem queria ir, tava com medo.", 4.4, {"faz": func() -> void: c.gesto("fala1")}),
		p.call(perto_c, "CIDO: Guto. Cadê os meninos?", 3.0, {"lente": [28, 22], "faz": func() -> void: c.gesto("ouve")}),
		p.call(perto_g, "", 5.0, {"lente": [38, 24], "torce": [0.0, 0.6], "rola": [0, -5]}),
		p.call(perto_g, "GUTO: Ele pôs a mão no paletó.", 3.4, {"lente": [24, 22], "torce": [0.6, 0.6], "rola": [-5, -5]}),
		p.call(perto_c, "CIDO: Eu tava fazendo a barba.", 3.6, {"lente": [24, 26], "faz": func() -> void: create_tween().tween_property(c, "position:z", -150.3, 1.6)}),
		p.call(perto_c, "CIDO: Eu só fui fazer a barba, Guto.", 3.8, {"lente": [26, 30]}),
		{"de": Vector3(1.3, 1.8, -145.2), "ate": Vector3(1.2, 1.75, -145.0), "pra": Vector3(0, 1.4, -152.0), "lente": [48, 44], "dur": 4.4, "faz": func() -> void:
			c.gesto("anda")
			c.rotation.y = PI
			create_tween().tween_property(c, "position:z", -154.4, 3.8)
			Som.em("hot_grade", Vector3(0, 1.4, -147.6), 6.0, 0.9)},
		{"de": Vector3(1.0, 1.5, -146.2), "ate": Vector3(0.8, 1.5, -146.6), "pra": Vector3(0, 1.4, -156.0), "lente": [44, 36], "dur": 3.0, "faz": func() -> void:
			var f := holofote(Vector3(0.4, 1.3, -166.0), Vector3.ZERO, Color("fff4dc"), 34.0, 32.0, 26.0, 5.0)
			f.look_at(Vector3(0, 1.3, -146.0))
			f.distance_fade_enabled = false
			halo(f.position, Vector2(2.6, 2.6), Color(1.0, 0.95, 0.82, 0.9))
			c.gesto("espera1")
			Som.em("pra_perua", f.position, 6.0, 0.8)
			homens.append_array(doutor(Vector3(-0.15, 0, -160.6), 0.0, true))},
		{"de": Vector3(0.75, 1.52, -148.2), "ate": Vector3(0.66, 1.52, -148.5), "pra": Vector3(-0.35, 1.62, -160.6), "lente": [17, 13], "dur": 5.4, "fala": "QUINTELA: Boa noite, seu Aparecido.\nO senhor saiu sem assinar.", "folga": 2.6, "faz": func() -> void:
			var l := luz(Vector3(0.5, 1.9, -159.4), Color("cfe0ff"), 0.55, 2.6, false)
			l.light_cull_mask = SO_GENTE
			homens[0].expressao.falar(3.0)
			depois(3.2, sorrir.bind(homens[0]))},
		{"de": Vector3(0.0, 1.62, -147.5), "ate": Vector3(0.04, 1.64, -147.42), "pra": g, "lente": [40, 32], "dur": 2.6},
	], func() -> void:
		jogador.ativo = false
		ir_para_fase("quadrinho:fim"))
