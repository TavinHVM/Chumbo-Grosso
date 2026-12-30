extends Fase
## Fase 6: Secretaria Extraordinaria do Frio. Saguao, Protocolo, reparticao, sala do Carimbo, arquivo morto e casa de bombas.
## Planta no comeco de ferramentas/sec_predio.py.

const VOLTA := [
	[Vector3(0.0, 0.05, 1.6), 0.0],              # porta da praca
	[Vector3(10.6, 0.05, -4.4), -1.57],          # protocolo
	[Vector3(0.0, 4.25, -12.8), 0.0],            # alto da escadaria
	[Vector3(13.4, 4.25, -18.4), 1.9],           # sala do Carimbo, depois da conversa
	[Vector3(14.2, -4.15, -25.4), 3.14],         # pe da escada, no subsolo
	[Vector3(-4.35, -4.15, -21.6), 3.14],        # corredor F aberto
]
const PECAS := "secretaria_pecas"
const T := [9, 10, 11, 12]
const H1 := 4.2
const HS := -4.2
const LETRAS := "ABCDEFGHIJKL"
const ESP := 0.92                 ## espessura da estante que anda
const FRESTA := 0.03
const PASSO_DO_VOLANTE := 1.05
const INICIO := -10.12

var _mapa: Dictionary
var _etapa := ""
var _portao: Array[Node3D] = []
var _corpo_portao: StaticBody3D
var _tem_chave := false
var _leu_ficha := false
var _estantes: Array[AnimatableBody3D] = []
var _volantes: Array[Node3D] = []
var _vaos: Array[float] = []       ## largura de cada corredor, B em diante. B = 0
var _girando := false
var _voltas := 0
var _carimbo: Boneco
var _servico: Porta

func bagagem() -> Dictionary:
	return {"pistola": 1, "revolver": 1, "spas": 1}

func nascimento() -> Array:
	return VOLTA[mini(marco, VOLTA.size() - 1)]

func area_de_andar() -> AABB:
	return AABB(Vector3(-20.5, -5, -36.5), Vector3(41, 12.5, 40))

func aviso_de_espera() -> String:
	return "Aguarde ser chamado..."

func elenco() -> Dictionary: return super().merged({14: 2})

func camera_do_menu() -> Array:
	return [Vector3(3.6, 1.5, -0.8), Vector3(-6.0, 4.4, -9.0), 62.0]

## Painel de senha: cada tiro chama o proximo
class Painel extends StaticBody3D:
	var numero := 86
	var letra: Label3D
	var viu: Callable
	func levar_bala(pos: Vector3, _dir: Vector3) -> bool:
		numero += 1
		letra.text = "%03d" % numero
		Efeitos.faisca(pos, Vector3.BACK)
		Som.em("acerto", global_position, 6.0, 0.7)
		viu.call(numero)
		return true

func montar() -> void:
	raio_de_andar = 0.35
	armas_da_turma = ["pistola", "revolver", "metralha", "ak"]
	clima(3.05, 0.5, 0.31, 2.1)
	_ambiente.tonemap_exposure = 2.30
	_ambiente.glow_intensity = 0.6
	_ambiente.fog_light_color = Color("151c22")
	_ambiente.fog_density = 0.010      # mais que isso e a rua la fora vira uma parede azul
	carregar("secretaria")
	DetalhesSecretaria.montar(self)
	luz(Vector3(18.7, 2.86, -5.2), Color("ffce82"), 1.93, 5.5, false)
	luz(Vector3(13.3, 3.07, -8.4), Color("96bcb4"), 1.34, 6.1, false)
	luz(Vector3(7.6, 2.82, -4.18), Color("e7c38b"), 1.48, 4.1, false)
	luz(Vector3(-3.4, -2.23, -20.42), Color("e6d7b0"), 0.88, 4.9, false)
	luz(Vector3(5.25, 6.2, -17.7), Color("ffd9a4"), 1.65, 4.3, false)
	_mapa = JSON.parse_string(FileAccess.get_file_as_string(Cenario.PASTA + "secretaria_mapa.json"))
	piso(-20, 20, 5.8, 40, Obra.chao("asfalto_ruim", 4.2, Color(0.95, 0.96, 1.0), 1.0, 0.95, 1.0))
	_chaos()
	_rampas()
	_monta_estantes()
	_monta_portao()
	_servico = porta(Vector3(12.0, H1, -26.55), -90, marco < 3)
	_painel()
	_telefone()
	_gente()
	_roteiro()
	_papel_voando()
	chuva(Vector3(0, 0, 14), Vector3(18, 0, 9), 1800)
	chuva(Vector3(-27, 0, -24), Vector3(6, 0, 12), 900)
	sonda(Vector3(0, 3.6, -6), Vector3(18, 8.6, 12), true)
	sonda(Vector3(14.5, 1.8, -11), Vector3(11, 4, 22), true)
	sonda(Vector3(-4, H1 + 1.9, -24), Vector3(32, 4, 24), true)
	sonda(Vector3(16, H1 + 1.8, -18), Vector3(8, 4, 12), true)
	sonda(Vector3(-7, HS + 1.7, -22), Vector3(26, 3.6, 21), true)
	sonda(Vector3(13, HS + 1.7, -19), Vector3(14, 3.6, 10), true)

