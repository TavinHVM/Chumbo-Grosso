class_name Tela
extends CanvasLayer
## Tudo que aparece por cima do jogo: copo (vida), cigarro (camera lenta), balas, frases e menus.

signal comecar
signal de_novo

const TITULO := Estilo.TITULO
const MAQUINA := Estilo.MAQUINA
const PAPEL := Estilo.PAPEL
const VERMELHO := Estilo.VERMELHO
const FOTO := "res://assets/interface/"

var jogador: Jogador
var _painel: Control
var _filtro: ShaderMaterial
var _frase: Label
var _bonus: Label
var _menu: Menu
var _fps: Label
var _copos: Array[Texture2D] = []
var _img := {}
var _vida_vista := 100.0
var _folego_visto := 70.0
var _dano := 0.0
var _marca := 0.0
var _recado := ""
var _recado_vale := 0.0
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
	_bonus = _rotulo(MAQUINA, 32, PAPEL)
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
	for i in 17:
		_copos.append(load(FOTO + "copo_%02d.png" % i))
	for t: String in Armas.ORDEM:
		if t != "":
			_img["arma_" + t] = load(FOTO + "arma_%s.png" % t)
	for n: String in ["xicara", "cartucho", "cigarro", "cinza", "brasa"]:
		_img[n] = load(FOTO + n + ".png")
	_menu = Menu.new()
	add_child(_menu)
	_menu.jogar.connect(func() -> void:
		Fase.sem_fim = false
		await escurecer(0.6)
		Quadrinho.abrir(get_tree(), "abertura"))
	_menu.voltar_ao_jogo.connect(_apertou)
	_menu.outra_rodada.connect(func() -> void:
		get_tree().paused = false
		de_novo.emit())
	_menu.ao_inicio.connect(func() -> void:
		get_tree().paused = false
		Fase.pular_menu = false
		Fase.marco = 0
		Fase.sem_fim = false
		Tempo.zerar()
		get_tree().change_scene_to_file("res://cenas/boteco.tscn"))
	_menu.fase.connect(func(cena: String, sem_fim: bool) -> void:
		get_tree().paused = false
		Tempo.zerar()
		Fase.marco = 0
		Fase.sem_fim = sem_fim
		Fase.pular_menu = true
		if sem_fim:
			get_tree().change_scene_to_file(cena)
		else:
			Quadrinho.abrir(get_tree(), "abertura" if cena.contains("boteco") else "lacre"))
	_menu.ir("inicio")
	_fps = Estilo.rotulo("", 17)
	_fps.position = Vector2(14, 10)
	add_child(_fps)

var _pano: ColorRect
var espera := "O Tonho está abrindo o bar..."

## Tela preta de carregamento
func cortina(fechada: bool) -> void:
	if _pano == null:
		_pano = ColorRect.new()
		_pano.color = Color(0.012, 0.012, 0.016)
		_pano.set_anchors_preset(Control.PRESET_FULL_RECT)
		add_child(_pano)
		var l := _rotulo(MAQUINA, 26, PAPEL)
		l.text = espera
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

## Fecha a cena no preto, com o som indo embora junto
func escurecer(segundos: float) -> void:
	var c := ColorRect.new()
	c.color = Color(0.0, 0.0, 0.0, 0.0)
	c.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(c)
	move_child(c, _menu.get_index())
	var t := c.create_tween().set_ignore_time_scale(true)
	t.tween_property(c, "color:a", 1.0, segundos)
	await t.finished

func fechar_historia(titulo: String, texto: String) -> void:
	Fase.marco = 0
	_fim = true
	_menu.resumo(texto, titulo)
	_menu.ir("fim")
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

func _apertou() -> void:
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
	_menu.ir("pausa")

func _notification(o: int) -> void:
	if o == NOTIFICATION_APPLICATION_FOCUS_OUT and is_inside_tree() and not get_tree().paused and DisplayServer.get_name() != "headless":
		pausar()

func _input(e: InputEvent) -> void:
	if e.is_action_pressed("pausar") and (_abertura or _fim):
		_menu.recuar()
	elif e.is_action_pressed("pausar"):
		if get_tree().paused:
			if not _menu.recuar():
				_apertou()
		else:
			pausar()
		get_viewport().set_input_as_handled()

func fim(onda: int, abates: int) -> void:
	_fim = true
	await get_tree().create_timer(2.6, true, false, true).timeout
	_menu.resumo(("Chegou na onda %d e mandou %d pro chão." % [onda, abates]) if onda > 0 else "Mandou %d pro chão antes." % abates)
	_menu.modulate.a = 0.0
	_menu.ir("fim")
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
	_fps.text = "%d" % Engine.get_frames_per_second() if Ajustes.mostrar_fps else ""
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
	_recado_vale = maxf(0.0, _recado_vale - real)
	_filtro.set_shader_parameter("relogio", _relogio)
	_filtro.set_shader_parameter("brilho", Ajustes.brilho)
	_filtro.set_shader_parameter("granulado", Ajustes.granulado)
	_filtro.set_shader_parameter("cor_viva", Ajustes.cor_viva)
	_filtro.set_shader_parameter("lento", Tempo.intensidade())
	_filtro.set_shader_parameter("dano", clampf(_dano + (0.35 - jogador.vida / 100.0) * 0.9, 0.0, 1.0))
	_filtro.set_shader_parameter("morto", 1.0 if jogador.estado == Jogador.Estado.MORTO else 0.0)
	_painel.queue_redraw()

