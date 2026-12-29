extends Node
## Controles e preferencias do jogador (sensibilidade e volume), salvos no PC dele.

const ARQUIVO := "user://ajustes.cfg"

var sensibilidade := 1.0
var volume := 0.8
var volume_trilha := 0.6
var qualidade := 2          ## 0 leve, 1 medio, 2 bonito
var desfoque := true
var volume_chuva := 0.6
var brilho := 1.0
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
var cor_viva := 0.75
var visao := 62.0

const RESOLUCOES := [Vector2i.ZERO, Vector2i(1920, 1080), Vector2i(1600, 900), Vector2i(1280, 720), Vector2i(1440, 1080), Vector2i(1280, 960), Vector2i(1024, 768), Vector2i(800, 600), Vector2i(1280, 1024)]
const NOMES_RES := ["Do monitor", "1920x1080", "1600x900", "1280x720", "1440x1080 (4:3)", "1280x960 (4:3)", "1024x768 (4:3)", "800x600 (4:3)", "1280x1024 (5:4)"]
const LIMITES := [0, 30, 60, 75, 120, 144, 165, 240]
const NOMES_LIMITE := ["Sem limite", "30", "60", "75", "120", "144", "165", "240"]
## [escala, suavizar, sombra, espelho, nevoa, oclusao, clarao, desfoque]
const PACOTES := [[0.75, 1, 0, 1, false, false, true, false], [1.0, 2, 1, 2, true, false, true, false], [1.0, 2, 2, 3, true, true, true, true]]

const VERSAO := 2
const REFEITOS := ["brilho", "cor_viva", "granulado"]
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

## Tudo que da pra trocar de tecla, na ordem do menu: [acao, o que faz, tecla de fabrica (numero de tecla, ou botao do mouse com sinal de menos)]
const COMANDOS := [
	["frente", "Andar pra frente", KEY_W], ["tras", "Andar pra trás", KEY_S], ["esquerda", "Andar pra esquerda", KEY_A], ["direita", "Andar pra direita", KEY_D],
	["atirar", "Atirar", -MOUSE_BUTTON_LEFT], ["camera_lenta", "Câmera lenta", -MOUSE_BUTTON_RIGHT], ["mergulhar", "Mergulhar atirando", KEY_ALT],
	["rolar", "Pular. Andando, rola", KEY_SPACE], ["agachar", "Agachar (segurar)", KEY_CTRL], ["usar", "Usar, pegar, ler", KEY_E], ["bater", "Bater", KEY_F],
	["recarregar", "Recarregar", KEY_R], ["cafe", "Tomar café (vida)", KEY_G], ["luneta", "Olhar na luneta", KEY_C], ["guardar", "Guardar ou puxar a arma", KEY_H],
	["rodela", "Rodela de armas (segurar)", KEY_Q], ["trocar_ombro", "Trocar a câmera de ombro", KEY_V], ["pausar", "Pausar", KEY_ESCAPE],
]
var teclas := {}

func _enter_tree() -> void:
	for c: Array in COMANDOS:
		InputMap.add_action(c[0])
	for q: Array in [["proxima_arma", MOUSE_BUTTON_WHEEL_DOWN], ["arma_anterior", MOUSE_BUTTON_WHEEL_UP]]:
		_acao(q[0], [], [q[1]])
	for i in 6:
		_acao("arma_%d" % (i + 1), [KEY_1 + i])
	teclas_de_fabrica()
	_carregar()

func teclas_de_fabrica() -> void:
	for c: Array in COMANDOS:
		teclas[c[0]] = c[2]
		_ligar_tecla(c[0])

func _ligar_tecla(acao: String) -> void:
	InputMap.action_erase_events(acao)
	var t: int = teclas[acao]
	if t == 0:
		return
	if t < 0:
		var m := InputEventMouseButton.new()
		m.button_index = -t as MouseButton
		InputMap.action_add_event(acao, m)
		return
	var e := InputEventKey.new()
	e.physical_keycode = t as Key
	InputMap.action_add_event(acao, e)

