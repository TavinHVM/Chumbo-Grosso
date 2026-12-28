class_name Quadrinho
extends Control
## Pagina de quadrinho entre as fases. Cada clique revela um quadro; Esc pula tudo.

const PASTA := "res://assets/quadrinhos/"
const FALAS := "res://assets/vozes/"
## nome: [cena que vem depois, [ [imagem, x, y, largura, altura, [ [texto, x, y, largura da tira] ... ] ] ... ]]; medidas em fracao da pagina 16:9
const HISTORIAS := {
	"abertura": ["res://cenas/boteco.tscn", [
		["a1", 0.0, 0.0, 0.42, 0.55, [["Duas e meia da manhã,\no telefone tocou.", 0.04, 0.06, 0.62]]],
		["a2", 0.43, 0.0, 0.57, 0.36, [["Era o Tonho.", 0.03, 0.08, 0.27], ["Vinte anos de bar e ele nunca me ligou.", 0.52, 0.74, 0.45]]],
		["a3", 0.43, 0.38, 0.57, 0.62, [["Me chamou pra tomar um café.\nDesligou antes de eu perguntar o que era.", 0.03, 0.05, 0.52]]],
		["a4", 0.0, 0.57, 0.42, 0.43, [["Vesti o casaco do meu irmão\ne fui armado.", 0.05, 0.72, 0.72]]]]],
	"lacre": ["res://cenas/estacao.tscn", [
		["l1", 0.0, 0.0, 0.36, 0.5, [["Lacre de chumbo.\nNúmero 4471.", 0.05, 0.05, 0.52]]],
		["l2", 0.37, 0.0, 0.63, 0.5, [["Dezessete anos de posto fiscal, fechando baú de caminhão.", 0.02, 0.05, 0.39], ["Nunca perguntei o que ia dentro.", 0.6, 0.8, 0.38]]],
		["l3", 0.0, 0.52, 0.55, 0.48, [["Esse aqui eu fechei em dezembro de 88. O motorista era o Cido, meu irmão caçula.", 0.03, 0.06, 0.62], ["Acharam o caminhão no fundo de uma pedreira.", 0.44, 0.8, 0.53]]],
		["l4", 0.56, 0.52, 0.44, 0.48, [["Junto do lacre tinha um canhoto.\nESTAÇÃO, ARMAZÉM 2.", 0.04, 0.80, 0.80]]]]],
	"finado": ["", [
		["f1", 0.0, 0.0, 0.6, 0.52, [["Caroço em saco de quilo, com lacre de chumbo na boca.", 0.03, 0.06, 0.5], ["Cada um com um número meu.", 0.62, 0.82, 0.35]]],
		["f2", 0.61, 0.0, 0.39, 0.52, [["Eu fechava porta sem olhar dentro.\nAlguém reparou.", 0.05, 0.80, 0.9]]],
		["f3", 0.0, 0.54, 0.4, 0.46, [["No caderno, o Finado assinava com um F de perna comprida.", 0.05, 0.06, 0.82]]],
		["f4", 0.41, 0.54, 0.59, 0.46, [["Eu conhecia aquela perna.", 0.03, 0.07, 0.42], ["Ela assinava os bilhetes que o meu irmão me deixava na geladeira.", 0.42, 0.76, 0.55]]]]],
}

static var qual := "abertura"

var _pagina: Control
var _quadros: Array[Control] = []
var _vez := -1
var _saindo := false
var _relogio := 0.0

static func abrir(arvore: SceneTree, nome: String) -> void:
	qual = nome
	arvore.change_scene_to_file("res://cenas/quadrinho.tscn")

func _ready() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	Tempo.zerar()
	Som.ambiente()
	var fundo := ColorRect.new()
	fundo.color = Color(0.016, 0.016, 0.019)
	add_child(fundo)
	fundo.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_pagina = Control.new()
	add_child(_pagina)
	for q: Array in HISTORIAS[qual][1]:
		_quadros.append(_quadro(q))
	var dica := Estilo.rotulo("clique pra continuar     Esc pula", 16, Color(Estilo.PAPEL, 0.4))
	add_child(dica)
	dica.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	dica.offset_left = -330
	dica.offset_top = -30
	resized.connect(_arrumar)
	_arrumar()
	_proximo.call_deferred()