func _desenhar() -> void:
	if jogador == null or _abertura or _fim:
		return
	var t := _painel.size
	_desenhar_mira(t * 0.5)
	_desenhar_copo(Vector2(40, t.y - 176))
	_desenhar_cigarro(Vector2(158, t.y - 82))
	_desenhar_balas(Vector2(t.x - 48, t.y - 44))
	if jogador.escolhendo:
		_desenhar_rodela(t * 0.5)
	if _recado_vale > 0.0:
		_escrever(Vector2(0, t.y * 0.5 + 118), _recado, 22, t.x, Color(PAPEL, minf(_recado_vale, 1.0)), HORIZONTAL_ALIGNMENT_CENTER)
	_escrever(Vector2(0, 54), _onda, 21, t.x - 48, Color(PAPEL, 0.7))

func _desenhar_mira(c: Vector2) -> void:
	_painel.draw_circle(c, 3.6, Color(0, 0, 0, 0.55))
	_painel.draw_circle(c, 2.2, PAPEL)
	if _marca > 0.0:
		var a := 7.0 + 5.0 * (1.0 - _marca)
		for d: Vector2 in [Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]:
			_painel.draw_line(c + d * a, c + d * (a + 7.0), Color(_marca_cor, _marca), 2.6, true)
	if jogador.recarga_feita() < 1.0:
		_painel.draw_arc(c, 17.0, -PI / 2, -PI / 2 + TAU * jogador.recarga_feita(), 32, PAPEL, 2.5, true)

func _escrever(p: Vector2, t: String, tam: int, larg: float, cor := PAPEL, lado := HORIZONTAL_ALIGNMENT_RIGHT) -> void:
	_painel.draw_string_outline(MAQUINA, p, t, lado, larg, tam, 7, Color(0, 0, 0, 0.75 * cor.a))
	_painel.draw_string(MAQUINA, p, t, lado, larg, tam, cor)

## Vida: um copo de cerveja que vai esvaziando. No fim, o que sobra e vermelho.
func _desenhar_copo(p: Vector2) -> void:
	var u := clampf(_vida_vista / 100.0, 0.0, 1.0)
	var i := ceili(u * 16.0)
	var sacode := sin(_relogio * 34.0) * _balanco
	_painel.draw_set_transform(p + Vector2(52, 138), sacode * 0.12, Vector2.ONE)
	var cor := Color.WHITE
	if u < 0.3:
		cor = Color.WHITE.lerp(Color(1.7, 0.7, 0.7), 0.5 + 0.5 * sin(_relogio * 7.0))
	_painel.draw_texture_rect(_copos[i], Rect2(-52, -138, 104, 138.7), false, cor)
	_painel.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	for k in jogador.cafes:
		_painel.draw_texture_rect(_img["xicara"], Rect2(p + Vector2(118 + k * 50, 42), Vector2(54, 43.2)), false)

## Camera lenta: um cigarro que vai queimando
func _desenhar_cigarro(p: Vector2) -> void:
	var larg := 262.0
	var esc := larg / 880.0
	var alt := 100.0 * esc
	var filtro := 188.0 * esc
	var f := clampf(_folego_visto / 100.0, 0.0, 1.0)
	var fim_x := filtro + (larg - filtro) * f
	var acesa := Tempo.intensidade()
	_painel.draw_line(p + Vector2(filtro, 0), p + Vector2(larg + 10, 0), Color(0, 0, 0, 0.35), 3.0)
	_painel.draw_texture_rect_region(_img["cigarro"], Rect2(p + Vector2(0, -alt * 0.5), Vector2(fim_x, alt)), Rect2(0, 0, fim_x / esc, 100))
	if f > 0.01:
		var r := Rect2(p + Vector2(fim_x - 5, -alt * 0.5 - 0.5), Vector2(alt * 1.28, alt + 1))
		_painel.draw_texture_rect(_img["cinza"], r, false)
		var brasa := 0.35 + 0.65 * acesa * (0.8 + 0.2 * sin(_relogio * 9.0))
		_painel.draw_texture_rect(_img["brasa"], Rect2(r.position, Vector2(r.size.x * 0.62, r.size.y)), false, Color(1, 1, 1, brasa * 0.75))
		_painel.draw_circle(p + Vector2(fim_x + 4, 0), 16.0, Color(1.0, 0.35, 0.1, 0.10 + 0.16 * acesa))
		for k in 2:
			var pts := PackedVector2Array()
			for i in 18:
				var u := i / 17.0
				pts.append(p + Vector2(fim_x + 9 + sin(_relogio * 1.6 + u * 4.6 + k * 1.7) * 11.0 * u, -7 - (58.0 + k * 16.0) * u))
			var tons := PackedColorArray()
			for i in 18:
				tons.append(Color(0.82, 0.83, 0.86, (0.26 + 0.2 * acesa) * (1.0 - i / 17.0)))
			_painel.draw_polyline_colors(pts, tons, 2.2 + k * 1.6, true)

