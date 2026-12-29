extends SceneTree
# Retrato de cada personagem: frente, tres quartos, perfil, costas. GENTE="heroi,celine" PERTO=1 (rosto) ou 0 (corpo). Nunca versionar as fotos.
var sala: SubViewport

func _initialize() -> void: call_deferred("_fotos")

func _fotos() -> void:
	var perto := OS.get_environment("PERTO") != "0"
	sala = SubViewport.new()
	sala.size = Vector2i(1800, 560) if perto else Vector2i(1500, 760)
	sala.own_world_3d = true
	sala.msaa_3d = Viewport.MSAA_4X
	sala.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(sala)
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color("1d1c1f")
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("b9c6dd")
	e.ambient_light_energy = 0.42
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.tonemap_exposure = 1.25
	var c := Camera3D.new()
	c.environment = e
	c.fov = 20.0
	sala.add_child(c)
	c.make_current()
	for l: Array in [[Vector3(-30, 40, 0), "ffe6c6", 1.7], [Vector3(-20, -145, 0), "9fb9e2", 1.0], [Vector3(-6, -35, 0), "ffffff", 0.55]]:
		var s := DirectionalLight3D.new()
		s.rotation_degrees = l[0]
		s.light_color = Color(l[1])
		s.light_energy = l[2]
		s.shadow_enabled = true
		s.directional_shadow_max_distance = 6.0
		sala.add_child(s)
	for nome in OS.get_environment("GENTE").split(",", false):
		var g := Node3D.new()
		sala.add_child(g)
		var n := 4
		for k in n:
			var b: Node3D = load("res://scripts/boneco.gd").new()
			b.position.x = (k - 1.5) * (0.46 if perto else 0.92)
			b.rotation.y = [0.0, 0.75, 1.57, 3.14][k]
			g.add_child(b)
			b.montar(nome, g, 0)
			b.empunhar("")
			b.locomover(Vector2.ZERO)
		for i in 26: await process_frame
		var y: float = 1.62 if perto else 0.95
		if perto: y = g.get_child(0).posicao("Head").y + 0.07
		c.position = Vector3(0, y, 1.62 if perto else 5.9)
		c.look_at(Vector3(0, y, 0))
		if perto:
			c.projection = Camera3D.PROJECTION_ORTHOGONAL
			c.size = 0.52
			c.position.z = 3.0
		for i in 4: await process_frame
		await RenderingServer.frame_post_draw
		sala.get_texture().get_image().save_png(OS.get_environment("SAIDA") + "/rosto_%s.png" % nome)
		print("rosto ", nome)
		g.free()
	quit()
