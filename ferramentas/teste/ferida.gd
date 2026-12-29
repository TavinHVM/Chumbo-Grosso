extends SceneTree
# Atira em quem esta parado e fotografa a reacao. QUEM="0,1,2" (ordem na fase) CENA=... SAIDA=...
var q := 0
var cam: Camera3D
var gente := []
var quem := []
var i := 0
var k := 0

func _initialize() -> void:
	var t := OS.get_environment("TAMANHO_FOTO").split("x")
	if t.size() == 2:
		root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
		root.content_scale_size = Vector2i(int(t[0]), int(t[1]))
	change_scene_to_file(OS.get_environment("CENA"))

func _process(_d) -> bool:
	q += 1
	if q == 1:
		root.get_node("Ajustes").qualidade = 2
		root.get_node("Efeitos").quente = true
		root.get_node("Ajustes").desfoque = false
	if q == 14:
		current_scene.tela.visible = true
		current_scene.tela._apertou()
		current_scene.tela.visible = false
		cam = current_scene.jogador.camera
	if q < 90:
		if q >= 14: RenderingServer.render_loop_enabled = q >= 86
		return false
	if q == 90:
		current_scene.jogador.set_process(false)
		current_scene.jogador.set_physics_process(false)
		gente = get_nodes_in_group("parados")
		for g in gente: print(gente.find(g), " jeito ", g.jeito, " ", g.global_position)
		for s in OS.get_environment("QUEM").split(",", false): quem.append(int(s))
	if i >= quem.size():
		if k > 5: OS.kill(OS.get_process_id())
		k += 1
		return false
	var g = gente[quem[i]]
	var alvo: Vector3 = g.boneco.posicao("Torso")
	if k == 0:
		var melhor := -1.0
		var de := Vector3.ZERO
		for a in 24:                      # o lado com mais espaco livre
			var dir := Vector3(0, 0.12, 1).rotated(Vector3.UP, a * TAU / 24.0).normalized()
			var r = root.world_3d.direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(alvo, alvo + dir * 3.0, 1))
			var livre: float = 3.0 if r.is_empty() else alvo.distance_to(r.position)
			livre += 0.8 * dir.dot(g.global_basis.z)
			if livre > melhor:
				melhor = livre
				de = alvo + dir * (minf(livre, 1.9) - 0.25)
		cam.fov = 62
		cam.global_transform = Transform3D(Basis.looking_at((alvo - de).normalized()), de)
		if current_scene.has_method("nada"): pass
		var l := OmniLight3D.new()
		l.light_energy = 1.6
		l.position = de + Vector3.UP * 0.5
		current_scene.add_child(l)
	k += 1
	var de2 := cam.global_position + cam.global_basis.x * 0.4
	if k == 4: foto("a")
	if k in [5, 70]:
		var d := (alvo + Vector3(0.05, 0.05, 0) - de2).normalized()
		root.get_node("Balas").disparar(de2, de2 + d * 0.1, d, 280.0, 20.0, true)
	if k == 9: foto("b")
	if k == 16: foto("c")
	if k == 40: foto("d")
	if k == 76: foto("e")
	if k == 150: foto("f")
	if k == 151:
		var d := (alvo - de2).normalized()
		root.get_node("Balas").disparar(de2, de2 + d * 0.1, d, 280.0, 90.0, true)
	if k == 175: foto("g")
	if k == 330: foto("h"); 
	if k == 333:
		k = 0
		i += 1
	return false

func foto(l: String) -> void:
	var n := "t%d%s" % [quem[i], l]
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(OS.get_environment("SAIDA") + "/%s.png" % n)
	print(n, " vida ", gente[quem[mini(i, quem.size() - 1)]].vida)