func recado(t: String) -> void:
	_recado = t
	_recado_vale = 1.8

## Rodela de armas: segura, empurra o mouse pro lado da arma e solta
func _desenhar_rodela(c: Vector2) -> void:
	var l := jogador.opcoes_de_arma()
	var n := l.size()
	var qual := jogador.fatia()
	var meia := PI / n
	_painel.draw_rect(Rect2(Vector2.ZERO, _painel.size), Color(0, 0, 0, 0.42))
	for i in n:
		var o: Array = l[i]
		var ang := TAU * i / n - PI * 0.5
		var usa: bool = o[0] == jogador.na_mao and o[1] == jogador.dupla
		var aceso := i == qual
		var pts := PackedVector2Array()
		var folga := 0.022
		for k in 19:
			pts.append(c + Vector2.from_angle(ang - meia + folga + (2.0 * meia - 2.0 * folga) * k / 18.0) * (262.0 if aceso else 254.0))
		for k in range(18, -1, -1):
			pts.append(c + Vector2.from_angle(ang - meia + folga * 2.4 + (2.0 * meia - 4.8 * folga) * k / 18.0) * 108.0)
		_painel.draw_colored_polygon(pts, Color(0.36, 0.05, 0.04, 0.86) if aceso else Color(0.05, 0.05, 0.055, 0.84))
		pts.append(pts[0])
		_painel.draw_polyline(pts, Color(VERMELHO.lightened(0.2), 0.95) if aceso else Color(PAPEL, 0.85 if usa else 0.22), 2.0, true)
		var m := c + Vector2.from_angle(ang) * 184.0
		if o[0] == "":
			_escrever(m + Vector2(-70, 6), "de mão limpa", 17, 140, PAPEL, HORIZONTAL_ALIGNMENT_CENTER)
			continue
		var im: Texture2D = _img["arma_" + o[0]]
		var larg := minf(118.0, 330.0 * sin(meia))
		var tam := Vector2(larg, larg * im.get_height() / im.get_width())
		if o[1]:
			_painel.draw_texture_rect(im, Rect2(m - tam * 0.5 + Vector2(-9, -20), tam), false, Color(0.72, 0.72, 0.72))
			_painel.draw_texture_rect(im, Rect2(m - tam * 0.5 + Vector2(9, 2), tam), false)
		else:
			_painel.draw_texture_rect(im, Rect2(m - tam * 0.5 + Vector2(0, -10), tam), false)
		var a: Dictionary = jogador.armas[o[0]]
		_escrever(m + Vector2(-80, 46), "%d / %s" % [a["balas"], "sobra" if a["reserva"] < 0 else str(a["reserva"])], 15, 160, Color(PAPEL, 0.7), HORIZONTAL_ALIGNMENT_CENTER)
	_painel.draw_circle(c + jogador.dedo * 0.7, 5.0, PAPEL)
	var nome := "" if qual < 0 else ("de mão limpa" if l[qual][0] == "" else (("dupla: " if l[qual][1] else "") + (Armas.T[l[qual][0]]["nome"] as String)))
	_escrever(c + Vector2(-100, 7), nome, 17, 200, PAPEL, HORIZONTAL_ALIGNMENT_CENTER)

## Municao: a bala e o numero, do jeito que da pra ler no meio do tiroteio
func _desenhar_balas(p: Vector2) -> void:
	if jogador.na_mao == "":
		_escrever(p + Vector2(-190, 27), "de mão limpa", 17, 190, Color(PAPEL, 0.5))
		return
	var n := jogador.balas
	var cor := PAPEL
	if n <= jogador.pente() / 4:
		cor = VERMELHO.lightened(0.25)
		if n == 0:
			cor.a = 0.55 + 0.45 * sin(_relogio * 10.0)
	var t := str(n)
	var reserva: int = jogador.armas[jogador.na_mao]["reserva"]
	_painel.draw_string_outline(MAQUINA, p + Vector2(-190, 0), t, HORIZONTAL_ALIGNMENT_RIGHT, 124, 66, 9, Color(0, 0, 0, 0.75))
	_painel.draw_string(MAQUINA, p + Vector2(-190, 0), t, HORIZONTAL_ALIGNMENT_RIGHT, 124, 66, cor)
	_escrever(p + Vector2(-60, 0), "/ %s" % (str(jogador.pente()) if reserva < 0 else str(reserva)), 25, 60, Color(PAPEL, 0.65), HORIZONTAL_ALIGNMENT_LEFT)
	_painel.draw_texture_rect(_img["cartucho"], Rect2(p + Vector2(-176 + (0 if n > 9 else 38), -59), Vector2(25.6, 64)), false)
	_escrever(p + Vector2(-240, 27), ("duas: " if jogador.dupla else "") + (Armas.T[jogador.na_mao]["nome"] as String), 17, 240, Color(PAPEL, 0.5))