## Chao liso onde o modelador nao anotou colisao: saguao e protocolo
func _chaos() -> void:
	solido(Vector3(18.4, 0.3, 17.0), Vector3(0, -0.15, -3.5))
	solido(Vector3(11.4, 0.3, 22.0), Vector3(14.5, -0.15, -11))

func _rampas() -> void:
	for r: Array in _mapa["rampas"]:
		var a := Vector3((r[0] + r[1]) * 0.5, r[3], r[2])
		var b := Vector3((r[0] + r[1]) * 0.5, r[5], r[4])
		if b.y < a.y:
			var c := a
			a = b
			b = c
		var s := StaticBody3D.new()
		s.add_to_group("chao_nav")
		add_child(s)
		s.look_at_from_position((a + b) * 0.5, b, Vector3.UP)
		Obra.colisor(s, Vector3(r[1] - r[0], 0.24, a.distance_to(b) + 0.1), Vector3(0, -0.12, 0))

func _peca(nome: String, pai: Node3D, xf := Transform3D.IDENTITY) -> void:
	Cenario.por_peca(pai, nome, xf, PECAS)

# ------------------------------------------------------------------ portao da escadaria e chave

func _monta_portao() -> void:
	for s: int in [-1, 1]:
		var n := Node3D.new()
		n.position = Vector3(s * 1.95, 0, -5.0)
		add_child(n)
		_peca("portao_e" if s < 0 else "portao_d", n, Transform3D(Basis.IDENTITY, Vector3(-s * 1.95, 0, 0)))
		_portao.append(n)
	_corpo_portao = solido(Vector3(4.0, 2.6, 0.14), Vector3(0, 1.3, -5.0))
	_corpo_portao.collision_layer = 1 << 8 | Cenario.SO_CAMERA        # a bala passa na grade
	if marco >= 2:
		_abre_portao(true)

func _abre_portao(ja := false) -> void:
	_corpo_portao.free()
	for i in 2:
		# abre pro saguao e encosta: pra dentro as folhas atravessavam os degraus
		var g := deg_to_rad(-166.0 if i == 0 else 166.0)
		if ja:
			_portao[i].rotation.y = g
		else:
			create_tween().tween_property(_portao[i], "rotation:y", g, 1.4).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	if not ja:
		Som.em("portao", Vector3(0, 1.2, -5.0), 0.0, 1.2)
		_regiao.bake_navigation_mesh(true)

func _painel() -> void:
	var p := Painel.new()
	p.position = Vector3(14, 3.1, -12.88)
	add_child(p)
	Obra.colisor(p, Vector3(1.6, 0.74, 0.22), Vector3.ZERO)
	var l := Label3D.new()
	l.text = "086"
	l.font = load("res://assets/fontes/bebas.woff2")
	l.font_size = 160
	l.pixel_size = 0.0026
	l.modulate = Color("ff2a18")
	l.outline_size = 0
	l.shaded = false
	l.position = Vector3(0, -0.12, 0.125)
	p.add_child(l)
	p.letra = l
	luz(Vector3(14, 3.0, -12.3), Color("ff3020"), 0.9, 3.0, false)
	p.viu = func(n: int) -> void:
		if n == 88:
			tela.narrar("Senha 88. Fiz que não vi.", 2.4)
		elif n == 100:
			tela.narrar("GUARDA: Ele tá acertando o painel! Tá na fila dos guichês!", 1.8)

# ------------------------------------------------------------------ estantes de volante

