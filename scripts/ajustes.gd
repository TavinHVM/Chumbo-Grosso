extends Node
## Controles e preferencias do jogador (sensibilidade e volume), salvos no PC dele.

const ARQUIVO := "user://ajustes.cfg"

var sensibilidade := 1.0
var volume := 0.8
var volume_trilha := 0.6
var qualidade := 2          ## 0 leve, 1 medio, 2 bonito
var desfoque := true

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
		sensibilidade = c.get_value("jogo", "sensibilidade", sensibilidade)
		volume = c.get_value("jogo", "volume", volume)
		volume_trilha = c.get_value("jogo", "volume_trilha", volume_trilha)
		qualidade = c.get_value("jogo", "qualidade", qualidade)
		desfoque = c.get_value("jogo", "desfoque", desfoque)

func salvar() -> void:
	var c := ConfigFile.new()
	c.set_value("jogo", "sensibilidade", sensibilidade)
	c.set_value("jogo", "volume", volume)
	c.set_value("jogo", "volume_trilha", volume_trilha)
	c.set_value("jogo", "qualidade", qualidade)
	c.set_value("jogo", "desfoque", desfoque)
	c.save(ARQUIVO)
