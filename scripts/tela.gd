class_name Tela
extends CanvasLayer
## Tudo que aparece por cima do jogo: copo (vida), cigarro (camera lenta), balas, frases e menus.

signal comecar
signal de_novo

const TITULO := preload("res://assets/fontes/bebas.woff2")
const MAQUINA := preload("res://assets/fontes/maquina.woff2")
const PAPEL := Color("e9dfc7")
const VERMELHO := Color("c4261d")

var jogador: Jogador
var _painel: Control
var _filtro: ShaderMaterial
var _frase: Label
var _bonus: Label
var _menu: Control
var _titulo_menu: Label
var _texto_menu: Label
var _botao: Button
var _vida_vista := 100.0
var _folego_visto := 70.0
var _dano := 0.0
var _marca := 0.0
var _marca_cor := Color.WHITE
var _relogio := 0.0
var _onda := ""
var _balanco := 0.0
var _abertura := true
var _fim := false

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 2
	var camada := CanvasLayer.new()
	camada.layer = 1
	add_child(camada)
	var r := ColorRect.new()
	r.set_anchors_preset(Control.PRESET_FULL_RECT)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_filtro = ShaderMaterial.new()
	_filtro.shader = preload("res://shaders/tela.gdshader")
	r.material = _filtro
	camada.add_child(r)

	_painel = Control.new()
	_painel.set_anchors_preset(Control.PRESET_FULL_RECT)
	_painel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_painel.draw.connect(_desenhar)
	add_child(_painel)

	_frase = _rotulo(MAQUINA, 27, PAPEL)
	_frase.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_frase.offset_left = -520; _frase.offset_right = 520
	_frase.offset_top = -190; _frase.offset_bottom = -100
	add_child(_frase)
	_bonus = _rotulo(TITULO, 54, PAPEL)
	_bonus.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	_bonus.offset_left = -500; _bonus.offset_right = 500
	_bonus.offset_top = 90; _bonus.offset_bottom = 160
	_bonus.modulate.a = 0.0
	add_child(_bonus)
	_montar_menu()

func _rotulo(fonte: Font, tam: int, cor: Color) -> Label:
	var l := Label.new()
	l.add_theme_font_override("font", fonte)
	l.add_theme_font_size_override("font_size", tam)
	l.add_theme_color_override("font_color", cor)
	l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.8))
	l.add_theme_constant_override("outline_size", 8)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l

func _montar_menu() -> void:
	_menu = ColorRect.new()
	(_menu as ColorRect).color = Color(0.01, 0.01, 0.015, 0.62)
	_menu.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_menu)
	var col := VBoxContainer.new()
	col.set_anchors_and_offsets_preset(Control.PRESET_LEFT_WIDE)
	col.offset_left = 110; col.offset_right = 760
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	col.add_theme_constant_override("separation", 14)
	_menu.add_child(col)
	_titulo_menu = _rotulo(TITULO, 150, PAPEL)
	_titulo_menu.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	_titulo_menu.add_theme_constant_override("line_spacing", -34)
	_titulo_menu.text = "CHUMBO\nGROSSO"
	col.add_child(_titulo_menu)
	_texto_menu = _rotulo(MAQUINA, 21, PAPEL)
	_texto_menu.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	_texto_menu.text = "WASD anda, mouse mira\nBotão esquerdo atira, R recarrega\nBotão direito mergulha (segura pra ficar no chão)\nEspaço rola\nShift liga e desliga a câmera lenta\nF toma um cafezinho, V troca de ombro"
	col.add_child(_texto_menu)
	for a: Array in [["Sensibilidade do mouse", "sensibilidade", 0.2, 3.0], ["Volume geral", "volume", 0.0, 1.0], ["Volume da trilha", "volume_trilha", 0.0, 1.0]]:
		var linha := HBoxContainer.new()
		var l := _rotulo(MAQUINA, 19, PAPEL.darkened(0.15))
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
		l.autowrap_mode = TextServer.AUTOWRAP_OFF
		l.custom_minimum_size.x = 290
		l.text = a[0]
		linha.add_child(l)
		var s := HSlider.new()
		s.min_value = a[2]; s.max_value = a[3]; s.step = 0.05
		s.value = Ajustes.get(a[1])
		s.custom_minimum_size = Vector2(260, 26)
		s.value_changed.connect(func(v: float) -> void:
			Ajustes.set(a[1], v)
			Som.aplicar_volume()
			Ajustes.salvar())
		linha.add_child(s)
		col.add_child(linha)
	var linha := HBoxContainer.new()
	linha.add_theme_constant_override("separation", 26)
	var gq := Button.new()
	gq.flat = true
	gq.add_theme_font_override("font", MAQUINA)
	gq.add_theme_font_size_override("font_size", 19)
	var escrever := func() -> void: gq.text = "Gráfico: %s" % Grafico.NOMES[Ajustes.qualidade]
	escrever.call()
	gq.pressed.connect(func() -> void:
		Ajustes.qualidade = (Ajustes.qualidade + 1) % 3
		Ajustes.salvar()
		Grafico.aplicar()
		escrever.call())
	linha.add_child(gq)
	if Grafico.forte:
		var gd := Button.new()
		gd.flat = true
		gd.add_theme_font_override("font", MAQUINA)
		gd.add_theme_font_size_override("font_size", 19)
		var escreve_d := func() -> void: gd.text = "Desfoque de movimento: %s" % ("ligado" if Ajustes.desfoque else "desligado")
		escreve_d.call()
		gd.pressed.connect(func() -> void:
			Ajustes.desfoque = not Ajustes.desfoque
			Ajustes.salvar()
			Grafico.aplicar()
			escreve_d.call())
		linha.add_child(gd)
	col.add_child(linha)
	_botao = Button.new()
	_botao.text = "ENTRAR NO BAR"
	_botao.add_theme_font_override("font", TITULO)
	_botao.add_theme_font_size_override("font_size", 40)
	_botao.custom_minimum_size = Vector2(330, 72)
	_botao.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	var fundo := StyleBoxFlat.new()
	fundo.bg_color = VERMELHO.darkened(0.15)
	fundo.set_content_margin_all(10)
	var aceso := fundo.duplicate() as StyleBoxFlat
	aceso.bg_color = VERMELHO.lightened(0.12)
	for e in ["normal", "focus"]:
		_botao.add_theme_stylebox_override(e, fundo)
	for e in ["hover", "pressed"]:
		_botao.add_theme_stylebox_override(e, aceso)
	_botao.pressed.connect(_apertou)
	col.add_child(_botao)
	if not OS.has_feature("web"):
		var sair := Button.new()
		sair.text = "Sair do jogo"
		sair.flat = true
		sair.add_theme_font_override("font", MAQUINA)
		sair.add_theme_font_size_override("font_size", 20)
		sair.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		sair.pressed.connect(func() -> void: get_tree().quit())
		col.add_child(sair)