func _monta_estantes() -> void:
	_vaos.resize(LETRAS.length() - 1)
	_vaos.fill(FRESTA)
	if marco >= 5:
		_vaos[4] += PASSO_DO_VOLANTE * 2.0
	else:
		_vaos[0] += PASSO_DO_VOLANTE       # corredor B
		_vaos[8] += PASSO_DO_VOLANTE       # corredor J
	for i in LETRAS.length():
		var b := AnimatableBody3D.new()
		b.sync_to_physics = false
		b.add_to_group("chao_nav")
		b.position = Vector3(0, HS, -16.2)
		add_child(b)
		_peca("anda%d" % (i % 3), b, Transform3D(Basis(Vector3.UP, PI if i % 2 else 0.0), Vector3.ZERO))
		_peca("letra" + LETRAS[i], b)
		Obra.colisor(b, Vector3(ESP, 2.9, 7.4), Vector3(0, 1.45, 0))
		var v := Node3D.new()
		v.position = Vector3(0, 1.1, -3.78)
		b.add_child(v)
		_peca("volante", v, Transform3D(Basis.IDENTITY, Vector3(0, -1.1, 3.78)))
		_estantes.append(b)
		_volantes.append(v)
		if i > 0 and marco < 5:
			var u := usavel(Vector3.ZERO, "Girar o volante " + LETRAS[i], func() -> void: _girar(i - 1), 1.75, true)
			b.set_meta("uso", u)
	_arruma_estantes(0.0)

func _onde_ficam() -> Array[float]:
	var x := INICIO + ESP * 0.5
	var l: Array[float] = [x]
	for v: float in _vaos:
		x += ESP + v
		l.append(x)
	return l

func _arruma_estantes(tempo: float) -> void:
	var l := _onde_ficam()
	for i in _estantes.size():
		var b := _estantes[i]
		if b.has_meta("uso"):
			(b.get_meta("uso") as Dictionary)["pos"] = Vector3(l[i], HS + 1.1, -20.1)
		if tempo <= 0.0:
			b.position.x = l[i]
			continue
		if absf(b.position.x - l[i]) > 0.01:
			create_tween().tween_property(b, "position:x", l[i], tempo).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
			create_tween().tween_property(_volantes[i], "rotation:z", _volantes[i].rotation.z + signf(l[i] - b.position.x) * -9.0, tempo)

## Abre o corredor i mais um palmo, tirando do corredor aberto mais perto. So existem dois palmos no arquivo inteiro
func _girar(i: int) -> void:
	if _girando:
		return
	var de := -1
	for k in _vaos.size():
		if k != i and _vaos[k] > 0.5 and (de < 0 or absi(k - i) < absi(de - i)):
			de = k
	if de < 0:
		tela.narrar("Já está aberto até onde dá.", 1.6)
		return
	_girando = true
	_voltas += 1
	_vaos[de] -= PASSO_DO_VOLANTE
	_vaos[i] += PASSO_DO_VOLANTE
	_arruma_estantes(2.2)
	Som.em("portao", Vector3(_estantes[i + 1].position.x, HS + 1.0, -19.0), 0.0, 0.62)
	match _voltas:
		1:
			depois(1.2 if i != 4 else 14.0, func() -> void: conversa([["CAPANGA: Fechou! Fechou comigo dentro!", 1.0], ["CAPANGA: Gira o outro, uai!", 0.9], ["CAPANGA: Qual? Não tô vendo nada!", 1.2]]))
			_reforco()
		4:
			conversa([["CAPANGA: O Finado sumiu foi aqui, perto do F!", 1.6]])
	depois(2.3, func() -> void:
		_girando = false
		if _vaos[i] > PASSO_DO_VOLANTE * 1.5:
			_abriu(i)
		elif i == 4:
			if _viu_o_doutor:
				tela.narrar("Abriu um palmo. Faltava mais uma volta.", 2.4)
			else:
				_na_fresta())

var _viu_o_doutor := false
## Do outro lado do corredor F esta o dono da conta. Ele nao corre
func _na_fresta() -> void:
	_viu_o_doutor = true
	var x := _onde_ficam()[4] + (ESP + _vaos[4]) * 0.5
	var l := doutor(Vector3(x + 0.05, HS, -11.0), 90.0)
	var q := l[0]
	q.gesto("ouve", 0.02)
	l[1].position = Vector3(x + 0.62, HS, -10.6)
	l[1].rotation_degrees.y = -100.0
	l[1].gesto("fala2", 0.02)
	var clareia := luz(Vector3(x - 0.5, HS + 2.1, -12.0), Color("ffe2b0"), 1.5, 3.4, false)
	filmar([
		{"de": Vector3(x + 0.12, HS + 1.62, -20.4), "ate": Vector3(x + 0.05, HS + 1.62, -19.5), "pra": q, "lente": [38, 20], "dur": 2.6, "faz": func() -> void:
			depois(1.3, func() -> void:
				if not is_instance_valid(q):
					return
				Som.em("tambor", Vector3(x, HS + 1.0, -13.0), -8.0, 0.7)
				q.gesto("espera1")
				l[1].gesto("espera2")
				create_tween().tween_property(q, "rotation:y", PI, 0.8).set_trans(Tween.TRANS_SINE))},
		{"de": Vector3(x - 0.12, HS + 1.60, -13.1), "ate": Vector3(x - 0.08, HS + 1.62, -12.7), "pra": q, "lente": [30, 24], "dur": 4.2, "fala": "QUINTELA: Boa noite, seu Martins.\nO senhor vai me desculpar.", "folga": 1.4, "faz": func() -> void:
			depois(2.7, sorrir.bind(q))},
		{"de": Vector3(x + 0.05, HS + 1.62, -19.5), "pra": Vector3(x, HS + 1.5, -11.0), "lente": 26, "dur": 3.0, "fala": "Ele não correu.\nSabia que eu não passava ali.", "folga": 1.6, "faz": func() -> void:
			q.ir_ate([Vector3(x - 3.6, HS, -10.4)], 1.25)
			l[1].ir_ate([Vector3(x + 0.1, HS, -10.3), Vector3(x - 3.0, HS, -10.3)], 1.25)},
	], func() -> void:
		for b in l:
			b.queue_free()
		clareia.queue_free()
		tela.narrar("Faltava mais uma volta.", 2.0))

