extends Fase
## Fase 1: Bar do Tonho, Setor Central, dezembro de 1994. Rua, salao, apagao, quintal, sobrado e a volta pro carro.

const ALT := 3.5
const PISO_CIMA := 3.36
const FALAS := [
	"Esses não voltavam mais. Iam mandar outros.",
	"Silêncio. Só a chuva e a geladeira.",
	"O Tonho não saiu de trás do balcão.\nPassou mais um café.",
	"O Tonho pôs o pastel de volta na estufa.",
]
const TAMANDUA := [9, 10, 11, 12]
## de onde recomeca quem morre: carro, salao, salao no escuro, quintal, janela do sobrado
const VOLTA := [[Vector3(-38.8, 0.05, 11.6), -1.45], [Vector3(-0.6, 0.05, 1.2), PI], [Vector3(0.4, 0.05, -2.2), -1.2], [Vector3(5.8, 0.05, -12.2), 1.3], [Vector3(-9.9, 3.4, 2.2), PI]]

enum Etapa { RUA, TRIO, SALAO, ESCURO, QUINTAL, SOBRADO, FUGA, CARRO }

var etapa := Etapa.RUA
var _mapa: Dictionary
var _trio: Array[Capanga] = []
var _lustre: Quebravel
var _neon: Array = []
var _tonho: Travado
var _tem_fusivel := false
var _no_escuro: Array[Capanga] = []
var _estourou := false
var _caminhao: Node3D

func nascimento() -> Array:
	return [Vector3(0.6, 0.05, 13.4), -0.12] if sem_fim else VOLTA[mini(marco, VOLTA.size() - 1)]

func area_de_andar() -> AABB:
	return AABB(Vector3(-44.4, -0.5, -20), Vector3(61.4, 7.2, 39))

func montar() -> void:
	_mapa = JSON.parse_string(FileAccess.get_file_as_string(Cenario.PASTA + "bar_mapa.json"))
	raio_de_andar = 0.32
	armas_da_turma = ["pistola", "pistola", "revolver"]
	clima(5.0, 6.33, 0.23)
	_ambiente.tonemap_exposure = 1.82
	_ambiente.glow_intensity = 0.60
	_ambiente.fog_light_color = Color("18212b")
	_ambiente.fog_density = 0.016
	Cenario.montar(self, "bar")
	_chao()
	_solidos()
	_do_quarteirao()
	_vidros()
	_moveis()
	_luzes()
	_samambaias()
	DetalhesBar.fachada(self)
	DetalhesBar.salao(self)
	_tonho = travado(Vector3(-0.9, 0, -4.75), 8, 0, Travado.Jeito.NORMAL, "tonho",
		"O Tonho era o único que sabia por que me chamou.\nAgora ninguém mais ia me contar.")
	_tonho.boneco.gesto("trabalha")
	porta(Vector3(4.2, 0, -7.9), 90).peca = "porta_verde"
	chuva(Vector3(-15.7, 0, 12.9), Vector3(30.7, 0, 5.9), 7600)
	chuva(Vector3(-3.0, 0, -15.6), Vector3(11, 0, 4.3), 2200)
	sonda(Vector3(0, 1.7, 0), Vector3(16.4, 3.6, 12.4), true)
	sonda(Vector3(0, 2.6, 12.5), Vector3(27, 6.0, 12.6), false)
	sonda(Vector3(-29.0, 2.6, 12.5), Vector3(31, 6.0, 12.6), false)
	sonda(Vector3(-3.7, 2.2, -15.2), Vector3(24.4, 5.0, 10), false)
	sonda(Vector3(-11.8, PISO_CIMA + 1.5, -2), Vector3(7.2, 3.0, 16), true)
	if not sem_fim:
		_papeis()
	# a roupa que a dona Lazara nunca mais recolheu: [meio, largura, altura, cor, desenho]
	for r: Array in [[Vector3(-5.2, 2.18, -14.2), 1.5, 1.5, "a09a8c", 1], [Vector3(-3.3, 2.16, -14.2), 0.6, 0.8, "b9b3a2", 0], [Vector3(-2.3, 2.14, -15.2), 1.6, 1.6, "a8a294", 2], [Vector3(-0.4, 2.14, -14.2), 0.55, 0.75, "3c566e", 0],
			[Vector3(0.6, 2.14, -15.2), 0.9, 0.9, "a59c80", 1], [Vector3(2.0, 2.16, -14.2), 1.4, 1.45, "5a3234", 3], [Vector3(-5.6, 2.18, -15.2), 0.5, 0.8, "7a1712", 0]]:
		var v := Varal.new()
		v.larg = r[1]
		v.alto = r[2]
		v.cor = Color(r[3])
		v.desenho = r[4]
		v.position = r[0]
		add_child(v)

func camera_do_menu() -> Array:
	return [Vector3(1.75, 0.72, 14.9), Vector3(-0.75, 2.3, 8.0), 50.0]

## So o modo sem fim conta onda
func nova_onda() -> void:
	if sem_fim:
		super()

func soltar_onda() -> void:
	if onda == 1:
		_por_trio()
		for c in _trio:
			c.de_paz = false
		return
	chegando([Vector3(6.0, 0, -8.0), Vector3(-21.4, 0, 10.2), Vector3(5.4, 0, -8.8), Vector3(14.6, 0, 10.2)], mini(2 + onda, 8))

func abertura() -> void:
	if sem_fim:
		tela.narrar("Hoje não fecha.", 2.0)
		return
	match marco:
		0:
			_por_trio()
			_calcada()
			tela.onda("Ir até o bar do Tonho")
			tela.narrar("Parei longe e vim a pé.\nQueria ver quem estava na rua antes de entrar.", 3.4)
		1:
			etapa = Etapa.TRIO
			_corpos_do_trio()
			depois(1.5, _chega_a_tamandua)
		2:
			etapa = Etapa.SALAO
			depois(1.0, _cai_a_luz)
		3:
			etapa = Etapa.QUINTAL
			_limpou_o_quintal()
		4:
			etapa = Etapa.SOBRADO
			_janela()