func _quadro(q: Array) -> Control:
	var c := Control.new()
	c.clip_contents = true
	c.set_meta("lugar", Rect2(q[1], q[2], q[3], q[4]))
	c.modulate.a = 0.0
	var t := TextureRect.new()
	t.texture = load(PASTA + q[0] + ".jpg")
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	c.add_child(t)
	t.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var giro := 0
	for f: Array in q[5]:
		var p := Panel.new()
		var e := StyleBoxFlat.new()
		e.bg_color = Color("e4dac0")
		e.border_color = Color("16130f")
		e.set_border_width_all(2)
		e.content_margin_left = 13; e.content_margin_right = 13
		e.content_margin_top = 7; e.content_margin_bottom = 8
		e.shadow_color = Color(0, 0, 0, 0.45)
		e.shadow_size = 5
		p.add_theme_stylebox_override("panel", e)
		var l := Label.new()
		l.text = f[0]
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.add_theme_font_override("font", Estilo.MAQUINA)
		l.add_theme_color_override("font_color", Color("1a1612"))
		p.add_child(l)
		l.position = Vector2(13, 7)
		p.set_meta("lugar", Vector3(f[1], f[2], f[3]))
		p.rotation = [-0.008, 0.011, -0.013][giro % 3]
		p.modulate.a = 0.0
		giro += 1
		c.add_child(p)
	_pagina.add_child(c)
	return c

func _arrumar() -> void:
	var m := size - Vector2(56, 76)
	var larg := minf(m.x, m.y * 16.0 / 9.0)
	var t := Vector2(larg, larg * 9.0 / 16.0)
	_pagina.size = t
	_pagina.position = Vector2((size.x - t.x) * 0.5, 26)
	for c in _quadros:
		var r: Rect2 = c.get_meta("lugar")
		c.position = r.position * t
		c.size = r.size * t
		(c.get_child(0) as Control).pivot_offset = c.size * 0.5
		for p in c.get_children():
			if p is Panel:
				var l: Vector3 = p.get_meta("lugar")
				var w := c.size.x * l.z
				# a letra cresce junto com a pagina, e a altura da caixa sai do texto ja quebrado
				var letra := maxi(14, roundi(21.0 * t.y / 644.0))
				var r_ := p.get_child(0) as Label
				r_.add_theme_font_size_override("font_size", letra)
				var h := Estilo.MAQUINA.get_multiline_string_size(r_.text, HORIZONTAL_ALIGNMENT_LEFT, w - 26, letra, -1, TextServer.BREAK_MANDATORY | TextServer.BREAK_WORD_BOUND | TextServer.BREAK_ADAPTIVE).y + (r_.text.count("\n") + 1) * 3
				r_.size = Vector2(w - 26, h)
				(p as Panel).size = Vector2(w, h + 17)
				(p as Panel).position = Vector2(l.x * c.size.x, minf(l.y * c.size.y, c.size.y - h - 28))

func _proximo() -> void:
	if _saindo:
		return
	_vez += 1
	if _vez >= _quadros.size():
		_sair()
		return
	var c := _quadros[_vez]
	Som.tocar("papel", -8.0)
	var t := c.create_tween()
	t.tween_property(c, "modulate:a", 1.0, 0.45)
	for p in c.get_children():
		if p is Panel:
			t.tween_property(p, "modulate:a", 1.0, 0.35).set_delay(0.25)

func _process(delta: float) -> void:
	_relogio += delta
	# o quadro da vez respira: a imagem chega bem devagar perto de quem le
	for i in _quadros.size():
		if i <= _vez:
			var im := _quadros[i].get_child(0) as Control
			im.scale = im.scale.lerp(Vector2.ONE * 1.06, 1.0 - exp(-0.12 * delta))

func _input(e: InputEvent) -> void:
	if e.is_action_pressed("pausar"):
		_sair()
	elif e.is_pressed() and not e.is_echo() and (e is InputEventMouseButton and (e as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT or e is InputEventKey):
		_proximo()

func _sair() -> void:
	if _saindo:
		return
	_saindo = true
	var t := create_tween()
	t.tween_property(self, "modulate", Color.BLACK, 0.7)
	await t.finished
	var cena: String = HISTORIAS[qual][0]
	Fase.marco = 0
	Fase.pular_menu = cena != ""
	get_tree().change_scene_to_file(cena if cena != "" else "res://cenas/boteco.tscn")