func _abriu(i: int) -> void:
	if i == 4:
		marco = 5
		no_marco[jogador.quem] = jogador.fechar_mochila()
		for b: AnimatableBody3D in _estantes:
			if b.has_meta("uso"):
				(b.get_meta("uso") as Dictionary)["ligado"] = false
		_tarefa("Entrar no corredor F")
		_regiao.bake_navigation_mesh(true)
		if not _leu_ficha:
			tela.narrar("Corredor F. Abri no palpite.", 2.8)
		return
	tela.narrar(["Bares, alvará cassado. O da Rua 8 estava ali.", "Convênios. A Tamanduá aparecia em quase todos.", "Diárias. Viagem pra Santos, todo mês.", "Escolas. A lista tinha 412 nomes.", "", "Greves. Fotografias, com rosto marcado a caneta.",
		"Hospitais. Uma ala inteira reservada, sem nome de doente.", "Isenções. Quintela, do começo ao fim.", "Jornais. Matéria paga, com o recibo junto.", "Kombis. Alugadas por noite, sem motorista.", "Licitações. Pasta vazia."][clampi(i, 0, 10)], 2.4)

func _reforco() -> void:
	armas_da_turma = ["ak", "metralha", "pistola", "spas"]
	_etapa = "arquivo"
	chegando([Vector3(15.5, HS, -25.6), Vector3(-18.0, HS, -21.8), Vector3(4.6, HS, -31.6)], 6, T)

# ------------------------------------------------------------------ gente e clima

func _deitado(corpo: String, p: Vector3, giro: float) -> void:
	var b := Boneco.new()
	add_child(b)
	b.montar(corpo, self, 0)
	b.empunhar("")
	b.gesto("espera1")
	b.position = p + Vector3.UP * 0.13
	b.rotation_degrees = Vector3(-90, giro, 0)
	Efeitos.poca(p + Vector3.UP * 0.03)

func _gente() -> void:
	_deitado("tamandua2", Vector3(-2.6, 0, -2.6), 40)
	_deitado("tamandua4", Vector3(3.4, 0, -7.4), 200)
	if marco <= 3:
		_carimbo = Boneco.new()
		add_child(_carimbo)
		_carimbo.montar("carimbo", self, 0)
		_carimbo.empunhar("")
		_carimbo.position = Vector3(16.9, H1, -16.2)
		_carimbo.rotation_degrees.y = -90
		_carimbo.gesto("trabalha")
		_carimbo.visible = marco < 3

func _papel_voando() -> void:
	var g := GPUParticles3D.new()
	g.amount = 70
	g.lifetime = 7.0
	g.preprocess = 7.0
	g.position = Vector3(-17.0, H1 + 1.8, -24)
	g.visibility_aabb = AABB(Vector3(-4, -3, -13), Vector3(34, 6, 26))
	var m := ParticleProcessMaterial.new()
	m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	m.emission_box_extents = Vector3(1.0, 1.0, 10.0)
	m.direction = Vector3(1, 0.25, 0)
	m.spread = 25.0
	m.initial_velocity_min = 1.0
	m.initial_velocity_max = 2.8
	m.gravity = Vector3(0, -0.28, 0)
	m.angular_velocity_min = -120.0
	m.angular_velocity_max = 160.0
	m.particle_flag_rotate_y = true
	m.turbulence_enabled = true
	m.turbulence_noise_strength = 1.1
	m.turbulence_noise_scale = 3.0
	g.process_material = m
	var q := QuadMesh.new()
	q.size = Vector2(0.21, 0.29)
	q.orientation = PlaneMesh.FACE_Y
	var mt := StandardMaterial3D.new()
	mt.albedo_color = Color("b8b09a")
	mt.cull_mode = BaseMaterial3D.CULL_DISABLED
	mt.roughness = 1.0
	q.material = mt
	g.draw_pass_1 = q
	add_child(g)

