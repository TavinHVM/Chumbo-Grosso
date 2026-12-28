extends Node
## Controles e preferencias do jogador (sensibilidade e volume), salvos no PC dele.

const ARQUIVO := "user://ajustes.cfg"

var sensibilidade := 1.0
var volume := 0.8
var volume_trilha := 0.6
var qualidade := 2          ## 0 leve, 1 medio, 2 bonito
var desfoque := true
var volume_chuva := 0.6
var brilho := 1.15
var inverter := false
var tela_cheia := true
var mostrar_fps := false

var resolucao := 0           ## posicao em RESOLUCOES
var esticar := true
var vsync := true
var limite_fps := 0          ## posicao em LIMITES
var escala_3d := 1.0
var suavizar := 2            ## 0 nada, 1 FXAA, 2 SMAA, 3 TAA, 4 MSAA 4x
var sombra := 2
var espelho := 3
var nevoa := true
var oclusao := true
var clarao := true
var granulado := 1.0
var cor_viva := 0.24
var visao := 62.0

const RESOLUCOES := [Vector2i.ZERO, Vector2i(1920, 1080), Vector2i(1600, 900), Vector2i(1280, 720), Vector2i(1440, 1080), Vector2i(1280, 960), Vector2i(1024, 768), Vector2i(800, 600), Vector2i(1280, 1024)]
const NOMES_RES := ["Do monitor", "1920x1080", "1600x900", "1280x720", "1440x1080 (4:3)", "1280x960 (4:3)", "1024x768 (4:3)", "800x600 (4:3)", "1280x1024 (5:4)"]
const LIMITES := [0, 30, 60, 75, 120, 144, 165, 240]
const NOMES_LIMITE := ["Sem limite", "30", "60", "75", "120", "144", "165", "240"]
## [escala, suavizar, sombra, espelho, nevoa, oclusao, clarao, desfoque]
const PACOTES := [[0.75, 1, 0, 1, false, false, true, false], [1.0, 2, 1, 2, true, false, true, false], [1.0, 2, 2, 3, true, true, true, true]]

const LISTA := ["sensibilidade", "volume", "volume_trilha", "volume_chuva", "brilho", "qualidade", "desfoque", "inverter", "tela_cheia", "mostrar_fps", "resolucao", "esticar", "vsync", "limite_fps", "escala_3d", "suavizar", "sombra", "espelho", "nevoa", "oclusao", "clarao", "granulado", "cor_viva", "visao"]

func pacote(n: int) -> void:
	qualidade = n
	if n < PACOTES.size():
		var p: Array = PACOTES[n]
		escala_3d = p[0]
		suavizar = p[1]
		sombra = p[2]
		espelho = p[3]
		nevoa = p[4]
		oclusao = p[5]
		clarao = p[6]
		desfoque = p[7]

func _enter_tree() -> void:
	_acao("frente", [KEY_W, KEY_UP])
	_acao("tras", [KEY_S, KEY_DOWN])
	_acao("esquerda", [KEY_A, KEY_LEFT])
	_acao("direita", [KEY_D, KEY_RIGHT])
	_acao("atirar", [], [MOUSE_BUTTON_LEFT])
	_acao("mergulhar", [KEY_CTRL], [MOUSE_BUTTON_RIGHT])
	_acao("camera_lenta", [KEY_ALT], [MOUSE_BUTTON_MIDDLE])
	_acao("rolar", [KEY_SPACE])
	_acao("recarregar", [KEY_R])
	_acao("cafe", [KEY_F])
	_acao("trocar_ombro", [KEY_V])
	_acao("luneta", [KEY_C])
	_acao("bater", [KEY_E])
	_acao("guardar", [KEY_H])
	_acao("rodela", [KEY_Q, KEY_TAB])
	_acao("proxima_arma", [], [MOUSE_BUTTON_WHEEL_DOWN])
	_acao("arma_anterior", [], [MOUSE_BUTTON_WHEEL_UP])
	for i in 6:
		_acao("arma_%d" % (i + 1), [KEY_1 + i])
	_acao("pausar", [KEY_ESCAPE, KEY_P])
	_carregar()

func _acao(nome: String, teclas: Array, botoes: Array = []) -> void:
	InputMap.add_action(nome)
	for t: Key in teclas:
		var e := InputEventKey.new()
		e.physical_keycode = t
		InputMap.action_add_event(nome, e)
	for b: MouseButton in botoes:
		var e := InputEventMouseButton.new()
		e.button_index = b
		InputMap.action_add_event(nome, e)

func _carregar() -> void:
	var c := ConfigFile.new()
	if c.load(ARQUIVO) == OK:
		for n: String in LISTA:
			set(n, c.get_value("jogo", n, get(n)))

func salvar() -> void:
	var c := ConfigFile.new()
	for n: String in LISTA:
		c.set_value("jogo", n, get(n))
	c.save(ARQUIVO)

func _ready() -> void:
	aplicar_janela()

func aplicar_janela() -> void:
	if OS.has_feature("web") or DisplayServer.get_name() == "headless" or OS.has_environment("SEM_TELA_CHEIA"):
		return
	var quer := DisplayServer.WINDOW_MODE_FULLSCREEN if tela_cheia else DisplayServer.WINDOW_MODE_WINDOWED
	if DisplayServer.window_get_mode() != quer:
		DisplayServer.window_set_mode(quer)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED if vsync else DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = LIMITES[clampi(limite_fps, 0, LIMITES.size() - 1)]
	aplicar_resolucao()

## Resolucao menor que a do monitor: desenha no tamanho pedido e estica (ou poe tarja) pra encher a tela
func aplicar_resolucao() -> void:
	var w := get_window()
	var r: Vector2i = RESOLUCOES[clampi(resolucao, 0, RESOLUCOES.size() - 1)]
	if r == Vector2i.ZERO:
		w.content_scale_mode = Window.CONTENT_SCALE_MODE_CANVAS_ITEMS
		w.content_scale_aspect = Window.CONTENT_SCALE_ASPECT_EXPAND
		w.content_scale_size = Vector2i(1600, 900)
		w.content_scale_factor = 1.0
		return
	if not tela_cheia:
		w.size = r
		w.move_to_center()
	w.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	w.content_scale_aspect = Window.CONTENT_SCALE_ASPECT_IGNORE if esticar else Window.CONTENT_SCALE_ASPECT_KEEP
	w.content_scale_size = r
	w.content_scale_factor = r.y / 900.0
