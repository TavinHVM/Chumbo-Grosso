class_name Regulador
extends HBoxContainer
## Barra de ajuste com botao de menos, botao de mais e o numero, que tambem aceita digitar.

signal mudou(valor: float)

var valor := 0.0
var _min := 0.0
var _max := 1.0
var _passo := 0.05
var _mostra := 1.0            ## quanto multiplicar pra mostrar (0.8 vira 80)
var _casas := 0
var _barra: Control
var _campo: LineEdit
var _segura := 0.0            ## botao apertado repete
var _sentido := 0
var _arrasta := false

func montar(nome: String, inicial: float, de: float, ate: float, passo: float, mostra := 1.0, casas := 0) -> void:
	_min = de
	_max = ate
	_passo = passo
	_mostra = mostra
	_casas = casas
	add_theme_constant_override("separation", 10)
	var l := Estilo.rotulo(nome, 22)
	l.custom_minimum_size.x = 300
	add_child(l)
	add_child(_botao("−", -1))
	_barra = Control.new()
	_barra.custom_minimum_size = Vector2(250, 34)
	_barra.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	_barra.draw.connect(_desenhar)
	_barra.gui_input.connect(_mexer)
	add_child(_barra)
	add_child(_botao("+", 1))
	_campo = LineEdit.new()
	_campo.custom_minimum_size = Vector2(84, 34)
	_campo.alignment = HORIZONTAL_ALIGNMENT_CENTER
	_campo.max_length = 5
	_campo.select_all_on_focus = true
	_campo.context_menu_enabled = false
	Estilo.campo(_campo)
	_campo.text_submitted.connect(func(_t: String) -> void: _campo.release_focus())
	_campo.focus_exited.connect(_ler_campo)
	add_child(_campo)
	por(inicial, false)

func _botao(t: String, lado: int) -> Button:
	var b := Button.new()
	b.text = t
	b.custom_minimum_size = Vector2(36, 34)
	Estilo.botao(b, 26, true)
	b.button_down.connect(func() -> void:
		_sentido = lado
		_segura = 0.38
		por(valor + _passo * lado))
	b.button_up.connect(func() -> void: _sentido = 0)
	return b

func _process(delta: float) -> void:
	if _sentido == 0:
		return
	_segura -= delta / maxf(Engine.time_scale, 0.001)
	if _segura <= 0.0:
		_segura = 0.055
		por(valor + _passo * _sentido)

func por(v: float, avisa := true) -> void:
	valor = clampf(snappedf(v, _passo * 0.01 if _casas > 0 else 0.01), _min, _max)
	if not _campo.has_focus():
		_campo.text = _escrito()
	_barra.queue_redraw()
	if avisa:
		mudou.emit(valor)

func _escrito() -> String:
	return String.num(valor * _mostra, _casas).pad_decimals(_casas)

func _ler_campo() -> void:
	var t := _campo.text.strip_edges().replace(",", ".")
	if t.is_valid_float():
		por(t.to_float() / _mostra)
	_campo.text = _escrito()

func _mexer(e: InputEvent) -> void:
	if e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_LEFT:
			_arrasta = e.pressed
		elif e.pressed and e.button_index == MOUSE_BUTTON_WHEEL_UP:
			por(valor + _passo)
		elif e.pressed and e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			por(valor - _passo)
	if _arrasta and e is InputEventMouse:
		var u := clampf((e as InputEventMouse).position.x / _barra.size.x, 0.0, 1.0)
		por(snappedf(lerpf(_min, _max, u), _passo))

func _desenhar() -> void:
	var t := _barra.size
	var u := (valor - _min) / (_max - _min)
	var y := t.y * 0.5
	_barra.draw_line(Vector2(0, y), Vector2(t.x, y), Color(Estilo.PAPEL, 0.28), 2.0)
	for i in 11:
		var x := t.x * i / 10.0
		_barra.draw_line(Vector2(x, y - 4), Vector2(x, y + 4), Color(Estilo.PAPEL, 0.28), 1.0)
	_barra.draw_line(Vector2(0, y), Vector2(t.x * u, y), Estilo.PAPEL, 3.0)
	_barra.draw_rect(Rect2(t.x * u - 4, y - 11, 8, 22), Estilo.VERMELHO)