# ------------------------------------------------------------------ roteiro

func _tarefa(t: String) -> void:
	tela.onda(t)

func nova_onda() -> void:
	pass

func onda_limpa() -> void:
	match _etapa:
		"protocolo":
			if not _tem_chave:
				tela.narrar("O chaveiro da escadaria ficava atrás dos guichês.", 2.8)
		"reparticao":
			_tarefa("Falar com o Carimbo")
			tela.narrar("Quarenta mesas, quarenta máquinas de escrever.\nQuase nenhuma tinha fita.", 2.8)
		"arquivo":
			if _leu_ficha:
				_tarefa("Abrir o corredor F")

func _turma(nome: String, lista: Array) -> Array[Capanga]:
	_etapa = nome
	var l: Array[Capanga] = []
	for c: Array in lista:
		var k := por_capanga(c[0], deg_to_rad(c[1]), c[2], false, c[3])
		if c.size() > 4:
			k.gesto_fixo = c[4]
		l.append(k)
	return l

func abertura() -> void:
	match marco:
		0:
			_preparar_protocolo()
			_tarefa("Achar o arquivo")
			tela.narrar("Secretaria Extraordinária do Frio.\nO Cido estava em algum lugar embaixo daquele piso.", 3.0)
		1: _tarefa("Achar a chave da escadaria")
		2:
			_preparar_reparticao()
			_liberar_turma("reparticao")
			_tarefa("Falar com o Carimbo")
		3: _tarefa("Descer pro arquivo morto")
		4: _tarefa("Descobrir onde ele guardou a pasta")
		5: _tarefa("Entrar no corredor F")

