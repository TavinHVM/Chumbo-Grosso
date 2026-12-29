class_name Menu
extends Control
## Menu inicial, pausa, opcoes, controles e fim de rodada.

signal jogar
signal continuar
signal voltar_ao_jogo
signal outra_rodada
signal ao_inicio
signal fase(cena: String, sem_fim: bool)

var _paginas := {}
var _atual := ""
var _tras := "inicio"
var _logo: TextureRect
var _resumo: Label
var _titulo_fim: Label
var _sombra: TextureRect
var _veu: ColorRect          ## escurece o fundo quando a pagina tem muita coisa pra ler

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_veu = ColorRect.new()
	_veu.color = Color(0, 0, 0, 0.55)
	_veu.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_veu.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_veu)
	_sombra = TextureRect.new()
	var g := Gradient.new()
	g.colors = PackedColorArray([Color(0, 0, 0, 0.9), Color(0, 0, 0, 0.62), Color(0, 0, 0, 0.0)])
	g.offsets = PackedFloat32Array([0.0, 0.34, 0.72])
	var gt := GradientTexture2D.new()
	gt.gradient = g
	gt.width = 512
	gt.height = 4
	_sombra.texture = gt
	_sombra.stretch_mode = TextureRect.STRETCH_SCALE
	_sombra.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_sombra.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_sombra)
	_sombra.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_inicio()
	_fases()
	_pausa()
	_opcoes()
	_controles()
	_fim()
	_creditos()
	var rod := Estilo.rotulo("Goiânia, dezembro de 1994. Lugares inspirados na cidade, história inventada. Feito com IA.", 15, Color(Estilo.PAPEL, 0.42))
	add_child(rod)
	rod.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	rod.offset_left = 92
	rod.offset_top = -52

func _pagina(nome: String, com_logo := false) -> VBoxContainer:
	var v := VBoxContainer.new()
	add_child(v)
	v.set_anchors_and_offsets_preset(Control.PRESET_LEFT_WIDE)
	v.offset_left = 86
	v.offset_right = 960
	v.offset_top = 40
	v.offset_bottom = -70
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override("separation", 6)
	v.hide()
	_paginas[nome] = v
	if com_logo:
		var l := TextureRect.new()
		l.texture = load("res://assets/interface/titulo.png")
		l.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		l.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		l.custom_minimum_size = Vector2(520, 312)
		l.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		v.add_child(l)
		v.add_child(_espaco(18))
	return v

func _espaco(h: float) -> Control:
	var c := Control.new()
	c.custom_minimum_size.y = h
	return c

func _item(v: Container, t: String, faz: Callable, tam := 32) -> Button:
	var b := Button.new()
	b.text = t
	b.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	Estilo.botao(b, tam)
	b.pressed.connect(faz)
	v.add_child(b)
	return b

func _cabeca(v: Container, t: String) -> void:
	var l := Estilo.rotulo(t, 74, Estilo.PAPEL, Estilo.TITULO)
	v.add_child(l)
	v.add_child(_espaco(10))

func _inicio() -> void:
	var v := _pagina("inicio", true)
	var guardada := Fase.partida()
	if not guardada.is_empty():
		_item(v, "Continuar (%d. %s)" % [guardada["numero"], guardada["nome"]], func() -> void: continuar.emit())
	_item(v, "Jogar" if guardada.is_empty() else "Começar do zero", func() -> void: jogar.emit())
	_item(v, "Escolher fase", func() -> void: _ir_com_volta("fases", "inicio"))
	_item(v, "Opções", func() -> void: _ir_com_volta("opcoes", "inicio"))
	_item(v, "Controles", func() -> void: _ir_com_volta("controles", "inicio"))
	_item(v, "Créditos", func() -> void: _ir_com_volta("creditos", "inicio"))
	if not OS.has_feature("web"):
		_item(v, "Sair", func() -> void: Ajustes.fechar())