## Marca o ponto de volta e guarda o que ele carrega
func _guardar(n: int) -> void:
	if n > marco:
		marco = n
		no_marco[jogador.quem] = jogador.fechar_mochila()

# ------------------------------------------------------------------ 1. a rua e os tres

## Lourival, Tiao e Quirino: ninguem ali veio brigar
func _por_trio() -> void:
	_trio = [por_capanga(Vector3(6.3, 0, 0.9), -1.2, 1, true, "revolver"), por_capanga(Vector3(2.6, 0, 2.5), 1.5, 0, true, "pistola"), por_capanga(Vector3(-1.6, 0, -2.3), 0.4, 2, true, "revolver")]
	_trio[2].gesto_fixo = "bebe"
	for c in _trio:
		c.vida = 80.0
		c.teimoso = true          # a conversa e a cena mandam na hora deles

func _calcada() -> void:
	travado(Vector3(-32.8, 0, 7.5), 20, 3, Travado.Jeito.EM_PE)
	travado(Vector3(-31.3, 0.36, 6.95), 0, 5, Travado.Jeito.SENTADO)
	travado(Vector3(-28.4, 0, 7.0), -30, 6, Travado.Jeito.EM_PE)
	travado(Vector3(-16.9, 0, 3.2), 200, 2, Travado.Jeito.SENTADO)
	gatilho(Vector3(-32.4, 1, 9.5), Vector3(5, 3, 10), func() -> void:
		conversa([["O rapaz continuava no ponto.\nAlguém tinha amarrado um plástico nele por causa da chuva.", 2.6], ["Caroço. A pessoa usa e trava.\nFica um dia, dois. Tem quem não volta.", 2.8]]))
	usavel(Vector3(-24.0, 1.3, 8.1), "Telefone", func() -> void: tela.narrar("Arrancaram o fone do orelhão.\nO corte no fio era de hoje.", 2.2))
	gatilho(Vector3(-20.4, 1, 12.4), Vector3(3, 3, 12), func() -> void:
		tela.narrar("O homem da Rua 8 também recebeu um telefonema.\nPor causa dele eu vim armado.", 2.6))
	papo([_trio[0], _trio[1], _trio[2]], [
		["QUIRINO: Como é que a gente vai saber que é ele?", 0.9], ["TIÃO: Diz que anda de sobretudo.", 0.7], ["QUIRINO: Com esse calor?", 0.5], ["TIÃO: O Finado falou que ele não tira.", 0.8],
		["QUIRINO: E se ele vier armado?", 0.6], ["TIÃO: Vem. Por isso eu chamei vocês dois.", 1.0], ["LOURIVAL: E se ele não quiser escutar?", 0.7], ["TIÃO: Aí eu mostro o que eu trouxe no bolso.", 0.6],
		["LOURIVAL: Podia ter deixado pra depois do Natal.", 0.5], ["TIÃO: Tem que ser hoje. Larga esse pastel, Lourival.", 1.2]], 14.0)
	gatilho(Vector3(3.75, 1, 5.0), Vector3(4.9, 3, 1.6), _estouro)

## Entrou: tres segundos de cinema e o mal-entendido
func _estouro() -> void:
	if _estourou:
		return
	_estourou = true
	etapa = Etapa.TRIO
	_falando += 1
	var vivos := _trio.filter(func(c: Variant) -> bool: return is_instance_valid(c) and c.estado != Capanga.Estado.MORTO)
	if vivos.size() < 3:
		_acorda_o_trio()
		return
	for c in _trio:
		c.interromper_conversa()
	var tiao := _trio[1]
	var quirino := _trio[0]
	var g: Boneco = jogador.boneco
	var ate: Vector3 = (g.global_position - tiao.global_position).normalized()
	tiao._giro = atan2(ate.x, ate.z)
	var lado := Vector3(ate.z, 0.0, -ate.x)
	var ate_q: Vector3 = (g.global_position - quirino.global_position).normalized()
	quirino._giro = atan2(ate_q.x, ate_q.z)
	tiao.boneco.gesto("fala_animada", 0.2)
	filmar([
		{"de": tiao.global_position + ate * 2.22 + lado * 0.78 + Vector3.UP * 1.51, "ate": tiao.global_position + ate * 0.85 + lado * 0.30 + Vector3.UP * 1.63, "pra": tiao.boneco, "lente": [52, 44], "torce": [0.0, 0.35], "rola": [0, 5], "dur": 1.7, "fala": "TIÃO: Ó ele aí! É o do casaco!", "folga": 0.5},
		{"de": tiao.global_position + ate * 0.90 - lado * 0.48 + Vector3.UP * 1.12, "ate": tiao.global_position + ate * 0.68 - lado * 0.38 + Vector3.UP * 1.18, "pra": tiao.global_position + Vector3(0, 1.22, 0), "lente": [50, 38], "torce": [0.2, 0.5], "dur": 0.75, "tempo": 0.55, "faz": func() -> void: tiao.boneco.gesto("fala_nervosa", 0.15)},
		{"de": g.global_position - ate * 1.5 + lado * 0.56 + Vector3.UP * 1.62, "ate": g.global_position - ate * 0.68 + lado * 0.24 + Vector3.UP * 1.68, "pra": g, "lente": [46, 42], "torce": [0.0, 0.24], "rola": [0, -8], "dur": 1.5, "tempo": 0.5, "fala": "Ele pôs a mão no paletó.", "folga": 1.4},
		{"de": quirino.global_position + ate_q * 1.7 + Vector3(0.2, 1.45, 0), "ate": quirino.global_position + ate_q * 0.86 + Vector3(0, 1.6, 0), "pra": quirino.boneco, "lente": [44, 42], "torce": [0.0, 0.22], "rola": [-6, 6], "dur": 0.8, "fala": "QUIRINO: Ele tá armado, Tião!", "folga": 0.8},
	], _acorda_o_trio)