func _roteiro() -> void:
	gatilho(Vector3(-3.0, 1, -5.0), Vector3(9.0, 3, 5.0), func() -> void:
		if marco == 0:
			conversa([["A senhora já tinha passado por ali.\nDois tiros, dois homens.", 2.4], ["No mural, um operário segurava um picolé.\nA tinta ainda estava fresca.", 2.8]]))
	var alca := usavel(Vector3(0, 1.1, -5.0), "Abrir o portão", func() -> void:
		if not _tem_chave:
			Som.em("tambor", Vector3(0, 1.1, -5.0), 0.0, 0.8)
			tela.narrar("Trancado. Um aviso dizia que a chave ficava no Protocolo.", 2.4), 1.6, true)
	if marco >= 2:
		alca["ligado"] = false
	gatilho(Vector3(10.6, 1, -4.4), Vector3(2.6, 3, 3.0), func() -> void:
		_tarefa("Achar a chave da escadaria")
		_liberar_turma("protocolo")
		tela.narrar("Levei três manhãs numa fila dessas\npra dar baixa nos documentos do Cido.", 2.8), 1)
	var c: Array = _mapa["chave"]
	if marco < 2:
		usavel(Vector3(c[0] + 0.9, 1.4, c[2]), "Pegar a chave da escadaria", func() -> void:
			_tem_chave = true
			Som.em("cartucho", Vector3(c[0], 1.4, c[2]), 0.0, 1.5)
			tela.bonus("CHAVE DA ESCADARIA")
			_tarefa("Abrir o portão da escadaria")
			alca["ligado"] = false
			usavel(Vector3(0, 1.1, -5.0), "Destrancar o portão", func() -> void:
				_preparar_reparticao()
				_abre_portao()
				_tarefa("Subir pra repartição"), 1.8)
			_turma("saguao", [[Vector3(-4.6, 0, -10.4), 60, 12, "ak"], [Vector3(4.0, H1, -12.9), 0, 10, "pistola"]]), 1.7)
	gatilho(Vector3(0, H1 + 0.6, -12.8), Vector3(6.0, 2.6, 2.0), func() -> void:
		_tarefa("Falar com o Carimbo")
		_liberar_turma("reparticao"), 2)
	if marco < 3:
		usavel(Vector3(16.2, H1 + 1.2, -17.0), "Falar com o Carimbo", _papo_com_o_carimbo, 2.0)
	else:
		_atestado()
	gatilho(Vector3(14.2, HS + 1, -25.6), Vector3(3.6, 2.6, 2.6), func() -> void:
		_tarefa("Descobrir onde ele guardou a pasta")
		tela.narrar("As estantes corriam em trilho, no volante.\nPra abrir um corredor tinha que fechar outro.", 3.0)
		_turma("fichario", [[Vector3(9.4, HS, -18.0), 40, 11, "ak"], [Vector3(-3.0, HS, -22.0), 90, 9, "metralha"], [Vector3(-14.0, HS, -22.0), 90, 12, "pistola"]]), 4)
	var f: Array = _mapa["fichario"]
	usavel(Vector3(f[0], f[1] + 0.2, f[2]), "Mexer no fichário", func() -> void:
		tela.ler("FICHÁRIO, LETRA F", "FERIADOS, justificativa de\nFILTRO de água, falta de\nFINADO, sr.: ver FINADOS\nFINADOS, ponto facultativo de\nFISCAIS, presentes aos\n\n(na margem, a lápis: Fui.)", func() -> void:
			_leu_ficha = true
			_tarefa("Abrir o corredor F")
			conversa([["Finados, ponto facultativo de.\nSó podia ser ele.", 2.6]])), 1.9, true)
	gatilho(Vector3(-4.35, HS + 1, -10.0), Vector3(5.0, 2.6, 3.0), func() -> void:
		_tarefa("Seguir pela galeria")
		conversa([["A caixa do F estava vazia.\nEle já tinha passado.", 2.6], ["Barulho de corrente e água.", 2.0]]))
	var x: Array = _mapa["caixa"]
	usavel(Vector3(x[0], x[1] + 0.3, x[2]), "Olhar a caixa 44", func() -> void:
		tela.ler("CAIXA 44", "GUIA DE CARGA Nº 1100\nCarga: caroço, 24 vol.\nDestino: praças diversas\nResponsável:\n\n                    G. Martins", func() -> void:
			conversa([["A minha assinatura, mil e cem vezes.\nEles faziam o G melhor que eu.", 3.2]])), 1.6, true)
	var a: Array = _mapa["alcapao"]
	usavel(Vector3(a[0], HS + 0.9, a[2]), "Descer pela galeria", func() -> void:
		jogador.ativo = false
		tela.narrar("O Cido tinha pulado no escuro, algemado.\nAchava que eu era um deles.", 3.0)
		await get_tree().create_timer(4.4, false, false, true).timeout
		ir_para_fase("quadrinho:galeria"), 2.3)
	usavel(Vector3(19.3, 1.5, -5.0), "Ler o mural", func() -> void:
		tela.ler("MURAL", "Faltam 40 freezers no inventário.\n\nO setor responsável tem até sexta\npra justificar ou baixar como quebrados."), 1.6, true)
	bilhete(Vector3(-12.6, H1 + 0.8, -23.9), "MEMORANDO 31", "Retirar os elementos parados da praça\nantes da cerimônia e acondicionar\nem local adequado.\n\nCumpra-se.", 6)
	cafezinho(Vector3(15.4, 0.8, -18.4))
	cafezinho(Vector3(15.55, H1 + 0.8, -16.0))
	cafezinho(Vector3(12.6, HS + 0.8, -19.1))
	cafezinho(Vector3(-8.5, H1 + 0.8, -30.2))

# O corredor e a escada deixam ver o próximo combate antes do gatilho.
var _em_espera: Array[Capanga] = []

func _aguardar(t: Array[Capanga]) -> void:
	_em_espera = t
	for c in t:
		c.aguarda_entrada = true

func _liberar_turma(nome: String) -> void:
	_etapa = nome
	for c in _em_espera:
		if is_instance_valid(c):
			c.aguarda_entrada = false
	_em_espera.clear()

func _preparar_protocolo() -> void:
	var t := _turma("protocolo", [[Vector3(12.0, 0, -15.0), 20, 9, "pistola"], [Vector3(14.4, 0, -17.4), 0, 12, "metralha"], [Vector3(17.6, 0, -8.6), -30, 10, "revolver", "espera3"], [Vector3(11.2, 0, -19.8), 10, 11, "pistola"]])
	t[2].ronda = [Vector3(18.8, 0, -8.6), Vector3(18.8, 0, -2.6)]
	_aguardar(t)

func _preparar_reparticao() -> void:
	var t := _turma("reparticao", [[Vector3(-6.2, H1, -18.6), 20, 9, "ak"], [Vector3(-12.6, H1, -22.6), 60, 12, "ak"], [Vector3(2.6, H1, -21.6), -10, 10, "metralha"], [Vector3(-1.2, H1, -29.0), 0, 11, "pistola"], [Vector3(9.6, H1, -30.4), -40, 15, "ak"], [Vector3(-17.6, H1, -31.8), 40, 14, "revolver"]])
	t[3].ronda = [Vector3(-1.2, H1, -29.0), Vector3(-9.0, H1, -31.8)]
	t[4].ronda = [Vector3(9.8, H1, -31.0), Vector3(9.8, H1, -16.0)]
	_aguardar(t)

