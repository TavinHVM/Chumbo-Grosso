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
var _pintura: ShaderMaterial        ## a cara Chumbo: pinta pequeno num canto...
var _estica: ShaderMaterial         ## ...e estica pra tela toda
var _quadro_limpo: ColorRect
var _quadro_pinta: ColorRect
var _quadro_estica: ColorRect
var _copia: BackBufferCopy
var _fundo: Control                 ## faixa preta atras das frases
var _px := {}                       ## os mesmos desenhos da interface, feitos nas tintas do jogo
var _pulso := 0.0
var _balas_vistas := -1
var _frase: Label
var _fala: Label
var _fala_t: Tween
var _bonus: Label
var _menu: Menu
var _fps: Label
var _copos: Array[Texture2D] = []
var _img := {}
var _vida_vista := 100.0
var _folego_visto := 70.0
var _dano := 0.0
var _fraco := 0.0                  ## 0 inteiro, 1 quase morto
var _marca := 0.0
var _recado := ""
var _dica := ""
var _lendo: Control
var _ao_fechar := Callable()
var _senha := {}
var _recado_vale := 0.0
var _marca_cor := Color.WHITE
var _relogio := 0.0
var _onda := ""
var _balanco := 0.0
var _abertura := true
var _fim := false

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	add_to_group("tela")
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
	_quadro_limpo = r
	_pintura = ShaderMaterial.new()
	_pintura.shader = preload("res://shaders/chumbo.gdshader")
	_quadro_pinta = ColorRect.new()
	_quadro_pinta.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_quadro_pinta.material = _pintura
	camada.add_child(_quadro_pinta)
	_copia = BackBufferCopy.new()
	_copia.copy_mode = BackBufferCopy.COPY_MODE_VIEWPORT
	camada.add_child(_copia)
	_estica = ShaderMaterial.new()
	_estica.shader = preload("res://shaders/amplia.gdshader")
	_quadro_estica = ColorRect.new()
	_quadro_estica.set_anchors_preset(Control.PRESET_FULL_RECT)
	_quadro_estica.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_quadro_estica.material = _estica
	camada.add_child(_quadro_estica)
	var cena := get_tree().current_scene
	Tintas.aplicar(_pintura, cena.scene_file_path.get_file().get_basename() if cena else "boteco")
	_ajeitar_filtro()

	_painel = Control.new()
	_painel.set_anchors_preset(Control.PRESET_FULL_RECT)
	_painel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_painel.draw.connect(_desenhar)
	_fundo = Control.new()
	_fundo.set_anchors_preset(Control.PRESET_FULL_RECT)
	_fundo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_fundo.draw.connect(_desenhar_fundo)
	add_child(_fundo)
	add_child(_painel)

	_frase = _rotulo(MAQUINA, 27, PAPEL)
	_frase.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_frase.offset_left = -520; _frase.offset_right = 520
	_frase.offset_top = -190; _frase.offset_bottom = -100
	add_child(_frase)
	_fala = _rotulo(MAQUINA, 21, Color(PAPEL, 0.8))
	_fala.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_fala.offset_left = -520; _fala.offset_right = 520
	_fala.offset_top = -238; _fala.offset_bottom = -200
	add_child(_fala)
	_bonus = _rotulo(MAQUINA, 32, PAPEL)
	_bonus.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	_bonus.offset_left = -500; _bonus.offset_right = 500
	_bonus.offset_top = 90; _bonus.offset_bottom = 160
	_bonus.modulate.a = 0.0
	add_child(_bonus)
	_montar_menu()

func _pintado() -> bool:
	return Ajustes.filtro == Ajustes.CHUMBO

## Muda nos dois: no filtro antigo e na pintura
func _por(nome: String, v: Variant) -> void:
	_filtro.set_shader_parameter(nome, v)
	_pintura.set_shader_parameter(nome, v)

