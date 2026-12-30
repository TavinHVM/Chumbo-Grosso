extends SceneTree
## Onde vai o desenho: esconde uma familia de cada vez e mede. FASE_MEDIR=hotel
func _initialize() -> void:
	call_deferred("_medir")

func _amostra(nome: String, j: Node, onde: Vector3) -> void:
	var t := PackedInt64Array()
	var antes := 0
	for i in 150:
		j.set("ativo", false)
		j.set("vida", 100)
		j.set("global_position", onde)
		await RenderingServer.frame_post_draw
		var agora := Time.get_ticks_usec()
		if i > 60:
			t.append(agora - antes)
		antes = agora
	t.sort()
	print("%-28s %6.2f ms  desenhos %d  cpu %.2f gpu %.2f" % [nome, t[t.size() / 2] * 0.001, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
		RenderingServer.viewport_get_measured_render_time_cpu(root.get_viewport_rid()) + RenderingServer.get_frame_setup_time_cpu(), RenderingServer.viewport_get_measured_render_time_gpu(root.get_viewport_rid())])

func _medir() -> void:
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	root.content_scale_size = Vector2i(1920, 1080)
	Engine.max_fps = 0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true)
	root.get_node("Ajustes").pacote(1)
	load("res://scripts/fase.gd").pular_menu = true
	change_scene_to_file("res://cenas/%s.tscn" % OS.get_environment("FASE_MEDIR"))
	await scene_changed
	var j: Node = current_scene.get("jogador")
	while not j.get("ativo"):
		await process_frame
	var onde: Vector3 = j.get("global_position")
	if OS.get_environment("ONDE") != "":
		var p := OS.get_environment("ONDE").split_floats(",")
		onde = Vector3(p[0], p[1], p[2])
	await _amostra("tudo", j, onde)
	var c := current_scene
	var luzes := c.find_children("*", "Light3D", true, false)
	var com := luzes.filter(func(l: Light3D) -> bool: return l.shadow_enabled and l.is_visible_in_tree())
	print("luzes acesas ", luzes.filter(func(l: Light3D) -> bool: return l.is_visible_in_tree()).size(), " com sombra ", com.size())
	c.set_process(false)
	for l: Light3D in com:
		l.shadow_enabled = false
	await _amostra("sem sombra", j, onde)
	for l: Light3D in com:
		l.shadow_enabled = true
	for tipo: String in ["DirectionalLight3D", "SpotLight3D", "OmniLight3D"]:
		var so := com.filter(func(l: Light3D) -> bool: return l.is_class(tipo))
		for l: Light3D in so:
			l.shadow_enabled = false
		await _amostra("sem sombra de %s (%d)" % [tipo.left(4), so.size()], j, onde)
		for l: Light3D in so:
			l.shadow_enabled = true
	for par: Array in [["Objeto", "sem objetos"], ["Boneco", "sem gente"], ["GPUParticles3D", "sem particula"], ["Decal", "sem decalque"], ["ReflectionProbe", "sem sonda"]]:
		var ns := c.find_children("*", par[0], true, false).filter(func(n: Node3D) -> bool: return n.visible)
		for n: Node3D in ns:
			n.visible = false
		await _amostra("%s (%d)" % [par[1], ns.size()], j, onde)
		for n: Node3D in ns:
			if is_instance_valid(n):
				n.visible = true
	var ms := c.find_children("fixo_*", "MeshInstance3D", true, false).filter(func(n: Node3D) -> bool: return n.visible)
	for n: Node3D in ms:
		n.visible = false
	await _amostra("sem cenario (%d)" % ms.size(), j, onde)
	for n: Node3D in ms:
		n.visible = true
	for v: SubViewport in root.find_children("*", "SubViewport", true, false):
		v.render_target_update_mode = SubViewport.UPDATE_DISABLED
	await _amostra("sem espelho", j, onde)
	quit()