var _pano: ColorRect

## Tela preta de carregamento
func cortina(fechada: bool) -> void:
	if _pano == null:
		_pano = ColorRect.new()
		_pano.color = Color(0.012, 0.012, 0.016)
		_pano.set_anchors_preset(Control.PRESET_FULL_RECT)
		add_child(_pano)
		var l := _rotulo(MAQUINA, 26, PAPEL)
		l.text = "O Tonho está abrindo o bar..."
		l.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		_pano.add_child(l)
	if fechada:
		_pano.show()
		_pano.modulate.a = 1.0
	else:
		var t := _pano.create_tween().set_ignore_time_scale(true)
		t.tween_property(_pano, "modulate:a", 0.0, 0.5)
		t.tween_callback(_pano.hide)

func _apertou() -> void:
	if _fim:
		de_novo.emit()
		return
	_menu.hide()
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	if _abertura:
		_abertura = false
		comecar.emit()
	else:
		get_tree().paused = false

func pausar() -> void:
	if _abertura or _fim:
		return
	get_tree().paused = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	_botao.text = "VOLTAR"
	_menu.show()

func _notification(o: int) -> void:
	if o == NOTIFICATION_APPLICATION_FOCUS_OUT and is_inside_tree() and not get_tree().paused and DisplayServer.get_name() != "headless":
		pausar()

func _input(e: InputEvent) -> void:
	if e.is_action_pressed("pausar") and not _abertura:
		if get_tree().paused:
			_apertou()
		else:
			pausar()
		get_viewport().set_input_as_handled()

func fim(onda: int, abates: int) -> void:
	_fim = true
	await get_tree().create_timer(2.6, true, false, true).timeout
	_titulo_menu.text = "DEITOU"
	_texto_menu.text = "Chegou na onda %d e mandou %d pro chão." % [onda, abates]
	_botao.text = "OUTRA RODADA"
	_menu.modulate.a = 0.0
	_menu.show()
	_menu.create_tween().set_ignore_time_scale(true).tween_property(_menu, "modulate:a", 1.0, 0.6)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

## Frase da narracao, batida a maquina
func narrar(texto: String, espera := 3.2) -> void:
	_frase.text = texto
	_frase.visible_ratio = 0.0
	_frase.modulate.a = 1.0
	var t := _frase.create_tween().set_ignore_time_scale(true)
	t.tween_property(_frase, "visible_ratio", 1.0, texto.length() * 0.035)
	t.tween_interval(espera)
	t.tween_property(_frase, "modulate:a", 0.0, 0.7)