func _ajeitar_filtro() -> void:
	var w := get_window()
	var tam := Vector2(w.size) if w.content_scale_mode != Window.CONTENT_SCALE_MODE_VIEWPORT else Vector2(get_viewport().get_visible_rect().size)
	var alto := minf(Ajustes.LINHAS[clampi(Ajustes.pixel, 0, 3)], tam.y)
	var grade := Vector2(roundf(alto * tam.x / tam.y), alto)
	var sim := _pintado()
	_quadro_limpo.visible = not sim
	_quadro_pinta.visible = sim
	_copia.visible = sim
	_quadro_estica.visible = sim
	_quadro_pinta.size = grade * get_viewport().get_visible_rect().size / tam + Vector2.ONE
	_por("tamanho", tam)
	_pintura.set_shader_parameter("grade", grade)
	_estica.set_shader_parameter("tamanho", tam)
	_estica.set_shader_parameter("grade", grade)
	_por("brilho", Ajustes.brilho)
	_por("forca", Ajustes.filtro_forca)
	_filtro.set_shader_parameter("filtro", Ajustes.filtro if not sim else 0)

## Desenho da interface na cara que estiver ligada
func _im(n: String) -> Texture2D:
	return _px[n] if _pintado() else _img[n]

## Tinta preta passada com rolo: a beirada sai rasgada
func _tira(o: Control, r: Rect2, forca := 0.9) -> void:
	var p := PackedVector2Array()
	var n := maxi(3, roundi(r.size.y / 5.0))
	for i in n + 1:
		p.append(r.position + Vector2(-3.0 - absf(sin(i * 7.3 + r.position.y)) * 7.0, r.size.y * i / n))
	for i in range(n, -1, -1):
		p.append(Vector2(r.end.x + 3.0 + absf(sin(i * 4.1 + r.size.x)) * 8.0, r.position.y + r.size.y * i / n))
	o.draw_colored_polygon(p, Color(0.027, 0.031, 0.043, forca))

func _desenhar_fundo() -> void:
	if not _pintado():
		return
	for l: Label in [_frase, _fala]:
		if l.text == "" or l.modulate.a < 0.02 or not l.visible:
			continue
		var tam: int = l.get_theme_font_size("font_size")
		var par := TextParagraph.new()
		par.width = l.size.x
		par.break_flags = TextServer.BREAK_MANDATORY | TextServer.BREAK_WORD_BOUND | TextServer.BREAK_ADAPTIVE
		par.add_string(l.text, MAQUINA, tam)
		var alto := l.get_line_height() + l.get_theme_constant("line_spacing")
		for i in par.get_line_count():
			if l.visible_ratio < 1.0 and par.get_line_range(i).x > l.visible_ratio * l.text.length():
				break
			var larg := par.get_line_width(i)
			_tira(_fundo, Rect2(l.position.x + (l.size.x - larg) * 0.5 - 8, l.position.y + alto * i - 1, larg + 16, alto + 1), 0.86 * l.modulate.a)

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
	for n: String in _img:
		_px[n] = load(FOTO + "pixel/" + n + ".png")
	for i in 17:
		_px["copo_%d" % i] = load(FOTO + "pixel/copo_%02d.png" % i)
	_menu = Menu.new()
	add_child(_menu)
	_menu.jogar.connect(func() -> void:
		Fase.sem_fim = false
		await escurecer(0.6)
		Quadrinho.abrir(get_tree(), "abertura"))
	_menu.continuar.connect(func() -> void:
		await escurecer(0.6)
		Fase.continuar(get_tree()))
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
			for f: Array in Fase.FASES:
				if f[1] == cena:
					Quadrinho.abrir(get_tree(), f[2]))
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

## A fase acabou mal sem o Guto morrer: matou quem nao podia, deixou alguem morrer
func perder(titulo: String, texto: String) -> void:
	if _fim:
		return
	_fim = true
	await get_tree().create_timer(1.8, true, false, true).timeout
	_menu.resumo(texto, titulo)
	_menu.modulate.a = 0.0
	_menu.ir("fim")
	_menu.create_tween().set_ignore_time_scale(true).tween_property(_menu, "modulate:a", 1.0, 0.6)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

