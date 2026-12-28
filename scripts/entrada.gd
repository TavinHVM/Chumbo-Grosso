extends Control
## Primeira tela: aparece na hora e carrega o jogo por tras, pra janela nao ficar congelada.

const CENA := "res://cenas/boteco.tscn"
const PASTAS := ["res://assets/gente/", "res://assets/gente/tex/", "res://assets/texturas/", "res://assets/sons/"]

var _fila: PackedStringArray = []
var _guarda: Array[Resource] = []       ## segura os recursos vivos ate a cena usar
var _barra: ColorRect

func _ready() -> void:
	var fundo := ColorRect.new()
	var noite := ShaderMaterial.new()
	noite.shader = preload("res://shaders/madrugada.gdshader")
	fundo.material = noite
	fundo.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(fundo)
	var titulo := TextureRect.new()
	titulo.texture = preload("res://assets/interface/titulo.png")
	titulo.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	titulo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	add_child(titulo)
	titulo.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	titulo.anchor_top = 0.2
	titulo.anchor_bottom = 0.54
	var frase := Estilo.rotulo("O Tonho está abrindo o bar...", 26, Estilo.PAPEL)
	add_child(frase)
	frase.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	frase.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	frase.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	frase.anchor_top = 0.57
	frase.anchor_bottom = 0.66
	var trilho := ColorRect.new()
	trilho.color = Color("4c3c34")
	add_child(trilho)
	trilho.anchor_top = 0.685
	trilho.anchor_bottom = 0.685
	trilho.anchor_left = 0.38
	trilho.anchor_right = 0.62
	trilho.offset_bottom = 4
	_barra = ColorRect.new()
	_barra.color = Color("c93821")
	trilho.add_child(_barra)
	_barra.anchor_bottom = 1.0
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
	_barra.anchor_right = _guarda.size() / maxf(total, 1.0)
	if _fila.is_empty():
		set_process(false)
		Grafico.set_meta("recursos", _guarda)
		get_tree().change_scene_to_file(CENA)
