extends SceneTree
## Pra onde vai o tempo do processador: desliga uma turma de nos de cada vez. FASE_MEDIR=hotel
func _initialize() -> void:
	call_deferred("_medir")

func _amostra(nome: String, j: Node, onde: Vector3) -> void:
	var t := PackedInt64Array()
	var antes := 0
	var pr := 0.0
	var fi := 0.0
	for i in 160:
		j.set("ativo", false)
		j.set("vida", 100)
		j.set("global_position", onde)
		await RenderingServer.frame_post_draw
		var agora := Time.get_ticks_usec()
		if i > 40:
			t.append(agora - antes)
			pr += Performance.get_monitor(Performance.TIME_PROCESS)
			fi += Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS)
		antes = agora
	t.sort()
	print("%-34s %6.2f ms  quadro (process %.2f, fisica por passo %.2f)" % [nome, t[t.size() / 2] * 0.001, pr / t.size() * 1000.0, fi / t.size() * 1000.0])

func _medir() -> void:
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	root.content_scale_size = Vector2i(640, 360)
	Engine.max_fps = 0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	root.get_node("Ajustes").pacote(0)
	load("res://scripts/fase.gd").pular_menu = true
	change_scene_to_file("res://cenas/%s.tscn" % OS.get_environment("FASE_MEDIR"))
	await scene_changed
	var c := current_scene
	var j: Node = c.get("jogador")
	while not j.get("ativo"):
		await process_frame
	var onde: Vector3 = j.get("global_position")
	print("nos %d  gente %d  esqueletos %d  corpos rigidos %d  objetos %d" % [Performance.get_monitor(Performance.OBJECT_NODE_COUNT), c.find_children("*", "Boneco", true, false).size(),
		c.find_children("*", "Skeleton3D", true, false).size(), c.find_children("*", "RigidBody3D", true, false).size(), c.find_children("*", "Objeto", true, false).size()])
	await _amostra("tudo", j, onde)
	for par: Array in [["Boneco", "sem gente nenhuma"], ["Capanga", "capangas parados"], ["Travado", "travados parados"], ["Objeto", "objetos parados"], ["Porta", "portas paradas"], ["SkeletonModifier3D", "sem modificador de esqueleto"], ["AnimationTree", "sem arvore de animacao"], ["Tela", "sem tela"], ["Light3D", "sem luz"]]:
		var ns := c.find_children("*", par[0], true, false)
		var guarda := []
		for n: Node in ns:
			guarda.append([n.process_mode, n.get("active"), n.get("visible")])
			n.process_mode = Node.PROCESS_MODE_DISABLED
			if n is SkeletonModifier3D or n is AnimationTree:
				n.set("active", false)
			if n is Light3D or par[0] == "Boneco":
				n.set("visible", false)
		await _amostra("%s (%d)" % [par[1], ns.size()], j, onde)
		for i in ns.size():
			if is_instance_valid(ns[i]):
				ns[i].process_mode = guarda[i][0]
				if guarda[i][1] != null:
					ns[i].set("active", guarda[i][1])
				if guarda[i][2] != null:
					ns[i].set("visible", guarda[i][2])
	c.visible = false
	await _amostra("nada pra desenhar", j, onde)
	c.process_mode = Node.PROCESS_MODE_DISABLED
	await _amostra("tudo parado e nada pra desenhar", j, onde)
	OS.kill(OS.get_process_id())