func fechar_historia(titulo: String, texto: String) -> void:
	Fase.marco = 0
	_fim = true
	_menu.resumo(texto, titulo)
	_menu.ir("fim")
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

func _apertou() -> void:
	_menu.hide()
	Som.calar(false)
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	if _abertura:
		_abertura = false
		comecar.emit()
	else:
		get_tree().paused = false

func pausar() -> void:
	if _abertura or _fim:
		return
	Som.calar(true)
	get_tree().paused = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	_menu.ir("pausa")

func _notification(o: int) -> void:
	if _lendo or not _senha.is_empty():
		return
	if o == NOTIFICATION_APPLICATION_FOCUS_OUT and is_inside_tree() and not get_tree().paused and DisplayServer.get_name() != "headless" and not OS.has_environment("GRAVA"):
		pausar()

func _input(e: InputEvent) -> void:
	if _lendo:
		if e.is_pressed() and not e.is_echo() and (e is InputEventKey or e is InputEventMouseButton):
			_fechar_papel()
		return
	if not _senha.is_empty():
		if e is InputEventKey and e.is_pressed() and not e.is_echo():
			_tecla_da_senha(e as InputEventKey)
		get_viewport().set_input_as_handled()
		return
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

## Tarja preta e nada de interface enquanto passa uma cena
func cinema(sim: bool) -> void:
	_painel.visible = not sim
	var t := create_tween().set_ignore_time_scale(true)
	t.tween_method(func(v: float) -> void: _por("faixa", v), 0.0 if sim else 1.0, 1.0 if sim else 0.0, 0.35)

func torcer(q: float) -> void:
	_por("lente", q)

## Frase da narracao, batida a maquina
func narrar(texto: String, espera := 3.2) -> void:
	# a frase velha ainda estava sumindo e levava a nova junto
	if _frase_t:
		_frase_t.kill()
	_frase.text = texto
	Som.voz(texto)
	_frase.visible_ratio = 0.0
	_frase.modulate.a = 1.0
	_frase_t = _frase.create_tween().set_ignore_time_scale(true)
	_frase_t.tween_property(_frase, "visible_ratio", 1.0, texto.length() * LETRA)
	_frase_t.tween_interval(tempo_da_frase(texto, espera) - texto.length() * LETRA)
	_frase_t.tween_property(_frase, "modulate:a", 0.0, 0.5)

const LETRA := 0.026
var _frase_t: Tween
## Quanto uma frase fica na tela: com dublagem, o tempo de falar e um respiro; sem, o de escrever e mais o de ler com calma
static func tempo_da_frase(texto: String, folga: float) -> float:
	var v: float = Som.duracao_da_voz(texto)
	if v > 0.0:
		return maxf(v, texto.length() * LETRA) + clampf(folga * 0.25, 0.25, 0.9)
	return texto.length() * LETRA + maxf(folga, 1.0 + texto.length() * 0.036)

## Fala de quem esta em volta, em cima da narracao. Some sozinha
## dura > 0: o audio ja esta tocando (grito de inimigo) e leva este tempo
func fala(texto: String, segundos := 1.7, dura := 0.0) -> void:
	_fala.text = "— " + texto
	if dura <= 0.0:
		Som.voz(texto)
		dura = Som.duracao_da_voz(texto)
	_fala.modulate.a = 1.0
	if _fala_t:
		_fala_t.kill()
	_fala_t = _fala.create_tween().set_ignore_time_scale(true)
	_fala_t.tween_interval(dura + 0.35 if dura > 0.0 else maxf(segundos, 0.9 + texto.length() * 0.05))
	_fala_t.tween_property(_fala, "modulate:a", 0.0, 0.4)

## Linha de "aperte E" embaixo da mira
func dica(t: String) -> void:
	_dica = t

