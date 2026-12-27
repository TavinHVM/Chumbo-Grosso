extends Control
## Primeira tela: aparece na hora e carrega o jogo por tras, pra janela nao ficar congelada.

const CENA := "res://cenas/boteco.tscn"
const PASTAS := ["res://assets/gente/", "res://assets/gente/tex/", "res://assets/texturas/", "res://assets/sons/"]

var _fila: PackedStringArray = []
var _guarda: Array[Resource] = []       ## segura os recursos vivos ate a cena usar
var _barra: ColorRect

func _ready() -> void:
	var fundo := ColorRect.new()
	fundo.color = Color(0.012, 0.012, 0.016)
	fundo.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(fundo)
	var l := Label.new()
	l.text = "O Tonho está abrindo o bar..."
	l.add_theme_font_override("font", load("res://assets/fontes/maquina.woff2"))
	l.add_theme_font_size_override("font_size", 26)
	l.add_theme_color_override("font_color", Color("e9dfc7"))
	l.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	add_child(l)
	_barra = ColorRect.new()
	_barra.color = Color("c4261d")
	_barra.anchor_top = 0.56
	_barra.anchor_bottom = 0.56
	_barra.anchor_left = 0.4
	_barra.anchor_right = 0.4
	_barra.offset_bottom = 3
	add_child(_barra)
	for p: String in PASTAS:
		for a in ResourceLoader.list_directory(p):
			if not a.ends_with("/") and not a.ends_with(".import"):
				_fila.append(p + a)
	_fila.append(CENA)
	for a in _fila:
		ResourceLoader.load_threaded_request(a)

func _process(_delta: float) -> void:
	while not _fila.is_empty():
		var e := ResourceLoader.load_threaded_get_status(_fila[0])
		if e == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			break
		if e == ResourceLoader.THREAD_LOAD_LOADED:
			_guarda.append(ResourceLoader.load_threaded_get(_fila[0]))
		_fila.remove_at(0)
	var total := float(_guarda.size() + _fila.size())
	_barra.anchor_right = 0.4 + 0.2 * _guarda.size() / maxf(total, 1.0)
	if _fila.is_empty():
		set_process(false)
		Grafico.set_meta("recursos", _guarda)
		get_tree().change_scene_to_file(CENA)
