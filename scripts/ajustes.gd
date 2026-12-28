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

const LISTA := ["sensibilidade", "volume", "volume_trilha", "volume_chuva", "brilho", "qualidade", "desfoque", "inverter", "tela_cheia", "mostrar_fps"]

func _enter_tree() -> void:
	_acao("frente", [KEY_W, KEY_UP])
	_acao("tras", [KEY_S, KEY_DOWN])
	_acao("esquerda", [KEY_A, KEY_LEFT])
	_acao("direita", [KEY_D, KEY_RIGHT])
	_acao("atirar", [], [MOUSE_BUTTON_LEFT])
	_acao("mergulhar", [KEY_CTRL], [MOUSE_BUTTON_RIGHT])
	_acao("camera_lenta", [KEY_SHIFT], [MOUSE_BUTTON_MIDDLE])
	_acao("rolar", [KEY_SPACE])
	_acao("recarregar", [KEY_R])
	_acao("cafe", [KEY_F])
	_acao("trocar_ombro", [KEY_V])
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