## Folha de papel na tela inteira. Qualquer botao fecha
func ler(titulo: String, corpo: String, no_fim := Callable()) -> void:
	get_tree().paused = true
	Som.tocar("papel", -6.0)
	var f := ColorRect.new()
	f.color = Color(0, 0, 0, 0.72)
	f.process_mode = Node.PROCESS_MODE_ALWAYS
	f.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(f)
	var folha := Panel.new()
	var e := StyleBoxFlat.new()
	e.bg_color = Color("ddd2b6")
	e.border_color = Color("8d8267")
	e.border_width_bottom = 3
	e.border_width_right = 2
	e.shadow_color = Color(0, 0, 0, 0.6)
	e.shadow_size = 18
	folha.add_theme_stylebox_override("panel", e)
	folha.rotation = randf_range(-0.018, 0.018)
	f.add_child(folha)
	var letra := 23
	var larg := 620.0
	var alt: float = Estilo.MAQUINA.get_multiline_string_size(corpo, HORIZONTAL_ALIGNMENT_LEFT, larg - 96, letra).y + corpo.count("\n") * 4.0 + 170.0
	folha.size = Vector2(larg, alt)
	folha.position = (get_viewport().get_visible_rect().size - folha.size) * 0.5
	var t := Estilo.rotulo(titulo, 25, Color("7c1a14"))
	t.add_theme_constant_override("outline_size", 0)
	t.position = Vector2(48, 38)
	folha.add_child(t)
	var c := Estilo.rotulo(corpo, letra, Color("241f18"))
	c.add_theme_constant_override("outline_size", 0)
	c.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	c.position = Vector2(48, 88)
	c.size = Vector2(larg - 96, alt - 120)
	folha.add_child(c)
	_lendo = f
	_ao_fechar = no_fim

func _fechar_papel() -> void:
	_lendo.queue_free()
	_lendo = null
	get_tree().paused = false
	Som.tocar("papel", -10.0, 1.15)
	var f := get_tree().current_scene as Fase
	if f:
		f.sem_usar_ate = Engine.get_physics_frames() + 24
	get_viewport().set_input_as_handled()
	if _ao_fechar.is_valid():
		_ao_fechar.call()

## Segredo de numero: digita direto no teclado, ou roda com as setas. Enter confere, Esc sai
func pedir_senha(casas: int, pronto: Callable) -> void:
	get_tree().paused = true
	var f := ColorRect.new()
	f.color = Color(0, 0, 0, 0.66)
	f.process_mode = Node.PROCESS_MODE_ALWAYS
	f.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(f)
	var l := Estilo.rotulo("_ ".repeat(casas).strip_edges(), 96)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	f.add_child(l)
	var d := Estilo.rotulo("digite o segredo     Enter confere     Esc desiste", 18, Color(PAPEL, 0.55))
	d.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	d.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	d.offset_left = -400; d.offset_right = 400; d.offset_top = -170
	f.add_child(d)
	_senha = {"no": f, "rotulo": l, "casas": casas, "texto": "", "pronto": pronto}

func _tecla_da_senha(e: InputEventKey) -> void:
	var t: String = _senha["texto"]
	var k := e.keycode
	if k == KEY_ESCAPE:
		_fechar_senha()
		return
	if k == KEY_BACKSPACE:
		t = t.left(-1)
	elif k >= KEY_0 and k <= KEY_9 or k >= KEY_KP_0 and k <= KEY_KP_9:
		if t.length() < _senha["casas"]:
			t += str(k - (KEY_0 if k <= KEY_9 else KEY_KP_0))
			Som.tocar("vazio", -14.0, 1.4)
	_senha["texto"] = t
	var m := ""
	for i: int in _senha["casas"]:
		m += (t[i] if i < t.length() else "_") + " "
	(_senha["rotulo"] as Label).text = m.strip_edges()
	if t.length() == _senha["casas"] and (k == KEY_ENTER or k == KEY_KP_ENTER or not k in [KEY_BACKSPACE]):
		var f: Callable = _senha["pronto"]
		_fechar_senha()
		f.call(t)

