extends SceneTree
## FASE_MEDIR=boteco, SEM_TELA_CHEIA=1. Usar com --disable-vsync e sem --fixed-fps.
## Um processo por fase. O cronômetro mede o intervalo real entre entregas de quadros.

const AQUECER := 90
const AMOSTRA := 240

func _initialize() -> void:
	call_deferred("_medir")

func _medir() -> void:
	var nome := OS.get_environment("FASE_MEDIR")
	var cena := "res://cenas/%s.tscn" % nome
	if not nome.is_valid_identifier() or not ResourceLoader.exists(cena) or DisplayServer.get_name() == "headless":
		printerr("FALHA na seleção da fase ou da placa")
		quit(1)
		return
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	root.content_scale_aspect = Window.CONTENT_SCALE_ASPECT_KEEP
	root.content_scale_size = Vector2i(1920, 1080)
	root.content_scale_factor = 1.0
	Engine.max_fps = 0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var ajustes := root.get_node("Ajustes")
	var grafico := root.get_node("Grafico")
	ajustes.pacote(2)
	load("res://scripts/fase.gd").pular_menu = true
	var partida := Time.get_ticks_usec()
	if change_scene_to_file(cena) != OK:
		printerr("FALHA ao abrir ", nome)
		quit(1)
		return
	await scene_changed
	var jogador: Node = current_scene.get("jogador")
	while not jogador.get("ativo"):
		if Time.get_ticks_usec()-partida > 60000000:
			printerr("FALHA ao assumir o controle em ", nome)
			quit(1)
			return
		await process_frame
	await RenderingServer.frame_post_draw
	print("CARREGOU %s %.3f s %s %s %s" % [nome, (Time.get_ticks_usec()-partida)*0.000001, RenderingServer.get_video_adapter_name(), RenderingServer.get_current_rendering_method(), root.get_texture().get_size()])
	# Protege a posição inicial, sem suspender a simulação, as luzes e a chuva.
	var inicio: Vector3 = jogador.get("global_position")
	for nivel: int in [2, 1, 0]:
		ajustes.pacote(nivel)
		grafico.aplicar()
		var tempos := PackedInt64Array()
		var anterior := 0
		var quadro := 0
		var soma := 0
		for i in AQUECER+AMOSTRA:
			jogador.set("ativo", false)
			jogador.set("vida", 100)
			jogador.set("global_position", inicio)
			await RenderingServer.frame_post_draw
			var agora := Time.get_ticks_usec()
			if i == AQUECER-1:
				quadro = Engine.get_frames_drawn()
			if i >= AQUECER:
				tempos.append(agora-anterior)
				soma += agora-anterior
			anterior = agora
		if Engine.get_frames_drawn()-quadro != AMOSTRA:
			printerr("FALHA na contagem dos quadros")
			quit(1)
			return
		tempos.sort()
		print("AMOSTRA %s %d %.1f fps p95 %.2f ms escala %.2f desenhos %d" % [nome, nivel, 1000000.0*AMOSTRA/soma, tempos[ceili(0.95*AMOSTRA)-1]*0.001, root.scaling_3d_scale, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)])
	# Deixa o servidor de áudio descartar os últimos canais antes de encerrar.
	await process_frame
	unload_current_scene()
	for tipo: String in ["AudioStreamPlayer", "AudioStreamPlayer3D"]:
		for canal: Node in root.find_children("*", tipo, true, false):
			canal.call("stop")
	await create_timer(0.2, true, false, true).timeout
	quit()
