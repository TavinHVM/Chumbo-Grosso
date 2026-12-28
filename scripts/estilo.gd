class_name Estilo
## Letras e botoes de todos os menus. Tudo papel, maquina de escrever e um vermelho so.

const TITULO := preload("res://assets/fontes/bebas.woff2")
const MAQUINA := preload("res://assets/fontes/maquina.woff2")
const PAPEL := Color("ded6c4")
const VERMELHO := Color("b3211a")

static func rotulo(t: String, tam: int, cor := PAPEL, fonte: Font = MAQUINA) -> Label:
	var l := Label.new()
	l.text = t
	l.add_theme_font_override("font", fonte)
	l.add_theme_font_size_override("font_size", tam)
	l.add_theme_color_override("font_color", cor)
	l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.75))
	l.add_theme_constant_override("outline_size", 6)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l

## Botao sem caixa: so a palavra. Aceso, ela fica branca e ganha um risco vermelho do lado.
static func botao(b: Button, tam: int, miudo := false) -> void:
	b.flat = true
	b.alignment = HORIZONTAL_ALIGNMENT_CENTER if miudo else HORIZONTAL_ALIGNMENT_LEFT
	b.add_theme_font_override("font", MAQUINA)
	b.add_theme_font_size_override("font_size", tam)
	b.add_theme_color_override("font_color", Color(PAPEL, 0.72))
	for n in ["font_hover_color", "font_focus_color", "font_pressed_color", "font_hover_pressed_color"]:
		b.add_theme_color_override(n, Color.WHITE)
	b.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.8))
	b.add_theme_constant_override("outline_size", 6)
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	var vazio := StyleBoxEmpty.new()
	vazio.content_margin_left = 4.0 if miudo else 22.0
	vazio.content_margin_right = 4.0
	for n in ["normal", "pressed", "disabled"]:
		b.add_theme_stylebox_override(n, vazio)
	var aceso := StyleBoxFlat.new()
	aceso.bg_color = Color.TRANSPARENT
	aceso.border_color = VERMELHO
	aceso.content_margin_left = vazio.content_margin_left
	aceso.content_margin_right = 4.0
	if miudo:
		aceso.border_width_bottom = 2
	else:
		aceso.border_width_left = 6
	for n in ["hover", "focus", "hover_pressed"]:
		b.add_theme_stylebox_override(n, aceso)
	b.mouse_entered.connect(func() -> void: Som.tocar("vazio", -22.0, 1.3))
	b.pressed.connect(func() -> void: Som.tocar("vazio", -12.0, 0.9))

static func campo(c: LineEdit) -> void:
	c.add_theme_font_override("font", MAQUINA)
	c.add_theme_font_size_override("font_size", 21)
	c.add_theme_color_override("font_color", PAPEL)
	c.add_theme_color_override("caret_color", VERMELHO)
	c.add_theme_color_override("selection_color", Color(VERMELHO, 0.6))
	var f := StyleBoxFlat.new()
	f.bg_color = Color(0, 0, 0, 0.45)
	f.border_color = Color(PAPEL, 0.35)
	f.border_width_bottom = 1
	f.set_content_margin_all(4)
	c.add_theme_stylebox_override("normal", f)
	var g := f.duplicate() as StyleBoxFlat
	g.border_color = VERMELHO
	g.border_width_bottom = 2
	c.add_theme_stylebox_override("focus", g)