func _acorda_o_trio() -> void:
	for c: Variant in _trio:
		if is_instance_valid(c) and c.estado != Capanga.Estado.MORTO:
			c.boneco.gesto("")
			c.de_paz = false
			c.acordar(0.35)
	# o primeiro tiro do Quirino e no lustre, de susto
	if is_instance_valid(_lustre) and is_instance_valid(_trio[0]) and _trio[0].estado != Capanga.Estado.MORTO:
		var boca := _trio[0].global_position + Vector3.UP * 1.4
		Som.em("tiro_revolver", boca, 0.0)
		_lustre.estourar(_lustre.global_position, Vector3.UP)
	jogador.folego = 100.0
	jogador._lento_ate = jogador._relogio + 1.6
	depois(1.2, func() -> void: tela.fala("Guto! Não!", 1.4))

## Quem volta do ponto acha os tres no chao
func _corpos_do_trio() -> void:
	for e: Array in [[Vector3(5.9, 0, -0.4), 40, 1], [Vector3(2.4, 0, 3.4), -70, 0], [Vector3(-1.4, 0, -1.6), 160, 2]]:
		travado(e[0], e[1], e[2], Travado.Jeito.CAIDO).remove_from_group("parados")

# ------------------------------------------------------------------ 2. a Tamandua

func onda_limpa() -> void:
	if sem_fim:
		tela.narrar(FALAS[(onda - 1) % FALAS.size()], 2.0)
		depois(4.0, nova_onda)
		return
	match etapa:
		Etapa.RUA, Etapa.TRIO:
			etapa = Etapa.TRIO
			_guardar(1)
			conversa([["Três homens e quatro cafés no balcão.\nO quarto devia ser o meu.", 3.0]], _chega_a_tamandua)
		Etapa.SALAO:
			_guardar(2)
			conversa([["Macacão e crachá da Tamanduá.\nO mesmo bicho da porta da geladeira.", 2.6]], _cai_a_luz)
		Etapa.QUINTAL:
			_limpou_o_quintal()
		Etapa.SOBRADO:
			_guardar(4)
			_janela()
		Etapa.FUGA:
			etapa = Etapa.CARRO
			_ate_o_carro()

func _chega_a_tamandua() -> void:
	if etapa != Etapa.TRIO:
		return
	etapa = Etapa.SALAO
	tela.onda("Segurar o bar")
	Som.em("porta", Vector3(-8, 1.5, 10), 2.0, 0.7)
	conversa([["VOZ NA RUA: Cadê o Finado?", 0.8], ["VOZ NA RUA: Sumiu! Tem um de casaco!", 0.8], ["VOZ NA RUA: É a visita! Pega a visita também!", 1.0]])
	armas_da_turma = ["pistola", "pistola", "revolver"]
	chegando([Vector3(-20.4, 0, 11.6), Vector3(12.2, 0, 11.0), Vector3(-28.2, 0, 9.8), Vector3(11.0, 0, 14.2), Vector3(-16.55, 0, 5.6), Vector3(-42.4, 0, 9.7)], 6, TAMANDUA)

# ------------------------------------------------------------------ 3. no escuro

func _cai_a_luz() -> void:
	if etapa != Etapa.SALAO:
		return
	etapa = Etapa.ESCURO
	Som.em("porta", Vector3(-6, 2, -10), 3.0, 0.5)
	apagao(true, _neon, 0.10)
	tela.onda("Religar a luz")
	conversa([["Cortaram a luz. Sobrou o letreiro,\nque é puxado do poste da rua.", 2.6], ["TONHO: O quadro é lá no quintal. Levaram o fusível.", 1.4], ["TONHO: Tira o da geladeira. É emprestada mesmo.", 1.2], ["GUTO: Quem é essa gente, Tonho?", 0.7], ["TONHO: Primeiro a luz. Depois eu te conto.", 1.4]])
	# quatro deles ja esperam no quintal, quietos. So o relampago mostra
	# cada um num canto, virado pra porta: e emboscada, nao fila. No breu so enxergam de perto
	for e: Array in [[Vector3(-4.2, 0, -17.6), 0.4, "pistola"], [Vector3(-15.0, 0, -17.8), 0.9, "revolver"], [Vector3(-8.8, 0, -18.2), 0.6, "revolver"], [Vector3(-14.8, 0, -12.6), 1.6, "pistola"]]:
		var c := por_capanga(_no_piso(e[0]), e[1], TAMANDUA[_no_escuro.size() % 4], true, e[2])
		c.vista = 4.6
		c.ouvido = 2.6
		c.gesto_fixo = ["agachado", "espera1", "agachado", "espera2"][_no_escuro.size()]
		_no_escuro.append(c)
	var quadro := usavel(Vector3(-12.2, 1.4, -10.5), "Quadro de luz", Callable(), 1.6, true)
	quadro["faz"] = func() -> void:
		if not _tem_fusivel:
			tela.narrar("Sem fusível. O da geladeira servia.", 2.0)
			return
		quadro["ligado"] = false
		_volta_a_luz()
	usavel(Vector3(7.2, 1.0, -4.2), "Tirar o fusível da geladeira", func() -> void:
		_tem_fusivel = true
		Som.em("vazio", Vector3(7.2, 1, -4.2), 0.0, 0.6)
		tela.onda("Levar o fusível até o quintal")
		tela.narrar("A geladeira parou de tremer.\nEu nunca tinha ouvido aquele bar quieto.", 3.0), 1.7)