func _fases() -> void:
	var v := _pagina("fases")
	_cabeca(v, "FASES")
	for i in Fase.FASES.size():
		var f: Array = Fase.FASES[i]
		if ResourceLoader.exists(f[1]):
			_item(v, "%d. %s" % [i + 1, f[0]], func() -> void: fase.emit(f[1], false))
	v.add_child(_espaco(14))
	_item(v, "Bar sem fim", func() -> void: fase.emit("res://cenas/boteco.tscn", true))
	v.add_child(_espaco(18))
	_item(v, "Voltar", func() -> void: ir(_tras))

func _pausa() -> void:
	var v := _pagina("pausa")
	_cabeca(v, "PAUSADO")
	_item(v, "Voltar pro tiroteio", func() -> void: voltar_ao_jogo.emit())
	_item(v, "Opções", func() -> void: _ir_com_volta("opcoes", "pausa"))
	_item(v, "Controles", func() -> void: _ir_com_volta("controles", "pausa"))
	_item(v, "Recomeçar a fase", func() -> void:
		Fase.marco = 0
		outra_rodada.emit())
	_item(v, "Menu inicial", func() -> void: ao_inicio.emit())
	if not OS.has_feature("web"):
		_item(v, "Sair do jogo", func() -> void: Ajustes.fechar())

func _opcoes() -> void:
	var v := _pagina("opcoes")
	_cabeca(v, "OPÇÕES")
	for p: Array in [["Jogo", "op_jogo"], ["Mira", "op_mira"], ["Imagem", "op_imagem"], ["Som", "op_som"]]:
		_item(v, p[0], func() -> void: ir(p[1]))
	v.add_child(_espaco(14))
	_item(v, "Voltar", func() -> void: ir(_tras))

	v = _pagina("op_jogo")
	_cabeca(v, "JOGO")
	_escolha(v, "Dificuldade", "dificuldade", Ajustes.NOMES_DUREZA)
	_regua(v, "Sensibilidade do mouse", "sensibilidade", 0.1, 5.0, 0.05, 1.0, 2)
	_escolha(v, "Inverter mouse na vertical", "inverter", ["Não", "Sim"])
	_regua(v, "Abertura da câmera", "visao", 50.0, 85.0, 1.0, 1.0)
	_volta(v)

	v = _pagina("op_mira")
	_cabeca(v, "MIRA")
	var amostra := Control.new()
	amostra.custom_minimum_size = Vector2(660, 118)
	amostra.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	amostra.clip_contents = true
	amostra.draw.connect(func() -> void:
		# do escuro da rua ate a parede clara: a mira tem que aparecer nos tres
		for i in 3:
			var r := Rect2(i * 220.0, 0, 214, 118)
			amostra.draw_rect(r, [Color("14141a"), Color("6a3a26"), Color("d9cba6")][i])
			Mira.desenhar(amostra, r.get_center()))
	_pintores.append(amostra.queue_redraw)
	v.add_child(amostra)
	v.add_child(_espaco(8))
	_seta(v, "Desenho", "mira_tipo", Mira.NOMES)
	_seta(v, "Cor", "mira_cor", Mira.NOMES_COR)
	_regua(v, "Tom (cor do seu jeito)", "mira_matiz", 0.0, 360.0, 5.0, 1.0)
	_regua(v, "Tamanho", "mira_tamanho", 0.4, 3.0, 0.1, 100.0)
	_regua(v, "Grossura", "mira_grossura", 1.0, 7.0, 0.5, 1.0, 1)
	_regua(v, "Vão no meio", "mira_vao", 0.0, 20.0, 1.0, 1.0)
	_regua(v, "Força da cor", "mira_forte", 0.2, 1.0, 0.05, 100.0)
	_escolha(v, "Ponto no meio", "mira_ponto", ["Não", "Sim"])
	_escolha(v, "Contorno", "mira_contorno", ["Não", "Sim"])
	_escolha(v, "Abrir quando atira ou corre", "mira_abre", ["Não", "Sim"])
	_volta(v)

	v = _pagina("op_som")
	_cabeca(v, "SOM")
	_regua(v, "Volume geral", "volume", 0.0, 1.0, 0.05, 100.0)
	_regua(v, "Volume da música", "volume_trilha", 0.0, 1.0, 0.05, 100.0)
	_regua(v, "Volume da chuva", "volume_chuva", 0.0, 1.0, 0.05, 100.0)
	_volta(v)

	v = _pagina("op_imagem")
	v.offset_right = 1540
	_cabeca(v, "IMAGEM")
	var lados := HBoxContainer.new()
	lados.add_theme_constant_override("separation", 44)
	v.add_child(lados)
	var a := _coluna(lados, "TELA")
	if not OS.has_feature("web"):
		_seta(a, "Resolução", "resolucao", Ajustes.NOMES_RES)
		_escolha(a, "Formato", "esticar", ["Com tarja preta", "Esticado"])
		_escolha(a, "Tela cheia", "tela_cheia", ["Não", "Sim"])
		_escolha(a, "Sincronia vertical", "vsync", ["Desligada", "Ligada"])
		_seta(a, "Limite de quadros", "limite_fps", Ajustes.NOMES_LIMITE)
	_escolha(a, "Mostrar quadros por segundo", "mostrar_fps", ["Não", "Sim"])
	a.add_child(_espaco(12))
	a.add_child(Estilo.rotulo("ESTILO", 30, Estilo.PAPEL, Estilo.TITULO))
	_seta(a, "Filtro", "filtro", Ajustes.NOMES_FILTRO)
	_seta(a, "Tamanho do pixel", "pixel", Ajustes.NOMES_PIXEL)
	_regua(a, "Força do filtro", "filtro_forca", 0.0, 1.0, 0.05, 100.0)
	_regua(a, "Brilho da imagem", "brilho", 0.5, 1.8, 0.05, 100.0)
	_regua(a, "Cor (nos filtros antigos)", "cor_viva", 0.0, 1.0, 0.05, 100.0)
	_regua(a, "Granulado (nos antigos)", "granulado", 0.0, 2.0, 0.1, 100.0)
	a = _coluna(lados, "QUALIDADE")
	_escolha(a, "Pacote pronto", "qualidade", ["Leve", "Médio", "Bonito"])
	_regua(a, "Escala do 3D", "escala_3d", 0.4, 1.5, 0.05, 100.0)
	if Grafico.forte:
		_seta(a, "Suavizar serrilhado", "suavizar", ["Nenhum", "FXAA", "SMAA", "TAA", "MSAA 4x"])
	_escolha(a, "Sombras", "sombra", ["Baixa", "Média", "Alta"])
	_escolha(a, "Reflexo no chão", "espelho", ["Sem", "Baixo", "Médio", "Alto"])
	if Grafico.forte:
		_escolha(a, "Névoa e facho de luz", "nevoa", ["Não", "Sim"])
		_escolha(a, "Sombra de contato", "oclusao", ["Não", "Sim"])
		_escolha(a, "Desfoque de movimento", "desfoque", ["Não", "Sim"])
	_escolha(a, "Clarão das luzes", "clarao", ["Não", "Sim"])
	_volta(v)