func bonus(texto: String) -> void:
	if texto == "":
		return
	_bonus.text = texto
	_bonus.add_theme_color_override("font_color", VERMELHO.lightened(0.15) if texto.begins_with("CHUMBO") else PAPEL)
	_bonus.pivot_offset = _bonus.size * 0.5
	_bonus.scale = Vector2.ONE * 1.5
	_bonus.modulate.a = 1.0
	_bonus.rotation = randf_range(-0.05, 0.05)
	var t := _bonus.create_tween().set_ignore_time_scale(true)
	t.tween_property(_bonus, "scale", Vector2.ONE, 0.14).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	t.tween_interval(0.85)
	t.tween_property(_bonus, "modulate:a", 0.0, 0.35)

func onda(texto: String) -> void:
	_onda = texto

func acerto(cabeca: bool, matou: bool) -> void:
	_marca = 1.0
	_marca_cor = VERMELHO.lightened(0.2) if matou else PAPEL
	Som.tocar("acerto", -9.0 if matou else -14.0, 0.8 if cabeca else 1.0)

func _process(delta: float) -> void:
	var real := minf(delta / maxf(Engine.time_scale, 0.001), 0.05)
	_relogio += real
	if jogador == null:
		return
	if jogador.vida < _vida_vista - 0.5:
		_dano = minf(1.0, _dano + (_vida_vista - jogador.vida) * 0.045)
		_balanco = 1.0
	_vida_vista = move_toward(_vida_vista, jogador.vida, real * 130.0)
	_folego_visto = lerpf(_folego_visto, jogador.folego, 1.0 - exp(-9.0 * real))
	_dano = maxf(0.0, _dano - real * 1.3)
	_balanco = maxf(0.0, _balanco - real * 1.4)
	_marca = maxf(0.0, _marca - real * 5.5)
	_filtro.set_shader_parameter("relogio", _relogio)
	_filtro.set_shader_parameter("lento", Tempo.intensidade())
	_filtro.set_shader_parameter("dano", clampf(_dano + (0.35 - jogador.vida / 100.0) * 0.9, 0.0, 1.0))
	_filtro.set_shader_parameter("morto", 1.0 if jogador.estado == Jogador.Estado.MORTO else 0.0)
	_painel.queue_redraw()

func _desenhar() -> void:
	if jogador == null or _abertura or _fim:
		return
	var t := _painel.size
	_desenhar_mira(t * 0.5)
	_desenhar_copo(Vector2(70, t.y - 56))
	_desenhar_cigarro(Vector2(150, t.y - 98))
	_desenhar_balas(Vector2(t.x - 60, t.y - 56))
	_painel.draw_string_outline(TITULO, Vector2(0, 62), _onda, HORIZONTAL_ALIGNMENT_RIGHT, t.x - 60, 34, 8, Color(0, 0, 0, 0.7))
	_painel.draw_string(TITULO, Vector2(0, 62), _onda, HORIZONTAL_ALIGNMENT_RIGHT, t.x - 60, 34, PAPEL)

func _desenhar_mira(c: Vector2) -> void:
	_painel.draw_circle(c, 3.6, Color(0, 0, 0, 0.55))
	_painel.draw_circle(c, 2.2, PAPEL)
	if _marca > 0.0:
		var a := 7.0 + 5.0 * (1.0 - _marca)
		for d: Vector2 in [Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]:
			_painel.draw_line(c + d * a, c + d * (a + 7.0), Color(_marca_cor, _marca), 2.6, true)
	if jogador.recarga_feita() < 1.0:
		_painel.draw_arc(c, 17.0, -PI / 2, -PI / 2 + TAU * jogador.recarga_feita(), 32, PAPEL, 2.5, true)