## A luz volta com quatro homens no meio dela, tao assustados quanto ele
func _volta_a_luz() -> void:
	Som.tocar("ferrolho", 0.0, 0.7)
	apagao(false)
	etapa = Etapa.QUINTAL
	jogador.folego = 100.0
	Tempo.congelar(0.12)
	jogador._lento_ate = jogador._relogio + 3.4
	jogador._som_lento()
	var vivos := false
	for c: Variant in _no_escuro:
		if is_instance_valid(c) and c.estado != Capanga.Estado.MORTO:
			vivos = true
			c.gesto_fixo = ""
			c.boneco.gesto("")
			c.de_paz = false
			c.vista = 17.0
			c.acordar(randf_range(0.05, 0.35))
	tela.fala("Uai.", 1.0)
	if vivos:
		chegando([Vector3(5.8, 0, -8.0), Vector3(7.0, 0, -7.2)], 2, TAMANDUA)
	else:
		_limpou_o_quintal()

# ------------------------------------------------------------------ 4. quintal e sobrado

func _limpou_o_quintal() -> void:
	etapa = Etapa.SOBRADO
	_guardar(3)
	if _tonho and is_instance_valid(_tonho) and not _tonho.morto:
		_tonho.plantar(Vector3(1.0, 0, -11.9), 160)
		_tonho.boneco.gesto("fala_nervosa")
	tela.onda("Sair pelo sobrado do Tonho")
	gatilho(Vector3(-0.6, 1, -12.4), Vector3(5.4, 3, 4.2), func() -> void:
		conversa([["TONHO: Cê tá furado?", 0.6], ["GUTO: O casaco tá.", 0.8], ["TONHO: Guto, aqueles três ali...", 0.8], ["GUTO: Cê conhecia?", 0.7], ["TONHO: Não. Vieram cobrar a mesa.", 0.9], ["GUTO: E pediram quatro cafés?", 0.8], ["TONHO: Sobe e sai pela janela. Vai logo.\nO delegado que vem aí não é de ajudar a gente.", 2.0],
			["No bolso do paletó do primeiro tinha um lacre de chumbo.\n4471. O último que eu fechei pro Cido.", 3.6], ["E um canhoto de carga: ESTAÇÃO, ARMAZÉM 2.", 2.6]]))
	var a := por_capanga(Vector3(-11.6, PISO_CIMA, -3.0), 2.4, 10, true, "pistola")
	var b := por_capanga(Vector3(-9.6, PISO_CIMA, -0.6), -2.0, 12, true, "revolver")
	var c := por_capanga(Vector3(-10.4, PISO_CIMA, 3.6), 0.4, 11, false, "pistola")
	c.gesto_fixo = "anota"
	a.gesto_fixo = "coca"
	papo([a, b], [["CRACHÁ: Procura direito. O homem dormiu aqui três noites.", 0.9], ["BONÉ: Procurar o quê?", 0.6], ["CRACHÁ: Papel. Mala. Qualquer trem do Finado.", 0.9], ["BONÉ: Aqui só tem roupa de mulher. Tudo dobrado.", 0.7], ["CRACHÁ: É da falecida. Nisso aí cê não mexe.", 1.4]], 9.0)
	gatilho(Vector3(-11.1, PISO_CIMA + 1, -7.0), Vector3(5.0, 2.6, 2.2), func() -> void:
		for k: Variant in [a, b]:
			if is_instance_valid(k):
				k.de_paz = false)

## Chegou na janela da frente: o caminhao fechou a rua
func _janela() -> void:
	tela.onda("Achar a saída")
	usavel(Vector3(-9.75, PISO_CIMA + 1.0, 5.6), "Olhar a rua", func() -> void:
		etapa = Etapa.FUGA
		_chega_o_caminhao()
		var homens := doutor(Vector3(-30.4, 0.0, 11.4), 78.0, true)
		luz(Vector3(-28.9, 1.9, 12.6), Color("d8dfe8"), 1.1, 3.2, false).light_cull_mask = SO_GENTE
		filmar([
			{"de": Vector3(-9.7, PISO_CIMA + 1.32, 6.42), "ate": Vector3(-9.72, PISO_CIMA + 1.25, 7.0), "pra": Vector3(-19.4, 1.0, 11.6), "lente": [62, 40], "torce": [0.0, 0.2], "dur": 3.0, "fala": "O caminhão da Tamanduá fechou a rua.\nNinguém faz entrega às três e meia da manhã.", "folga": 1.4},
			{"de": Vector3(-16.0, 1.0, 14.8), "ate": Vector3(-15.4, 1.2, 14.2), "pra": Vector3(-9.75, 4.5, 6.2), "lente": [54, 38], "dur": 1.7, "rola": [4, 0]},
			{"de": Vector3(-25.6, 1.15, 12.7), "ate": Vector3(-26.6, 1.3, 12.5), "pra": homens[0], "lente": [40, 26], "dur": 4.2, "fala": "Na esquina tinha um homem debaixo de um guarda-chuva.\nNão era de lá.", "folga": 1.4, "faz": func() -> void:
				depois(2.0, sorrir.bind(homens[0]))},
		], func() -> void:
			for h in homens:
				h.queue_free()
			tela.onda("Chegar no carro")
			usavel(Vector3(-9.75, PISO_CIMA + 1.0, 5.6), "Pular a janela", _pular, 1.7)), 1.7)

func _pular() -> void:
	jogador.folego = 100.0
	# passa pelo vao, sai virado pra rua e so volta ao tempo normal quando encosta no chao
	jogador.saltar(Vector3(-9.8, PISO_CIMA + 0.62, 6.1), Vector3(-10.1, PISO_CIMA + 0.72, 7.25), Vector3(-3.3, 3.3, 1.7), 1.35)
	get_tree().call_group("capangas", "acordar", 0.45)
	depois(0.6, func() -> void: tela.fala("Lá em cima! Na janela!", 1.4))
	depois(5.0, func() -> void:
		if etapa == Etapa.FUGA:
			chegando([Vector3(12.0, 0, 11.6), Vector3(10.0, 0, 14.2), Vector3(-42.4, 0, 9.5)], 3, TAMANDUA))