const MESA_DO_FONE := Vector3(15.62, H1 + 0.79, -16.36)
var _gancho: Node3D
## Telefone preto de disco na mesa dele. O gancho e peca solta: sai quando o Guto atende
func _telefone() -> void:
	var n := Node3D.new()
	n.position = MESA_DO_FONE
	n.rotation_degrees.y = -78.0
	add_child(n)
	var preto := Obra.verniz(Obra.liso(Color("121212"), 0.3), 0.7, 0.18)
	Obra.caixa(n, Vector3(0.205, 0.022, 0.19), preto, Vector3(0, 0.011, 0))
	Obra.tubo(n, 0.138, 0.085, preto, Vector3(0, 0.064, 0), Vector3(0, 45, 0), 0.074, 4)
	for s in [-1.0, 1.0]:
		Obra.caixa(n, Vector3(0.022, 0.03, 0.06), preto, Vector3(s * 0.056, 0.118, 0))
	Obra.tubo(n, 0.047, 0.008, Obra.liso(Color("b9b4a6"), 0.35), Vector3(0, 0.068, 0.079), Vector3(57, 0, 0), -1.0, 24)
	Obra.tubo(n, 0.019, 0.011, preto, Vector3(0, 0.069, 0.081), Vector3(57, 0, 0), -1.0, 18)
	_gancho = Node3D.new()
	n.add_child(_gancho)
	Cenario.por_peca(_gancho, "gancho", Transform3D.IDENTITY, "hotel_pecas")

var _fone_na_mao: Node3D
func _na_orelha(sim: bool) -> void:
	if is_instance_valid(_fone_na_mao):
		_fone_na_mao.queue_free()
	if not sim:
		return
	_fone_na_mao = Node3D.new()
	jogador.boneco.segurar(_fone_na_mao)
	# o fone corre ao longo da palma, com as duas pontas viradas pro rosto
	Cenario.por_peca(_fone_na_mao, "gancho", Transform3D(Basis.from_euler(Vector3(0, PI * 0.5, PI * 0.5)), Vector3(0.10, 0.02, 0.0)), "hotel_pecas")