func _coluna(h: Container, titulo: String) -> VBoxContainer:
	var c := VBoxContainer.new()
	c.add_theme_constant_override("separation", 6)
	c.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	h.add_child(c)
	c.add_child(Estilo.rotulo(titulo, 30, Estilo.PAPEL, Estilo.TITULO))
	return c

func _volta(v: Container) -> void:
	v.add_child(_espaco(18))
	_item(v, "Voltar", func() -> void: ir("opcoes"))

var _pintores: Array[Callable] = []       ## redesenha tudo quando o pacote pronto muda varias opcoes de uma vez

func _mudou(prop: String) -> void:
	if prop == "qualidade":
		Ajustes.pacote(Ajustes.qualidade)
	elif prop in ["escala_3d", "suavizar", "sombra", "espelho", "nevoa", "oclusao", "clarao", "desfoque"]:
		Ajustes.qualidade = 3       # nenhum dos prontos
	Ajustes.salvar()
	if prop in ["tela_cheia", "vsync", "limite_fps", "resolucao", "esticar"]:
		Ajustes.aplicar_janela()
	Som.aplicar_volume()
	Grafico.aplicar()
	repintar()

func repintar() -> void:
	for p in _pintores:
		p.call()

## Lista comprida: seta pra um lado e pro outro
func _seta(v: Container, nome: String, prop: String, opcoes: Array) -> void:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 10)
	var l := Estilo.rotulo(nome, 22)
	l.custom_minimum_size.x = 346
	h.add_child(l)
	var meio := Estilo.rotulo("", 22, Color.WHITE)
	meio.custom_minimum_size.x = 250
	meio.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var pinta := func() -> void: meio.text = opcoes[clampi(Ajustes.get(prop), 0, opcoes.size() - 1)]
	for lado: int in [-1, 1]:
		var b := Button.new()
		b.text = "<" if lado < 0 else ">"
		b.custom_minimum_size = Vector2(36, 34)
		Estilo.botao(b, 24, true)
		b.pressed.connect(func() -> void:
			Ajustes.set(prop, posmod(int(Ajustes.get(prop)) + lado, opcoes.size()))
			_mudou(prop))
		if lado > 0:
			h.add_child(meio)
		h.add_child(b)
	_pintores.append(pinta)
	pinta.call()
	v.add_child(h)