func _chega_o_caminhao() -> void:
	_caminhao = Node3D.new()
	_caminhao.position = Vector3(-21.0, 0, 13.55)
	_caminhao.rotation_degrees.y = 7
	add_child(_caminhao)
	Cenario.por_peca(_caminhao, "caminhao_t", Transform3D.IDENTITY, "pecas")
	var s := StaticBody3D.new()
	s.add_to_group("chao_nav")
	_caminhao.add_child(s)
	Obra.colisor(s, Vector3(7.2, 3.5, 2.45), Vector3(-3.7, 1.75, 0))
	Obra.colisor(s, Vector3(2.0, 2.8, 2.3), Vector3(1.25, 1.4, 0))
	_regiao.bake_navigation_mesh(true)      # os que vem depois tem que dar a volta nele
	holofote(_caminhao.transform * Vector3(2.4, 1.15, 0), Vector3.ZERO, Color("ffe2b0"), 9.0, 16.0, 38.0, 2.0).basis = Basis.looking_at(_caminhao.basis.x + Vector3.DOWN * 0.08)
	var i := 0
	for e: Array in [[Vector3(-17.2, 0, 10.2), 0.6, "pistola"], [Vector3(-16.0, 0, 14.6), 1.4, "revolver"], [Vector3(-22.0, 0, 9.4), 1.2, "pistola"], [Vector3(-30.0, 0, 9.2), 0.8, "revolver"], [Vector3(-23.6, 0, 15.45), 1.8, "pistola"]]:
		var c := por_capanga(e[0], e[1], TAMANDUA[i % 4], true, e[2])
		c.gesto_fixo = ["telefone", "", "fala1", "ouve", ""][i]
		i += 1

func _ate_o_carro() -> void:
	tela.onda("Chegar no carro")
	tela.narrar("A Estação fica a oito quadras.\nSe a carga saía de madrugada, ainda estava lá.", 3.0)
	var farol := halo_no(Vector3(-40.4, 0.75, 15.5), Color(1.0, 0.85, 0.6, 0.5))
	gatilho(Vector3(-40.0, 1, 13.6), Vector3(6.4, 3, 5.4), func() -> void:
		farol.queue_free()
		ir_para_fase("quadrinho:lacre"))

# ------------------------------------------------------------------ papel, retrato e o que ele pensa

func _papeis() -> void:
	gatilho(Vector3(1.9, 1, -8.4), Vector3(3.0, 3, 3.8), func() -> void:
		tela.narrar("Torneira aberta, navalha na pia, janela escancarada.\nAlguém saiu no meio da barba.", 3.2))
	usavel(Vector3(-2.9, 1.2, -3.9), "Telefone", func() -> void: tela.narrar("Mudo. O fio saía pela parede e ia pros fundos.", 2.6))
	usavel(Vector3(-0.2, 1.1, -3.5), "Tomar o café", func() -> void:
		jogador.vida = minf(100.0, jogador.vida + 30.0)
		Som.tocar("cafe", -4.0)
		tela.narrar("Doce demais.\nO Tonho sabe que eu tomo puro.", 2.8), 1.2)
	bilhete(Vector3(-13.8, PISO_CIMA + 0.5, 1.2), "ENVELOPE PARDO", "Conforme combinado.\nNome novo, foto velha.\nQueima este bilhete.\n\nSem compromisso.\nW.", -12, func() -> void:
		conversa([["Era papel de despachante. O envelope estava vazio.", 2.6]]))
	bilhete(Vector3(-16.4, 0.03, 2.6), "TAMANDUÁ BEBIDAS E FRIO", "Ficar de escuta no fio.\nQuando o Tonho chamar a visita do Finado, corta.\nEsperar a visita chegar. Aí entra e traz os dois.\n\nNo velho não mexe. Ele ainda tem que assinar a casa.", 30, func() -> void:
		tela.narrar("Corte de alicate, sem rebarba.\nEscutaram a minha conversa inteira antes.", 2.6))
	usavel(Vector3(-11.6, PISO_CIMA + 0.5, -2.0), "Caderno do fiado", func() -> void:
		tela.narrar("A conta do meu irmão estava aberta fazia seis anos.\nNunca perguntei ao Tonho por quê.", 3.6), 1.5)
	usavel(Vector3(-15.1, PISO_CIMA + 1.6, -2.2), "Retrato", func() -> void:
		tela.narrar("Dona Lázara morreu em 91.\nO Tonho ainda põe o prato dela.", 3.2), 1.6)

func halo_no(p: Vector3, cor: Color) -> Node3D:
	var n := Node3D.new()
	n.position = p
	add_child(n)
	for z: float in [-0.55, 0.55]:
		var o := OmniLight3D.new()
		o.position = Vector3(-2.4, 0, z)
		o.light_color = cor
		o.light_energy = 2.2
		o.omni_range = 5.0
		n.add_child(o)
	return n

# ------------------------------------------------------------------ chao e colisao

func _chao() -> void:
	var piso := Obra.chao("caquinho", 2.6, Color("776e62"), 0.0, 0.34)
	Obra.bloco(self, Vector3(16.6, 0.4, 12.6), piso, Vector3(0, -0.2, 0), 8.0, Espelho.CAMADA_CHAO)
	Obra.bloco(self, Vector3(3.6, 0.4, 4.4), piso, Vector3(5.9, -0.2, -8.4), 8.0, Espelho.CAMADA_CHAO)
	Obra.bloco(self, Vector3(3.6, 0.38, 4.2), piso, Vector3(2.4, -0.2, -8.4), 8.0)
	var asf := Obra.chao("asfalto", 3.0, Color(0.7, 0.72, 0.78), 1.0, 0.95, 0.9)
	var calc := Obra.chao("concreto", 2.2, Color("77787c"), 0.75, 0.6, 0.8)
	Obra.bloco(self, Vector3(67.4, 0.4, 8.4), asf, Vector3(-15.7, -0.2, 12.8), 12.0, Espelho.CAMADA_CHAO)
	Obra.bloco(self, Vector3(67.4, 0.4, 2.3), calc, Vector3(-15.7, -0.195, 7.45), 12.0, Espelho.CAMADA_CHAO)
	Obra.bloco(self, Vector3(67.4, 0.4, 1.8), calc, Vector3(-15.7, -0.195, 17.9), 12.0, Espelho.CAMADA_CHAO)      # a calcada do outro lado
	Obra.bloco(self, Vector3(2.4, 0.4, 11.0), calc, Vector3(-16.55, -0.2, 0.85), 8.0, Espelho.CAMADA_CHAO)
	Obra.bloco(self, Vector3(23.8, 0.4, 9.6), calc, Vector3(-3.65, -0.2, -15.35), 8.0, Espelho.CAMADA_CHAO)