## Troca a tecla de uma acao. Se outra ja usava, as duas trocam entre si
func por_tecla(acao: String, t: int) -> void:
	for a: String in teclas:
		if a != acao and teclas[a] == t:
			teclas[a] = teclas[acao]
			_ligar_tecla(a)
	teclas[acao] = t
	_ligar_tecla(acao)
	salvar()

func nome_da_tecla(acao: String) -> String:
	var t: int = teclas.get(acao, 0)
	if t == 0:
		return "(sem tecla)"
	if t < 0:
		return {1: "Botão esquerdo", 2: "Botão direito", 3: "Botão do meio", 8: "Botão lateral 1", 9: "Botão lateral 2"}.get(-t, "Botão %d" % -t)
	var visto := DisplayServer.keyboard_get_keycode_from_physical(t as Key) if DisplayServer.get_name() != "headless" else t
	return {KEY_SPACE: "Espaço", KEY_CTRL: "Ctrl", KEY_ALT: "Alt", KEY_SHIFT: "Shift", KEY_ESCAPE: "Esc", KEY_TAB: "Tab", KEY_ENTER: "Enter", KEY_BACKSPACE: "Apagar", KEY_CAPSLOCK: "Caps Lock"}.get(t, OS.get_keycode_string(visto))

func _acao(nome: String, tecs: Array, botoes: Array = []) -> void:
	InputMap.add_action(nome)
	for t: Key in tecs:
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
		var velho: int = c.get_value("jogo", "versao", 1)
		for n: String in LISTA:
			if velho < VERSAO and n in REFEITOS:
				continue      # a imagem mudou inteira: o numero antigo nao serve mais
			set(n, c.get_value("jogo", n, get(n)))
		for a: String in teclas:
			if c.has_section_key("teclas", a):
				teclas[a] = int(c.get_value("teclas", a))
				_ligar_tecla(a)

func salvar() -> void:
	var c := ConfigFile.new()
	c.set_value("jogo", "versao", VERSAO)
	for n: String in LISTA:
		c.set_value("jogo", n, get(n))
	for a: String in teclas:
		c.set_value("teclas", a, teclas[a])
	c.save(ARQUIVO)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().auto_accept_quit = false
	aplicar_janela()

## O motor congela de vez se o jogo fecha enquanto a placa ainda compila shader em segundo plano: na primeira abertura ou logo
## depois de mexer na qualidade. Por isso ninguem chama quit() direto; todo mundo passa por fechar(), que espera assentar.
const CONTAS := [RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_MESH, RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_SURFACE,
	RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_DRAW, RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_SPECIALIZATION]
var _compilados := 0
var _mudou := 0
var _fechando := false

func _process(_d: float) -> void:
	var n := 0
	for c: int in CONTAS:
		n += RenderingServer.get_rendering_info(c)
	if n != _compilados:
		_compilados = n
		_mudou = Time.get_ticks_msec()

func _notification(o_que: int) -> void:
	if o_que == NOTIFICATION_WM_CLOSE_REQUEST:
		fechar()

func fechar() -> void:
	if _fechando:
		return
	_fechando = true
	salvar()
	AudioServer.set_bus_mute(0, true)
	var folha := CanvasLayer.new()
	folha.layer = 128
	var preto := ColorRect.new()
	preto.color = Color.BLACK
	preto.set_anchors_preset(Control.PRESET_FULL_RECT)
	folha.add_child(preto)
	add_child(folha)
	get_tree().paused = true
	var comeco := Time.get_ticks_msec()
	while Time.get_ticks_msec() - _mudou < 2500:
		if Time.get_ticks_msec() - comeco > 20000:
			OS.kill(OS.get_process_id())      # vinte segundos e a placa nao parou: fecha na marra, sem congelar a tela do sujeito
		await get_tree().process_frame
	get_tree().quit()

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