func _fechar_senha() -> void:
	(_senha["no"] as Node).queue_free()
	_senha = {}
	get_tree().paused = false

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
	_ajeitar_filtro()
	_fundo.queue_redraw()
	if jogador == null:
		return
	if jogador.balas < _balas_vistas:
		_pulso = 1.0
	_balas_vistas = jogador.balas
	_pulso = maxf(_pulso - real * 5.0, 0.0)
	if jogador.vida < _vida_vista - 0.5:
		_dano = minf(1.0, _dano + (_vida_vista - jogador.vida) * 0.045)
		_balanco = 1.0
	_vida_vista = move_toward(_vida_vista, jogador.vida, real * 130.0)
	_folego_visto = lerpf(_folego_visto, jogador.folego, 1.0 - exp(-9.0 * real))
	_dano = maxf(0.0, _dano - real * 1.3)
	_balanco = maxf(0.0, _balanco - real * 1.4)
	_marca = maxf(0.0, _marca - real * 5.5)
	_recado_vale = maxf(0.0, _recado_vale - real)
	_por("relogio", _relogio)
	_filtro.set_shader_parameter("granulado", Ajustes.granulado * (0.6 if Ajustes.filtro == 1 or Ajustes.filtro == 3 else 1.0))
	_filtro.set_shader_parameter("cor_viva", Ajustes.cor_viva)
	_por("lento", Tempo.intensidade())
	_por("dano", clampf(_dano + (0.35 - jogador.vida / 100.0) * 0.9, 0.0, 1.0))
	# quem esta por um fio enxerga cada vez menos cor: da pra sentir que vai morrer sem olhar pro copo
	_fraco = move_toward(_fraco, 0.0 if jogador.estado == Jogador.Estado.MORTO else 1.0 - smoothstep(0.10, 0.62, jogador.vida / 100.0), real * 1.2)
	_por("fraco", _fraco)
	_por("morto", 1.0 if jogador.estado == Jogador.Estado.MORTO else 0.0)
	_painel.queue_redraw()

func _desenhar() -> void:
	if jogador == null or _abertura or _fim:
		return
	var t := _painel.size
	if _pintado():
		if _dica != "" and not jogador.escolhendo:
			var ld := MAQUINA.get_string_size(_dica, HORIZONTAL_ALIGNMENT_LEFT, -1, 21).x
			_tira(_painel, Rect2(t.x * 0.5 - ld * 0.5 - 10, t.y * 0.5 + 52, ld + 20, 31), 0.86)
	_desenhar_mira(t * 0.5)
	_desenhar_copo(Vector2(40, t.y - 176))
	_desenhar_cigarro(Vector2(158, t.y - 82))
	_desenhar_balas(Vector2(t.x - 48, t.y - 44))
	if jogador.escolhendo:
		_desenhar_rodela(t * 0.5)
	if _dica != "" and not jogador.escolhendo:
		_escrever(Vector2(0, t.y * 0.5 + 74), _dica, 21, t.x, PAPEL, HORIZONTAL_ALIGNMENT_CENTER)
	if _recado_vale > 0.0:
		_escrever(Vector2(0, t.y * 0.5 + 118), _recado, 22, t.x, Color(PAPEL, minf(_recado_vale, 1.0)), HORIZONTAL_ALIGNMENT_CENTER)
	_escrever(Vector2(0, 54), _onda, 21, t.x - 48, Color(PAPEL, 0.92))

const TINTA := Color(0.027, 0.031, 0.043)
const EM_VOLTA := [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1), Vector2(0.71, 0.71), Vector2(-0.71, 0.71), Vector2(0.71, -0.71), Vector2(-0.71, -0.71)]