## Colisao e luz do que foi modelado depois: rua a oeste, beco, quintal, banheiro, sobrado
func _do_quarteirao() -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(Cenario.PASTA + "bar.json"))
	# Esta fase monta tudo na mao e nao passa pelo carregar(): sem estas tres linhas ela fica sem o mapa de luz,
	# sem o que tapa atras das paredes e sem a cerca que segura a camera.
	_tem_sonda = Cenario.ligar_luz("bar", d)
	Cenario.tapar(self, "bar")
	Cenario.cercar(self, "bar")
	for q: Array in d["solidos"]:
		solido(Vector3(q[3], q[4], q[5]), Vector3(q[0], q[1], q[2]), q[6])
	for c: Array in d["cilindros"]:
		solido_redondo(c[3], c[4], Vector3(c[0], c[1] - c[4] * 0.5, c[2]))
	for l: Dictionary in d["luzes"]:
		if l.has("q"):
			_luz_anotada(l)
	for p: Array in _mapa["lampadas"]:
		halo(Vector3(p[0], p[1], p[2]), Vector2(0.5, 0.5), Color(1.0, 0.75, 0.4, 0.22))
	# rampa debaixo dos degraus
	var e: Array = _mapa["escada"]
	var a := Vector3(e[0] + 0.12, 0.02, e[2])
	var b := Vector3(e[1], e[4] + 0.02, e[2])
	var s := StaticBody3D.new()
	s.add_to_group("chao_nav")
	add_child(s)
	s.look_at_from_position((a + b) * 0.5, b, Vector3.UP)
	Obra.colisor(s, Vector3(e[3], 0.24, a.distance_to(b) + 0.1), Vector3(0, -0.12, 0))

func _solidos() -> void:
	# casca
	solido(Vector3(0.3, ALT, 12.6), Vector3(-8.15, ALT * 0.5, 0))
	solido(Vector3(0.3, ALT, 12.6), Vector3(8.15, ALT * 0.5, 0))
	solido(Vector3(13.0, ALT, 0.3), Vector3(-1.5, ALT * 0.5, -6.15))
	solido(Vector3(1.2, ALT, 0.3), Vector3(7.4, ALT * 0.5, -6.15))
	solido(Vector3(1.8, 1.2, 0.3), Vector3(5.9, 2.9, -6.15))
	solido(Vector3(16.6, 0.2, 12.6), Vector3(0, ALT + 0.1, 0))
	solido(Vector3(1.7, 2.7, 0.3), Vector3(-7.45, 1.35, 6.15))
	solido(Vector3(3.1, 2.7, 0.3), Vector3(-0.25, 1.35, 6.15))
	solido(Vector3(2.1, 2.7, 0.3), Vector3(7.25, 1.35, 6.15))
	solido(Vector3(16.6, 3.5, 0.4), Vector3(0, 4.45, 6.2))
	solido(Vector3(4.9, 0.46, 0.4), Vector3(-4.2, 0.23, 6.15))
	solido(Vector3(15.2, 0.3, 1.7), Vector3(0, 3.18, 7.15))
	# corredor
	solido(Vector3(0.3, 2.7, 4.2), Vector3(7.6, 1.35, -8.4))
	solido(Vector3(3.6, 0.2, 4.4), Vector3(5.9, 2.7, -8.4))
	# dentro
	solido_redondo(0.34, ALT, Vector3(-2.4, 0, 1.9))
	solido_redondo(0.34, ALT, Vector3(1.9, 0, -0.9))
	solido(Vector3(8.5, 1.08, 0.72), Vector3(-2.7, 0.54, -3.7))
	solido(Vector3(8.7, 1.05, 0.6), Vector3(-2.7, 0.52, -5.7))
	solido(Vector3(0.96, 2.05, 0.8), Vector3(3.0, 1.03, -5.55))
	solido(Vector3(0.68, 0.93, 1.52), Vector3(7.55, 0.46, -4.2))
	solido(Vector3(0.85, 0.6, 0.45), Vector3(7.2, 0.3, -5.4))
	solido(Vector3(1.56, 0.92, 2.76), Vector3(4.5, 0.46, 2.2))
	solido(Vector3(0.94, 1.9, 0.7), Vector3(7.45, 0.95, 4.9))
	solido(Vector3(0.56, 1.48, 0.86), Vector3(-7.52, 0.74, 1.15))
	solido_redondo(0.19, 0.6, Vector3(-7.5, 0, -5.4))
	for e: Array in [[-7.4, 4.9, 3], [-7.4, 4.42, 2], [3.92, -5.55, 4], [7.05, -9.95, 3], [1.6, 7.0, 2], [-6.95, 3.95, 1]]:
		solido(Vector3(0.52, 0.302 * e[2], 0.42), Vector3(e[0], 0.151 * e[2], e[1]))
	# rua
	solido(Vector3(5.6, 6.2, 0.4), Vector3(11.1, 3.1, 6.15))
	solido(Vector3(7.2, 3.2, 16.2), Vector3(-11.85, 1.6, -1.95))
	for l: float in [1.0]:
		solido(Vector3(0.36, 4.6, 2.8), Vector3(l * 13.2, 2.3, 7.7))
		solido(Vector3(0.36, 4.6, 7.4), Vector3(l * 13.2, 2.3, 15.1))
		solido(Vector3(0.36, 4.6, 5.2), Vector3(l * 16.4, 2.3, 10.8))
		solido(Vector3(3.4, 4.6, 0.36), Vector3(l * 14.8, 2.3, 8.4))
		solido(Vector3(3.4, 4.6, 0.36), Vector3(l * 14.8, 2.3, 13.4))
	solido(Vector3(29.8, 3.9, 0.5), Vector3(-0.7, 1.95, 18.88))
	solido_redondo(0.18, 6.0, Vector3(-6.4, 0, 8.3))
	solido_redondo(0.2, 4.0, Vector3(-16.9, 0, 8.1))
	solido(Vector3(4.3, 0.95, 1.68), Vector3(-9.4, 0.48, 15.65), 2.0)
	solido(Vector3(1.9, 0.5, 1.3), Vector3(-9.6, 1.15, 15.65), 2.0)
	solido(Vector3(4.3, 0.95, 1.68), Vector3(4.6, 0.48, 15.75))
	solido(Vector3(1.9, 0.5, 1.3), Vector3(4.8, 1.15, 15.75))
	solido(Vector3(3.6, 1.3, 1.56), Vector3(9.6, 0.65, 15.9))
	solido(Vector3(0.82, 2.1, 0.45), Vector3(8.2, 1.05, 8.24))
	solido(Vector3(1.2, 0.9, 0.7), Vector3(12.1, 0.45, 16.2))
	solido(Vector3(0.9, 0.5, 0.9), Vector3(-7.25, 0.25, 7.25))

