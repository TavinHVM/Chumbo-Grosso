class_name Quadrinho
extends Control
## Pagina de quadrinho entre as fases. Cada clique revela um quadro; Esc pula tudo.

const PASTA := "res://assets/quadrinhos/"
const FALAS := "res://assets/vozes/"
## nome: [cena que vem depois, paginas]. Os quadros e as tiras de cada pagina vem de assets/textos/quadrinhos.json
const HISTORIAS := {
	"abertura": ["res://cenas/boteco.tscn", ["A1", "A2", "A3"]],
	"lacre": ["res://cenas/estacao.tscn", ["L"]],
	"hotel": ["res://cenas/hotel.tscn", ["F", "C"]],
	"frigorifico": ["res://cenas/frigorifico.tscn", ["O", "D"]],
	"praca": ["res://cenas/praca.tscn", ["E"]],
	"secretaria": ["res://cenas/secretaria.tscn", ["G"]],
	"galeria": ["res://cenas/galeria.tscn", ["H"]],
	"fim": ["", ["Z1", "Z2"]],
}
## como cada pagina divide a folha: [x, y, largura, altura] em fracao
const MOLDES := {
	"A1": [[0, 0, 0.6, 0.47], [0.61, 0, 0.39, 0.47], [0, 0.49, 0.4, 0.51], [0.41, 0.49, 0.22, 0.51], [0.64, 0.49, 0.36, 0.51]],
	"A2": [[0, 0, 0.36, 0.44], [0.37, 0, 0.63, 0.44], [0, 0.46, 0.38, 0.54], [0.39, 0.46, 0.27, 0.54], [0.67, 0.46, 0.33, 0.54]],
	"A3": [[0, 0, 0.44, 0.5], [0.45, 0, 0.55, 0.36], [0, 0.52, 0.44, 0.48], [0.45, 0.38, 0.55, 0.62]],
	"L": [[0, 0, 0.36, 0.48], [0.37, 0, 0.63, 0.48], [0, 0.5, 0.42, 0.5], [0.43, 0.5, 0.22, 0.5], [0.66, 0.5, 0.34, 0.5]],
	"F": [[0, 0, 0.6, 0.52], [0.61, 0, 0.39, 0.52], [0, 0.54, 0.4, 0.46], [0.41, 0.54, 0.59, 0.46]],
	"C": [[0, 0, 0.46, 0.36], [0.47, 0, 0.53, 0.36], [0, 0.38, 0.58, 0.35], [0.59, 0.38, 0.41, 0.35], [0, 0.75, 0.62, 0.25], [0.63, 0.75, 0.37, 0.25]],
	"O": [[0, 0, 0.42, 0.56], [0.43, 0, 0.57, 0.4], [0.43, 0.42, 0.57, 0.58], [0, 0.58, 0.42, 0.42]],
	"D": [[0, 0, 0.5, 0.45], [0.51, 0, 0.49, 0.45], [0, 0.47, 0.24, 0.53], [0.25, 0.47, 0.25, 0.53], [0.51, 0.47, 0.28, 0.53], [0.8, 0.47, 0.2, 0.53]],
	"E": [[0, 0, 0.45, 0.46], [0.46, 0, 0.54, 0.46], [0, 0.48, 0.32, 0.52], [0.33, 0.48, 0.24, 0.52], [0.58, 0.48, 0.42, 0.52]],
	"G": [[0, 0, 0.36, 0.5], [0.37, 0, 0.27, 0.5], [0.65, 0, 0.35, 0.5], [0, 0.52, 0.42, 0.48], [0.43, 0.52, 0.57, 0.48]],
	"H": [[0, 0, 0.45, 0.5], [0.46, 0, 0.54, 0.5], [0, 0.52, 0.56, 0.48], [0.57, 0.52, 0.43, 0.48]],
	"Z1": [[0, 0, 0.42, 0.5], [0.43, 0, 0.57, 0.5], [0, 0.52, 0.28, 0.48], [0.29, 0.52, 0.27, 0.48], [0.57, 0.52, 0.43, 0.48]],
	"Z2": [[0, 0, 0.34, 0.42], [0.35, 0, 0.65, 0.42], [0, 0.44, 0.38, 0.56], [0.39, 0.44, 0.35, 0.56], [0.75, 0.44, 0.25, 0.56]],
}
## quadro em que a tira de cima taparia o rosto ou o papel: a unica legenda desce
const EMBAIXO := ["c2", "c6", "g3", "l4", "z7", "z6", "z9"]
const TEXTOS := "res://assets/textos/quadrinhos.json"

static var qual := "abertura"

var _impressao := ShaderMaterial.new()
var _registro: Control
var _pagina: Control
var _quadros: Array[Control] = []
var _vez := -1
var _saindo := false
var _folha := 0
var _textos: Dictionary
var _virando := false
var _relogio := 0.0

static func abrir(arvore: SceneTree, nome: String) -> void:
	qual = nome
	arvore.change_scene_to_file("res://cenas/quadrinho.tscn")

func _ready() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	Tempo.zerar()
	_impressao.shader = preload("res://shaders/impressao.gdshader")
	Som.musica_do_menu(true)
	var fundo := ColorRect.new()
	fundo.color = Color("0e0c0b")
	add_child(fundo)
	fundo.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_pagina = Control.new()
	add_child(_pagina)
	_registro = Control.new()
	_registro.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_registro)
	_registro.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_registro.draw.connect(_desenhar_registro)
	_textos = JSON.parse_string(FileAccess.get_file_as_string(TEXTOS))
	_montar_folha()
	var dica := Estilo.rotulo("Clique pra continuar     Esc pula", 16, Color(Estilo.PAPEL, 0.74))
	add_child(dica)
	dica.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	dica.offset_left = -330
	dica.offset_top = -34
	resized.connect(_arrumar)
	_arrumar()
	_proximo.call_deferred()