## Desenho com um contorno preto em volta, pra ler em cima de qualquer fundo
func _icone(im: Texture2D, r: Rect2, cor := Color.WHITE, grosso := 4.0) -> void:
	for v: Vector2 in EM_VOLTA:
		_painel.draw_texture_rect(im, Rect2(r.position + v * grosso, r.size), false, Color(0, 0, 0, cor.a))
	_painel.draw_texture_rect(im, r, false, cor)

func _desenhar_mira(c: Vector2) -> void:
	Mira.desenhar(_painel, c, clampf(_pulso + clampf(Vector2(jogador.velocity.x, jogador.velocity.z).length() / 6.0, 0.0, 1.0) * 0.5, 0.0, 1.4))
	if _marca > 0.0:
		var a := 7.0 + 5.0 * (1.0 - _marca)
		for d: Vector2 in [Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]:
			_painel.draw_line(c + d * a, c + d * (a + 7.0), Color(_marca_cor, _marca), 2.6, true)
	if jogador.recarga_feita() < 1.0:
		_painel.draw_arc(c, 17.0, -PI / 2, -PI / 2 + TAU * jogador.recarga_feita(), 32, PAPEL, 2.5, true)

func _escrever(p: Vector2, t: String, tam: int, larg: float, cor := PAPEL, lado := HORIZONTAL_ALIGNMENT_RIGHT) -> void:
	_painel.draw_string_outline(MAQUINA, p, t, lado, larg, tam, 9, Color(TINTA, cor.a))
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
	_icone(_px["copo_%d" % i] if _pintado() else _copos[i], Rect2(-52, -138, 104, 138.7), cor)
	_painel.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	for k in jogador.cafes:
		_icone(_im("xicara"), Rect2(p + Vector2(118 + k * 56, 42), Vector2(54, 43.2)))

## Camera lenta: um cigarro que vai queimando
func _desenhar_cigarro(p: Vector2) -> void:
	var larg := 262.0
	var esc := larg / 880.0
	var alt := 100.0 * esc
	var filtro := 188.0 * esc
	var f := clampf(_folego_visto / 100.0, 0.0, 1.0)
	var fim_x := filtro + (larg - filtro) * f
	var acesa := Tempo.intensidade()
	_painel.draw_line(p + Vector2(filtro, 0), p + Vector2(larg + 14, 0), Color(TINTA, 0.9), 8.0)
	_painel.draw_line(p + Vector2(filtro, 0), p + Vector2(larg + 11, 0), Color(PAPEL, 0.22), 2.0)
	var cig := _im("cigarro")
	for v: Vector2 in EM_VOLTA:
		_painel.draw_texture_rect_region(cig, Rect2(p + v * 4.0 + Vector2(0, -alt * 0.5), Vector2(fim_x, alt)), Rect2(0, 0, cig.get_width() * fim_x / larg, cig.get_height()), Color.BLACK)
	_painel.draw_texture_rect_region(cig, Rect2(p + Vector2(0, -alt * 0.5), Vector2(fim_x, alt)), Rect2(0, 0, cig.get_width() * fim_x / larg, cig.get_height()))
	if f > 0.01:
		var r := Rect2(p + Vector2(fim_x - 5, -alt * 0.5 - 0.5), Vector2(alt * 1.28, alt + 1))
		_icone(_im("cinza"), r)
		_painel.draw_texture_rect_region(cig, Rect2(p + Vector2(0, -alt * 0.5), Vector2(fim_x, alt)), Rect2(0, 0, cig.get_width() * fim_x / larg, cig.get_height()))
		var brasa := 0.35 + 0.65 * acesa * (0.8 + 0.2 * sin(_relogio * 9.0))
		_painel.draw_texture_rect(_im("brasa"), Rect2(r.position, Vector2(r.size.x * 0.62, r.size.y)), false, Color(1, 1, 1, brasa * 0.75))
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
		var im: Texture2D = _im("arma_" + o[0])
		var larg := minf(118.0, 330.0 * sin(meia))
		var tam := Vector2(larg, larg * im.get_height() / im.get_width())
		if o[1]:
			_painel.draw_texture_rect(im, Rect2(m - tam * 0.5 + Vector2(-9, -20), tam), false, Color(0.72, 0.72, 0.72))
			_painel.draw_texture_rect(im, Rect2(m - tam * 0.5 + Vector2(9, 2), tam), false)
		else:
			_painel.draw_texture_rect(im, Rect2(m - tam * 0.5 + Vector2(0, -10), tam), false)
		var a: Dictionary = jogador.armas[o[0]]
		if not Armas.lamina(o[0]):
			_escrever(m + Vector2(-80, 46), "%d / %s" % [a["balas"], "sobra" if a["reserva"] < 0 else str(a["reserva"])], 15, 160, Color(PAPEL, 0.7), HORIZONTAL_ALIGNMENT_CENTER)
	_painel.draw_circle(c + jogador.dedo * 0.7, 5.0, PAPEL)
	var nome := "" if qual < 0 else ("de mão limpa" if l[qual][0] == "" else (("dupla: " if l[qual][1] else "") + (Armas.T[l[qual][0]]["nome"] as String)))
	_escrever(c + Vector2(-100, 7), nome, 17, 200, PAPEL, HORIZONTAL_ALIGNMENT_CENTER)