# ------------------------------------------------------------------ o que quebra e o que tomba

func _vidros() -> void:
	for i in 2:
		var v := Quebravel.new()
		v.collision_layer = 1 << 7
		v.cor = Color(0.65, 0.8, 0.85)
		v.cacos = 9
		var tam := Vector3(2.34, 2.22, 0.03)
		v.area = tam
		v.position = Vector3(-5.38 + i * 2.36, 1.58, 6.15)
		add_child(v)
		Obra.colisor(v, tam, Vector3.ZERO)
		Obra.caixa(v, tam, Obra.vidro(Color(0.5, 0.58, 0.6, 0.12)), Vector3.ZERO, Vector3.ZERO, false)
		Obra.texto(v, ["Salgados\ne caldos", "Sinuca\ne cerveja"][i], 0.36, Color("cbb98c"), Vector3(0, -0.18, 0.03), Vector3.ZERO, "letrista")
	var e := Quebravel.new()
	e.cor = Color(0.8, 0.8, 0.75)
	e.cacos = 4
	e.area = Vector3(1.1, 0.4, 0.4)
	e.position = Vector3(-5.0, 1.082, -3.7)
	add_child(e)
	Obra.colisor(e, Vector3(1.17, 0.46, 0.46), Vector3(0, 0.27, 0))
	Cenario.por_peca(e, "estufa_vidro")
	var no := Node3D.new()
	no.position = e.position
	add_child(no)
	Cenario.por_peca(no, "estufa")
	e.luz = luz(e.position + Vector3(0, 0.42, 0.1), Color("ffb04a"), 1.2, 2.6, false)

	var g := Garrafas.new()
	add_child(g)
	for n: Array in [[-6.95, -4.55], [-4.35, -1.95], [-1.75, 0.05]]:
		for y: float in [1.345, 1.965, 2.585]:
			var a: float = n[0] + (0.2 if y < 2.5 else 0.42)
			var b: float = n[1] - (0.2 if y < 2.5 else 0.42)
			var x := a
			while x < b:
				if randf() > 0.1 and not (y > 2.5 and x < -5.5):
					var t: String = ["cachaca", "cerveja", "conhaque", "bojuda", "cachaca", "garrafao"].pick_random()
					g.por(t, Vector3(x, y, -5.79 + randf_range(-0.05, 0.05)))
				x += randf_range(0.118, 0.162) if randf() < 0.76 else randf_range(0.25, 0.37)
	for p: Vector3 in [Vector3(-6.0, 1.082, -3.62), Vector3(-3.0, 1.082, -3.5), Vector3(-1.5, 1.082, -3.75), Vector3(0.75, 1.082, -3.8), Vector3(-3.15, 1.082, -3.62)]:
		g.por("cerveja", p)
	g.fechar()

func _mesa(pos: Vector3, giro: float, cor: String) -> void:
	var m := movel(pos + Vector3.UP * 0.02, giro, 9.0)
	Cenario.por_peca(m, "mesa_" + cor)
	DetalhesBar.mesa(m, pos.x)
	Obra.colisor(m, Vector3(0.72, 0.04, 0.72), Vector3(0, 0.72, 0))
	Obra.colisor(m, Vector3(0.62, 0.68, 0.5), Vector3(0, 0.35, 0))

func _cadeira(pos: Vector3, giro: float, cor: String) -> void:
	por_objeto("cadeira_plastico", pos, Vector3(0, giro, 0), Objeto.Modo.SOLTO, Color("f0b429") if cor == "a" else Color("d8433a"))

func _moveis() -> void:
	por_objeto("carro_capa", Vector3(-34.4, 0, 9.75), Vector3(0, 91, 0))
	for m: Array in [[Vector3(-5.4, 0, 2.9), 12.0, "a"], [Vector3(-5.2, 0, -0.6), -8.0, "v"], [Vector3(-0.6, 0, 3.6), 30.0, "a"], [Vector3(-3.6, 0, 7.5), 5.0, "v"]]:
		_mesa(m[0], m[1], m[2])
		for i in 3:
			var a: float = m[1] + i * 90.0 + randf_range(-14, 14)
			var d := Vector3(sin(deg_to_rad(a)), 0, cos(deg_to_rad(a)))
			_cadeira(m[0] + d * randf_range(0.84, 0.98), a + 180.0, m[2])
	for i in 4:
		por_objeto("banco_alto", Vector3(-3.6 + i * 1.35, 0, -2.85), Vector3(0, i * 37.0, 0))