func _regua(v: Container, nome: String, prop: String, de: float, ate: float, passo: float, mostra: float, casas := 0) -> void:
	var r := Regulador.new()
	v.add_child(r)
	r.montar(nome, Ajustes.get(prop), de, ate, passo, mostra, casas)
	r.mudou.connect(func(x: float) -> void:
		Ajustes.set(prop, x)
		_mudou(prop))
	_pintores.append(func() -> void: r.por(Ajustes.get(prop), false))

func _escolha(v: Container, nome: String, prop: String, opcoes: Array) -> void:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 10)
	var l := Estilo.rotulo(nome, 22)
	l.custom_minimum_size.x = 392
	h.add_child(l)
	var botoes: Array[Button] = []
	var pinta := func() -> void:
		for i in botoes.size():
			var ligado: bool = int(Ajustes.get(prop)) == i
			botoes[i].add_theme_color_override("font_color", Color.WHITE if ligado else Color(Estilo.PAPEL, 0.38))
	for i in opcoes.size():
		var b := Button.new()
		b.text = opcoes[i]
		Estilo.botao(b, 21, true)
		b.pressed.connect(func() -> void:
			var x: Variant = i
			if Ajustes.get(prop) is bool:
				x = i == 1
			Ajustes.set(prop, x)
			_mudou(prop))
		h.add_child(b)
		botoes.append(b)
	pinta.call()
	_pintores.append(pinta)
	v.add_child(h)

var _esperando := ""              ## acao que esta esperando a tecla nova
var _botao_tecla := {}

func _controles() -> void:
	var v := _pagina("controles")
	_cabeca(v, "CONTROLES")
	v.add_child(Estilo.rotulo("Clique na tecla pra trocar.", 17, Color(Estilo.PAPEL, 0.5)))
	v.add_child(_espaco(8))
	var g := GridContainer.new()
	g.columns = 4
	g.add_theme_constant_override("h_separation", 22)
	g.add_theme_constant_override("v_separation", 0)
	var n := Ajustes.COMANDOS.size()
	var meio := ceili(n / 2.0)
	for i in meio:
		for k: int in [i, i + meio]:
			if k >= n:
				continue
			var c: Array = Ajustes.COMANDOS[k]
			var b := Button.new()
			b.custom_minimum_size = Vector2(176, 36)
			b.alignment = HORIZONTAL_ALIGNMENT_LEFT
			Estilo.botao(b, 21, true)
			b.pressed.connect(func() -> void:
				_esperando = c[0]
				_pintar_teclas())
			_botao_tecla[c[0]] = b
			g.add_child(b)
			var l := Estilo.rotulo(c[1], 20, Color(Estilo.PAPEL, 0.75))
			l.custom_minimum_size.x = 290
			g.add_child(l)
	v.add_child(g)
	v.add_child(_espaco(6))
	v.add_child(Estilo.rotulo("1 a 6 ou a rodinha trocam de arma. O mesmo número de novo: dupla, quando tiver duas.", 16, Color(Estilo.PAPEL, 0.5)))
	v.add_child(_espaco(12))
	_item(v, "Voltar às teclas de fábrica", func() -> void:
		Ajustes.teclas_de_fabrica()
		Ajustes.salvar()
		_pintar_teclas())
	_item(v, "Voltar", func() -> void: ir(_tras))
	_pintar_teclas()