func _montar_folha() -> void:
	for q in _quadros:
		q.queue_free()
	_quadros.clear()
	_vez = -1
	var nome: String = HISTORIAS[qual][1][_folha]
	var quadros: Array = _textos[nome]
	for i in mini(quadros.size(), (MOLDES[nome] as Array).size()):
		_quadros.append(_quadro(quadros[i], MOLDES[nome][i]))

func _quadro(q: Dictionary, r: Array) -> Control:
	var c := Control.new()
	c.clip_contents = true
	c.set_meta("lugar", Rect2(r[0], r[1], r[2], r[3]))
	c.modulate.a = 0.0
	var t := TextureRect.new()
	t.material = _impressao
	if ResourceLoader.exists(PASTA + q["q"] + ".jpg"):
		t.texture = load(PASTA + q["q"] + ".jpg")
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	c.add_child(t)
	t.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var tiras: Array = q["t"]
	for i in tiras.size():
		var texto: String = tiras[i]
		# quem fala em voz alta ganha balao claro; pensamento vai no papel, creme do Guto e azul da Celine
		var nome := texto.get_slice(":", 0)
		var fala := texto.contains(": ") and nome == nome.to_upper() and nome.length() < 12
		var e := StyleBoxFlat.new()
		e.bg_color = Color("f4f0e6") if fala else Color("a9c0cf") if q["azul"] else Color("e4dac0")
		e.border_color = Color("16130f")
		e.set_border_width_all(2)
		if fala:
			e.set_corner_radius_all(10)
		e.shadow_color = Color(0, 0, 0, 0.45)
		e.shadow_size = 4
		e.shadow_offset = Vector2(2, 3)
		var p := Panel.new()
		p.add_theme_stylebox_override("panel", e)
		var l := Label.new()
		l.text = texto
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.clip_text = true
		l.add_theme_constant_override("line_spacing", 2)
		l.add_theme_font_override("font", Estilo.MAQUINA)
		l.add_theme_color_override("font_color", Color("1a1612"))
		p.add_child(l)
		l.position = Vector2(13, 7)
		# tira do tamanho do texto: umas trinta letras por linha, sem passar do quadro
		var larg := minf(0.92, (minf(texto.length(), 31.0) + 3.4) * 0.0116 / float(r[2]))
		# primeira tira em cima a esquerda, segunda embaixo a direita
		var cima: bool = i == 0 and not (tiras.size() == 1 and q["q"] in EMBAIXO)
		p.set_meta("lugar", Vector3(0.035 if cima else 0.965 - larg, 0.05 if cima else 1.0, larg))
		p.rotation = 0.0 if fala else [-0.008, 0.011][i % 2]
		p.modulate.a = 0.0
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
				# Define a largura antes de medir. Uma linha por letra podia deixar
				# a caixa interna com mais de mil pixels de altura.
				r_.size.x = w - 26
				var linhas := maxi(1, r_.get_line_count())
				var h := float(r_.get_line_height() * linhas + 2 * (linhas - 1))
				r_.size.y = h
				(p as Panel).size = Vector2(w, h + 17)
				(p as Panel).position = Vector2(l.x * c.size.x, minf(l.y * c.size.y, c.size.y - h - 28))

	_registro.queue_redraw()

func _desenhar_registro() -> void:
	if not _pagina or _quadros.is_empty():
		return
	# Marcas de registro no rodapé indicam os quadros já lidos.
	var origem := _pagina.position + Vector2(0, _pagina.size.y + 20)
	var folhas: int = HISTORIAS[qual][1].size()
	var x := origem.x
	if folhas > 1:
		_registro.draw_string(Estilo.MAQUINA, origem + Vector2(0, 9), "%d / %d" % [_folha + 1, folhas], HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color(Estilo.PAPEL, 0.84))
		x += 66
	for i in _quadros.size():
		var tinta := Color("b53a27") if i == _vez else Color("aa9e87") if i < _vez else Color("504a43")
		_registro.draw_rect(Rect2(x, origem.y, 23, 5), tinta)
		x += 28

func _proximo() -> void:
	if _saindo or _virando:
		return
	_vez += 1
	_registro.queue_redraw()
	if _vez >= _quadros.size():
		if _folha + 1 < (HISTORIAS[qual][1] as Array).size():
			_virar()
		else:
			_sair()
		return
	var c := _quadros[_vez]
	Som.tocar("papel", -8.0)
	var ditas: Array[String] = []
	var t := c.create_tween()
	t.tween_property(c, "modulate:a", 1.0, 0.45)
	for p in c.get_children():
		if p is Panel:
			t.tween_property(p, "modulate:a", 1.0, 0.35).set_delay(0.25)
			ditas.append((p.get_child(0) as Label).text)
	Som.vozes(ditas)

## Proxima folha da mesma historia
func _virar() -> void:
	_virando = true
	var t := create_tween()
	t.tween_property(_pagina, "modulate:a", 0.0, 0.35)
	await t.finished
	_folha += 1
	_montar_folha()
	_pagina.modulate.a = 1.0
	_arrumar()
	_virando = false
	_proximo()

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
	if cena != "" and not ResourceLoader.exists(cena):
		cena = ""
	Fase.marco = 0
	Fase.pular_menu = cena != ""
	get_tree().change_scene_to_file(cena if cena != "" else "res://cenas/boteco.tscn")