# ------------------------------------------------------------------ luz

func _luzes() -> void:
	fluorescente(Vector3(-4.2, ALT - 0.335, 0.6), Color("b4e1dc"), 3.3, 7.6)
	fluorescente(Vector3(0.2, ALT - 0.335, -2.2), Color("ffe4b2"), 4.0, 7.0, 0.25)
	# ventilador logo embaixo da luz: a sombra das pas roda pelo bar
	var v := Node3D.new()
	v.position = Vector3(-4.2, ALT - 0.78, 0.6)
	v.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(v)
	Cenario.por_peca(v, "ventilador")
	_ventiladores.append(v)
	# lustre da sinuca
	var lamp := Quebravel.new()
	_lustre = lamp
	lamp.cor = Color(1, 0.9, 0.7)
	lamp.position = Vector3(4.5, 1.99, 2.2)
	add_child(lamp)
	Obra.colisor(lamp, Vector3(0.4, 0.2, 0.4), Vector3(0, 0.08, 0))
	var bulbo := SphereMesh.new()
	bulbo.radius = 0.05
	bulbo.height = 0.1
	Obra.malha(lamp, bulbo, Obra.liso(Color("ffdca0"), 0.4, 0.0, 9.0), Vector3.ZERO, Vector3.ZERO, false)
	lamp.luz = holofote(Vector3(4.5, 1.97, 2.2), Vector3(-90, 0, 0), Color("ffcc87"), 6.3, 5.0, 53.0)
	# letreiro e poste
	var neon := luz(Vector3(0.1, 4.3, 7.9), Color("ff1d26"), 1.75, 5.8, false, true)
	neon.light_volumetric_fog_energy = 1.5
	piscar(neon, 0.02)
	_neon.append(neon)
	halo(Vector3(0.1, 4.45, 7.05), Vector2(8.6, 3.4), Color(1.0, 0.1, 0.14, 0.045 if Grafico.forte else 0.18))
	halo(Vector3(-6.4, 5.6, 9.95), Vector2(1.8, 1.8), Color(1.0, 0.7, 0.4, 0.35))
	holofote(Vector3(-6.4, 5.5, 9.95), Vector3(-82, 200, 0), Color("efbc7d"), 10.0, 11.0, 47.0, 0.65)
	luz(Vector3(5.9, 2.3, -8.4), Color("ffb060"), 1.6, 4.5, false)
	# luz de apoio, so pra gente nao virar silhueta preta
	luz(Vector3(3.6, 2.7, 7.2), Color("ffd9a0"), 1.5, 5.0)
	luz(Vector3(3.7, 2.04, 3.68), Color("f7d1a8"), 1.28, 3.45)
	luz(Vector3(1.3, 2.15, 3.6), Color("ffcb93"), 2.9, 5.2)
	luz(Vector3(2.2, 2.9, 12.8), Color("b7c8e4"), 3.8, 7.9)
	luz(Vector3(-4.2, 2.7, 7.2), Color("ffd9a0"), 1.0, 5.0)
	luz(Vector3(5.6, 2.9, -2.6), Color("d5dcd0"), 1.1, 6.5)
	# A vitrine e a marquise recortam o caminho ate o Tonho.
	luz(Vector3(3.85, 2.55, 6.85), Color("ffcf86"), 1.65, 4.2, false)
	luz(Vector3(-3.9, 2.48, 6.82), Color("f3c790"), 0.96, 3.55, false)
	luz(Vector3(-3.8, 2.03, -5.27), Color("ffb66e"), 0.70, 2.7, false)
	luz(Vector3(-1.3, 2.4, -2.8), Color("fbd8a0"), 1.15, 4.25)
	luz(Vector3(9.5, 3.4, 11.0), Color("8fa6cc"), 1.4, 8.0)

func _samambaias() -> void:
	var folha := Obra.recorte("samambaia", 1.0)
	folha.backlight_enabled = true
	folha.backlight = Color(0.12, 0.2, 0.05)
	for p: Vector3 in [Vector3(-6.9, 2.75, 5.2), Vector3(0.2, 2.75, 5.3), Vector3(7.1, 2.7, -0.7)]:
		var vaso := Node3D.new()
		vaso.position = p
		add_child(vaso)
		Obra.tubo(vaso, 0.11, 0.17, Obra.liso(Color("7b3a22"), 0.8), Vector3.ZERO, Vector3.ZERO, 0.15)
		Obra.tubo(vaso, 0.004, 0.72, Obra.liso(Color("222222"), 0.8), Vector3(0, 0.42, 0), Vector3.ZERO, -1.0, 4)
		for i in 15:
			var braco := Node3D.new()
			braco.rotation_degrees = Vector3(0, i * 24.0 * 2.4, 0)
			vaso.add_child(braco)
			_fronde(braco, folha, randf_range(0.5, 0.72), randf_range(0.2, 1.0))

## Uma folha de samambaia que sobe e cai, em cinco dobras
func _fronde(pai: Node3D, mat: Material, tam: float, sobe: float) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 5
	var pts := []
	for i in n + 1:
		var u := i / float(n)
		pts.append(Vector3(0, 0.08 + sobe * 0.35 * sin(u * 2.0) * tam - u * u * 0.75 * tam, u * tam))
	for i in n:
		var a: Vector3 = pts[i]
		var b: Vector3 = pts[i + 1]
		var nn := (b - a).cross(Vector3.RIGHT).normalized()
		var u0 := i / float(n)
		var u1 := (i + 1) / float(n)
		var w := Vector3(tam * 0.24, 0, 0)
		var v := [[a - w, Vector2(0, u0)], [a + w, Vector2(1, u0)], [b + w, Vector2(1, u1)], [b - w, Vector2(0, u1)]]
		for k: int in [0, 1, 2, 0, 2, 3]:
			st.set_normal(nn)
			st.set_uv(v[k][1])
			st.add_vertex(v[k][0])
	Obra.malha(pai, st.commit(), mat, Vector3.ZERO)