## Municao: a bala e o numero, do jeito que da pra ler no meio do tiroteio
func _desenhar_balas(p: Vector2) -> void:
	if jogador.na_mao == "":
		_escrever(p + Vector2(-190, 27), "de mão limpa", 17, 190, Color(PAPEL, 0.85))
		return
	if Armas.lamina(jogador.na_mao):
		var f: Texture2D = _im("arma_" + jogador.na_mao)
		_icone(f, Rect2(p + Vector2(-190, -70), Vector2(190, 190.0 * f.get_height() / f.get_width())))
		_escrever(p + Vector2(-240, 27), Armas.T[jogador.na_mao]["nome"], 17, 240, Color(PAPEL, 0.85))
		return
	var n := jogador.balas
	var cor := PAPEL
	if n <= jogador.pente() / 4:
		cor = VERMELHO.lightened(0.25)
		if n == 0:
			cor.a = 0.55 + 0.45 * sin(_relogio * 10.0)
	var t := str(n)
	var reserva: int = jogador.armas[jogador.na_mao]["reserva"]
	_painel.draw_string_outline(MAQUINA, p + Vector2(-190, 0), t, HORIZONTAL_ALIGNMENT_RIGHT, 124, 66, 14, TINTA)
	_painel.draw_string(MAQUINA, p + Vector2(-190, 0), t, HORIZONTAL_ALIGNMENT_RIGHT, 124, 66, cor)
	_escrever(p + Vector2(-60, 0), "/ %s" % (str(jogador.pente()) if reserva < 0 else str(reserva)), 25, 60, Color(PAPEL, 0.9), HORIZONTAL_ALIGNMENT_LEFT)
	_icone(_im("cartucho"), Rect2(p + Vector2(-176 + (0 if n > 9 else 38), -59), Vector2(25.6, 64)))
	# a arma em uso, desenhada por cima do numero
	var im: Texture2D = _im("arma_" + jogador.na_mao)
	var larg := minf(150.0, 62.0 * im.get_width() / im.get_height())
	var tam := Vector2(larg, larg * im.get_height() / im.get_width())
	var onde := p + Vector2(-tam.x, -76.0 - tam.y)
	if jogador.dupla:
		_icone(im, Rect2(onde + Vector2(-26, -13), tam), Color(0.62, 0.62, 0.62))
	_icone(im, Rect2(onde, tam))
	_escrever(p + Vector2(-240, 27), ("duas: " if jogador.dupla else "") + (Armas.T[jogador.na_mao]["nome"] as String), 17, 240, Color(PAPEL, 0.85))
