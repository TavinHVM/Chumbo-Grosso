class_name Menu
extends Control
## Menu inicial, pausa, opcoes, controles e fim de rodada.

signal jogar
signal voltar_ao_jogo
signal outra_rodada
signal ao_inicio

var _paginas := {}
var _atual := ""
var _tras := "inicio"
var _logo: TextureRect
var _resumo: Label
var _sombra: TextureRect

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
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
	_sombra.set_anchors_preset(Control.PRESET_FULL_RECT)
	_sombra.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_sombra)
	_inicio()
	_pausa()
	_opcoes()
	_controles()
	_fim()
	var rod := Estilo.rotulo("Goiânia, dezembro de 1994. Lugares inspirados na cidade, história inventada. Feito com IA.", 15, Color(Estilo.PAPEL, 0.42))
	rod.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	rod.offset_left = 92
	rod.offset_top = -52
	add_child(rod)

func _pagina(nome: String, com_logo := false) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.set_anchors_and_offsets_preset(Control.PRESET_LEFT_WIDE)
	v.offset_left = 86
	v.offset_right = 960
	v.offset_top = 40
	v.offset_bottom = -70
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override("separation", 6)
	add_child(v)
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
	_item(v, "Jogar", func() -> void: jogar.emit())
	_item(v, "Opções", func() -> void: _ir_com_volta("opcoes", "inicio"))
	_item(v, "Controles", func() -> void: _ir_com_volta("controles", "inicio"))
	if not OS.has_feature("web"):
		_item(v, "Sair", func() -> void: get_tree().quit())

func _pausa() -> void:
	var v := _pagina("pausa")
	_cabeca(v, "PAUSADO")
	_item(v, "Voltar pro tiroteio", func() -> void: voltar_ao_jogo.emit())
	_item(v, "Opções", func() -> void: _ir_com_volta("opcoes", "pausa"))
	_item(v, "Controles", func() -> void: _ir_com_volta("controles", "pausa"))
	_item(v, "Recomeçar a fase", func() -> void: outra_rodada.emit())
	_item(v, "Menu inicial", func() -> void: ao_inicio.emit())
	if not OS.has_feature("web"):
		_item(v, "Sair do jogo", func() -> void: get_tree().quit())

func _opcoes() -> void:
	var v := _pagina("opcoes")
	_cabeca(v, "OPÇÕES")
	_regua(v, "Sensibilidade do mouse", "sensibilidade", 0.1, 5.0, 0.05, 1.0, 2)
	_regua(v, "Volume geral", "volume", 0.0, 1.0, 0.05, 100.0)
	_regua(v, "Volume da música", "volume_trilha", 0.0, 1.0, 0.05, 100.0)
	_regua(v, "Volume da chuva", "volume_chuva", 0.0, 1.0, 0.05, 100.0)
	_regua(v, "Brilho da imagem", "brilho", 0.5, 1.6, 0.05, 100.0)
	v.add_child(_espaco(12))
	_escolha(v, "Qualidade do gráfico", "qualidade", ["Leve", "Médio", "Bonito"])
	_escolha(v, "Inverter mouse na vertical", "inverter", ["Não", "Sim"])
	if Grafico.forte:
		_escolha(v, "Desfoque de movimento", "desfoque", ["Desligado", "Ligado"])
	if not OS.has_feature("web"):
		_escolha(v, "Tela cheia", "tela_cheia", ["Não", "Sim"])
		_escolha(v, "Mostrar quadros por segundo", "mostrar_fps", ["Não", "Sim"])
	v.add_child(_espaco(18))
	_item(v, "Voltar", func() -> void: ir(_tras))

func _regua(v: Container, nome: String, prop: String, de: float, ate: float, passo: float, mostra: float, casas := 0) -> void:
	var r := Regulador.new()
	v.add_child(r)
	r.montar(nome, Ajustes.get(prop), de, ate, passo, mostra, casas)
	r.mudou.connect(func(x: float) -> void:
		Ajustes.set(prop, x)
		Som.aplicar_volume()
		Ajustes.salvar())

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
			Ajustes.salvar()
			Ajustes.aplicar_janela()
			Grafico.aplicar()
			pinta.call())
		h.add_child(b)
		botoes.append(b)
	pinta.call()
	v.add_child(h)

func _controles() -> void:
	var v := _pagina("controles")
	_cabeca(v, "CONTROLES")
	var g := GridContainer.new()
	g.columns = 2
	g.add_theme_constant_override("h_separation", 34)
	g.add_theme_constant_override("v_separation", 7)
	for l: Array in [["W A S D", "Andar"], ["Mouse", "Mirar"], ["Botão esquerdo", "Atirar"], ["Botão direito ou Ctrl", "Mergulhar (segura pra ficar no chão)"], ["Shift", "Câmera lenta"], ["Espaço", "Rolar"], ["R", "Recarregar"], ["F", "Tomar um café e recuperar vida"], ["V", "Trocar a câmera de ombro"], ["Esc", "Pausar"]]:
		g.add_child(Estilo.rotulo(l[0], 22, Color.WHITE))
		g.add_child(Estilo.rotulo(l[1], 22, Color(Estilo.PAPEL, 0.75)))
	v.add_child(g)
	v.add_child(_espaco(22))
	_item(v, "Voltar", func() -> void: ir(_tras))

func _fim() -> void:
	var v := _pagina("fim")
	_cabeca(v, "DEITOU")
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
	_atual = nome
	for n: String in _paginas:
		(_paginas[n] as Control).visible = n == nome
	show()
	for c in (_paginas[nome] as Control).get_children():
		if c is Button:
			(c as Button).grab_focus()
			break

func resumo(t: String) -> void:
	_resumo.text = t

## Esc dentro do menu: volta uma pagina. Devolve falso se nao tinha pra onde voltar.
func recuar() -> bool:
	if _atual in ["opcoes", "controles"]:
		ir(_tras)
		return true
	return false