func _pintar_teclas() -> void:
	for a: String in _botao_tecla:
		var b: Button = _botao_tecla[a]
		b.text = "aperte..." if a == _esperando else Ajustes.nome_da_tecla(a)
		b.add_theme_color_override("font_color", Color("e8c070") if a == _esperando else Color.WHITE)

func _input(e: InputEvent) -> void:
	if _esperando == "" or not is_visible_in_tree():
		return
	var t := 0
	if e is InputEventKey and e.pressed and not e.echo:
		t = (e as InputEventKey).physical_keycode
	elif e is InputEventMouseButton and e.pressed and (e as InputEventMouseButton).button_index not in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		t = -(e as InputEventMouseButton).button_index
	if t == 0:
		return
	get_viewport().set_input_as_handled()
	if t != KEY_ESCAPE or _esperando == "pausar":
		Ajustes.por_tecla(_esperando, t)
	_esperando = ""
	_pintar_teclas()

func _fim() -> void:
	var v := _pagina("fim")
	_cabeca(v, "DEITOU")
	_titulo_fim = v.get_child(0)
	_resumo = Estilo.rotulo("", 23)
	_resumo.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(_resumo)
	v.add_child(_espaco(20))
	_item(v, "Outra rodada", func() -> void: outra_rodada.emit())
	_item(v, "Menu inicial", func() -> void: ao_inicio.emit())

func _ir_com_volta(nome: String, tras: String) -> void:
	_tras = tras
	ir(nome)

func ir(nome: String) -> void:
	_esperando = ""
	_atual = nome
	_veu.visible = nome != "inicio"
	for n: String in _paginas:
		(_paginas[n] as Control).visible = n == nome
	show()
	for c in (_paginas[nome] as Control).get_children():
		if c is Button:
			(c as Button).grab_focus()
			break

func resumo(t: String, titulo := "DEITOU") -> void:
	_resumo.text = t
	_titulo_fim.text = titulo

## Esc dentro do menu: volta uma pagina. Devolve falso se nao tinha pra onde voltar.
func recuar() -> bool:
	if _atual.begins_with("op_"):
		ir("opcoes")
		return true
	if _atual in ["opcoes", "controles", "fases", "creditos"]:
		ir(_tras)
		return true
	return false

func _creditos() -> void:
	var v := _pagina("creditos")
	_cabeca(v, "CRÉDITOS")
	for l: Array in [["Ideia, direção e Guto Martins", "Gustavo Martins"], ["Rostos", "Gustavo e gente querida, com carinho"],
		["Código, cenários, texto e quadrinhos", "Claude, da Anthropic, com direção do Gustavo"], ["Motor", "Godot Engine (MIT)"], ["Texturas e móveis de foto", "Poly Haven e ambientCG (CC0)"],
		["Corpos e gestos", "Microsoft Rocketbox, © Microsoft Corporation (MIT)"], ["Esqueleto e movimentos de combate", "Quaternius (CC0)"],
		["Tiros gravados", "The Free Firearm Sound Library (CC0)"], ["Letras", "Bebas Neue, Bowlby One, Chango, Shrikhand (OFL), Yellowtail e Special Elite (Apache)"]]:
		v.add_child(Estilo.rotulo(l[0], 15, Color(Estilo.PAPEL, 0.5)))
		v.add_child(Estilo.rotulo(l[1], 21))
	v.add_child(_espaco(8))
	v.add_child(Estilo.rotulo("Goiânia é de verdade. A história, as empresas e os crimes são inventados.", 15, Color(Estilo.PAPEL, 0.5)))
	v.add_child(_espaco(10))
	_item(v, "Voltar", func() -> void: ir(_tras))