func _papo_com_o_carimbo() -> void:
	_carimbo.gesto("fala1")
	var g := func(n: String) -> void:
		if is_instance_valid(_carimbo):
			_carimbo.gesto(n)
	jogador.ativo = false
	var c := _carimbo
	var toca := func() -> void: Som.em("hot_telefone", MESA_DO_FONE, 0.0)
	var vira := jogador.global_position - c.global_position
	create_tween().tween_property(c, "rotation:y", c.rotation.y + angle_difference(c.rotation.y, atan2(vira.x, vira.z)), 0.5).set_trans(Tween.TRANS_SINE)
	filmar([
		{"de": Vector3(14.4, H1 + 1.55, -15.2), "ate": Vector3(14.7, H1 + 1.55, -15.4), "pra": c, "lente": [42, 40], "dur": 3.0, "fala": "CARIMBO: Chumbo. Quanto tempo, rapaz.\nSenta aí, tem café na garrafa.", "folga": 1.0},
		{"de": c.position + Vector3(-0.6, 1.7, 0.5), "ate": c.position + Vector3(-0.8, 1.66, 0.3), "pra": jogador.boneco, "lente": [38, 34], "dur": 2.0, "fala": "GUTO: Cadê o meu irmão?", "folga": 0.8},
		{"de": Vector3(15.7, H1 + 1.6, -15.5), "pra": c, "lente": 34, "dur": 2.6, "fala": "CARIMBO: Lá embaixo, com cinco. Eu ia te ligar.", "folga": 0.8},
		{"de": c.position + Vector3(-0.7, 1.7, -0.4), "pra": jogador.boneco, "lente": 32, "dur": 2.4, "fala": "GUTO: Você ligou. Pro Quintela.", "folga": 0.8},
		{"de": Vector3(15.9, H1 + 1.64, -16.0), "ate": Vector3(16.1, H1 + 1.64, -16.05), "pra": c, "lente": [30, 24], "dur": 2.0, "fala": "CARIMBO: Também.", "folga": 0.8},
		{"de": Vector3(14.75, H1 + 1.16, -15.85), "ate": Vector3(14.9, H1 + 1.12, -15.95), "pra": MESA_DO_FONE + Vector3.UP * 0.07, "lente": [34, 26], "dur": 1.9, "faz": toca},
		{"de": Vector3(15.9, H1 + 1.64, -16.0), "pra": c, "lente": [28, 24], "dur": 1.8, "faz": func() -> void:
			toca.call()
			c.gesto("nervoso")},
		{"de": c.position + Vector3(-0.7, 1.68, -0.2), "ate": c.position + Vector3(-0.8, 1.68, -0.2), "pra": jogador.boneco, "lente": [32, 28], "dur": 2.6, "fala": "QUINTELA: Wanderson, ele já chegou?", "folga": 1.0, "faz": func() -> void:
			Som.em("pegar_arma", MESA_DO_FONE, -8.0, 1.6)
			_gancho.visible = false
			jogador.boneco.gesto("telefone", 0.05)
			_na_orelha(true)},
		{"de": c.position + Vector3(-0.8, 1.68, -0.2), "pra": jogador.boneco, "lente": 26, "dur": 1.8, "fala": "GUTO: Já.", "folga": 0.8},
		{"de": Vector3(14.75, H1 + 1.6, -15.3), "pra": c, "lente": [32, 28], "dur": 2.6, "fala": "QUINTELA: Ah. Boa noite, seu Martins.", "folga": 1.0},
		{"de": c.position + Vector3(-0.85, 1.67, -0.1), "ate": c.position + Vector3(-1.0, 1.67, -0.1), "pra": jogador.boneco, "lente": [26, 20], "dur": 3.8, "fala": "QUINTELA: Diga ao Wanderson\nque a escritura sai em janeiro.", "folga": 1.6},
		{"de": Vector3(15.9, H1 + 1.6, -15.9), "pra": c, "lente": [28, 22], "dur": 2.0, "faz": func() -> void:
			Som.em("cartucho", MESA_DO_FONE, -4.0, 0.7)
			_gancho.visible = true
			_na_orelha(false)
			jogador.boneco.gesto("")
			c.gesto("fala1")},
		{"de": Vector3(14.0, H1 + 1.9, -18.6), "pra": c, "lente": 46, "dur": 5.2, "fala": "CARIMBO: A pasta? Se eu soubesse, tinha vendido.\nO Cido passou uma tarde no fichário e saiu rindo.", "folga": 1.6},
		{"de": Vector3(15.6, H1 + 1.58, -15.7), "ate": Vector3(16.0, H1 + 1.6, -15.9), "pra": c, "lente": [32, 26], "dur": 4.4, "fala": "CARIMBO: Ele me pediu um documento novo, pra sumir. Eu fiz.\nDepois avisei o homem. Eu tenho filha, Chumbo.", "folga": 1.4, "faz": g.bind("nervoso")},
		{"de": c.position + Vector3(-0.8, 1.66, 0.35), "ate": c.position + Vector3(-1.0, 1.66, 0.25), "pra": jogador.boneco, "lente": [30, 22], "torce": [0.0, 0.35], "dur": 3.0, "fala": "GUTO: Eu enterrei um caixão, Wanderson.", "folga": 1.0},
		{"de": Vector3(15.9, H1 + 1.6, -15.8), "pra": c, "lente": 26, "dur": 3.6, "fala": "CARIMBO: Enterrou. Tinha um homem dentro.\nSó não era o seu.", "folga": 1.2},
		{"de": c.position + Vector3(-0.7, 1.68, 0.2), "pra": jogador.boneco, "lente": 22, "torce": 0.4, "dur": 1.8, "fala": "GUTO: Quem era?", "folga": 0.8},
		{"de": Vector3(16.1, H1 + 1.62, -15.9), "pra": c, "lente": [26, 20], "dur": 3.4, "fala": "CARIMBO: Tava sem documento. Eu fiz um.", "folga": 1.4},
	], func() -> void:
		jogador.ativo = true
		marco = 3
		no_marco[jogador.quem] = jogador.fechar_mochila()
		_servico.trancada = false
		_atestado()
		_tarefa("Descer pro arquivo morto")
		# ele sai correndo pela reparticao enquanto o Guto olha o papel, e so some quando ninguem mais esta vendo
		c.ir_ate([Vector3(16.9, H1, -17.9), Vector3(13.4, H1, -19.7), Vector3(9.8, H1, -19.7), Vector3(9.6, H1, -31.0)], 3.5, c.queue_free))

func _atestado() -> void:
	bilhete(Vector3(18.5, H1 + 1.13, -13.2), "ATESTADO DE ÓBITO (XEROX)", "Nome: Aparecido Martins\nData: 23/12/1988\nReconhecido por: W. (colega)\n\nObservação: família preferiu não ver.", 10, func() -> void:
		conversa([["Alguém ficou seis anos debaixo do nome do meu irmão.\nEu levei flor.", 3.4]]))