## Vida: um copo americano que vai esvaziando
func _desenhar_copo(base: Vector2) -> void:
	var h := 86.0
	var b := 19.0
	var c := 27.0
	var sacode := sin(_relogio * 34.0) * _balanco * 5.0
	base.x += sacode
	var esq := func(y: float) -> Vector2: return base + Vector2(-lerpf(b, c, y), -h * y)
	var dir := func(y: float) -> Vector2: return base + Vector2(lerpf(b, c, y), -h * y)
	_painel.draw_colored_polygon(PackedVector2Array([esq.call(0.0), dir.call(0.0), dir.call(1.0), esq.call(1.0)]), Color(0.03, 0.03, 0.04, 0.55))
	var n := clampf(_vida_vista / 100.0, 0.0, 1.0) * 0.84
	if n > 0.01:
		var cor := Color("d99a1f").lerp(Color("a3160f"), clampf(1.0 - _vida_vista / 45.0, 0.0, 1.0))
		var pts := PackedVector2Array([esq.call(0.05), dir.call(0.05)])
		for i in 9:
			var u := i / 8.0
			var onda_y := sin(_relogio * 5.0 + u * 5.0) * (1.2 + _balanco * 6.0)
			pts.append((dir.call(0.05 + n) as Vector2).lerp(esq.call(0.05 + n), u) + Vector2(0, onda_y))
		_painel.draw_colored_polygon(pts, Color(cor, 0.92))
		_painel.draw_line((dir.call(0.05 + n) as Vector2) - Vector2(2, 0), (esq.call(0.05 + n) as Vector2) + Vector2(2, 0), Color("f7ecd0"), 5.0)
	for i in range(1, 6):
		var u := i / 6.0
		_painel.draw_line((esq.call(0.04) as Vector2).lerp(dir.call(0.04), u), (esq.call(0.66) as Vector2).lerp(dir.call(0.66), u), Color(1, 1, 1, 0.16), 2.0, true)
	_painel.draw_polyline(PackedVector2Array([esq.call(1.0), esq.call(0.0), dir.call(0.0), dir.call(1.0)]), Color(PAPEL, 0.85), 2.4, true)
	_painel.draw_line(esq.call(1.0), dir.call(1.0), Color(PAPEL, 0.5), 1.6, true)
	for i in jogador.cafes:
		var p := base + Vector2(96 + i * 32, 6)
		_painel.draw_colored_polygon(PackedVector2Array([p + Vector2(-9, -15), p + Vector2(9, -15), p + Vector2(6, 0), p + Vector2(-6, 0)]), PAPEL)
		_painel.draw_arc(p + Vector2(9, -9), 4.5, -PI / 2, PI / 2, 10, PAPEL, 2.0, true)
		_painel.draw_line(p + Vector2(-7, -12.5), p + Vector2(7, -12.5), Color("3b1d0c"), 3.0)

## Camera lenta: um cigarro que vai queimando
func _desenhar_cigarro(p: Vector2) -> void:
	var filtro := 40.0
	var cheio := 210.0
	var f := clampf(_folego_visto / 100.0, 0.0, 1.0)
	var esp := 13.0
	_painel.draw_rect(Rect2(p + Vector2(-2, -esp / 2 - 2), Vector2(filtro + cheio + 4, esp + 4)), Color(0, 0, 0, 0.42))
	_painel.draw_rect(Rect2(p + Vector2(0, -esp / 2), Vector2(filtro, esp)), Color("b87a3c"))
	for i in 7:
		_painel.draw_rect(Rect2(p + Vector2(4 + i * 5.3, -4 + (i * 5) % 8), Vector2(2, 1.6)), Color("8a5526"))
	var fim_x := filtro + cheio * f
	_painel.draw_rect(Rect2(p + Vector2(filtro, -esp / 2), Vector2(cheio * f, esp)), Color("ddd6c4"))
	_painel.draw_rect(Rect2(p + Vector2(filtro, esp / 2 - 4), Vector2(cheio * f, 4)), Color("b5ae9d"))
	if f > 0.01:
		var brasa := 0.45 + 0.55 * Tempo.intensidade() * (0.8 + 0.2 * sin(_relogio * 9.0))
		_painel.draw_rect(Rect2(p + Vector2(fim_x, -esp / 2), Vector2(9, esp)), Color("5a5753"))
		_painel.draw_rect(Rect2(p + Vector2(fim_x - 3, -esp / 2), Vector2(5, esp)), Color("ff6a1c") * Color(brasa, brasa, brasa, 1))
		if Tempo.intensidade() > 0.05:
			_painel.draw_circle(p + Vector2(fim_x, 0), 15.0, Color(1.0, 0.4, 0.1, 0.16 * Tempo.intensidade()))
		var pts := PackedVector2Array()
		for i in 16:
			var u := i / 15.0
			pts.append(p + Vector2(fim_x + 7 + sin(_relogio * 1.8 + u * 5.0) * 10.0 * u, -6 - 62.0 * u))
		_painel.draw_polyline(pts, Color(0.8, 0.8, 0.85, 0.2 + 0.2 * Tempo.intensidade()), 2.6, true)

func _desenhar_balas(p: Vector2) -> void:
	for i in Jogador.PENTE:
		var x := p.x - (Jogador.PENTE - 1 - i) * 11.0 - 6.0
		var tem := i < jogador.balas
		var cor := Color("c99a45") if tem else Color(1, 1, 1, 0.12)
		_painel.draw_rect(Rect2(x - 3, p.y - 24, 6.5, 22), cor)
		if tem:
			_painel.draw_circle(Vector2(x + 0.25, p.y - 24), 3.25, Color("8e4a25"))
