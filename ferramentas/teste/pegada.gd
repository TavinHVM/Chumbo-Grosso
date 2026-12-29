extends SceneTree
## Como o boneco segura cada arma: de frente, do lado, das costas (a camera do jogo) e de cima.
## ARMAS="pistola,ak" (vazio = todas), CORPO=heroi, JEITO=mira|andando|dupla|baixo|descanso. Sai em SAIDA/pegada_<arma>.png

var sala: SubViewport
var cam: Camera3D

func _initialize() -> void:
	call_deferred("_fotos")

func _fotos() -> void:
	sala = SubViewport.new()
	sala.size = Vector2i(420, 520)
	sala.own_world_3d = true
	sala.msaa_3d = Viewport.MSAA_4X
	sala.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(sala)
	var amb := Environment.new()
	amb.background_mode = Environment.BG_COLOR
	amb.background_color = Color("6b6f76")
	amb.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	amb.ambient_light_color = Color("e2e9f6")
	amb.ambient_light_energy = 0.75
	cam = Camera3D.new()
	cam.environment = amb
	cam.fov = 34
	sala.add_child(cam)
	cam.make_current()
	for luz: Array in [[Vector3(-40, 34, 0), 1.6], [Vector3(-18, -131, 0), 1.0]]:
		var sol := DirectionalLight3D.new()
		sol.rotation_degrees = luz[0]
		sol.light_energy = luz[1]
		sala.add_child(sol)
	var corpo := OS.get_environment("CORPO")
	var jeito := OS.get_environment("JEITO")
	var b: Node3D = load("res://scripts/boneco.gd").new()
	var no := Node3D.new()
	sala.add_child(no)
	no.add_child(b)
	b.montar(corpo if corpo != "" else "heroi", no, 0)
	var lista := OS.get_environment("ARMAS").split(",", false)
	if lista.is_empty():
		lista = PackedStringArray(["pistola", "revolver", "aguia", "spas", "metralha", "thompson", "ak", "m4", "scar", "awm"])
	for a in lista:
		b.empunhar(a, jeito == "dupla")
		b.mira.alvo = Vector3(0, 1.42 + (-2.2 if jeito == "baixo" else 0.0), 9)
		b.mira.peso_braco = 1.0
		b.mira.peso_tronco = 1.0
		b.mira.descanso = 1.0 if jeito == "descanso" else 0.0
		b.mira.peso_apoio = 0.0 if jeito == "andando" else 1.0
		for q in 50:
			b.locomover(Vector2(0, 1) if jeito == "andando" else Vector2.ZERO)
			await process_frame
		var tira := Image.create(420 * 4, 520, false, Image.FORMAT_RGB8)
		var vistas := [Vector3(1.1, 1.5, 2.3), Vector3(-2.6, 1.35, 0.35), Vector3(-0.45, 1.75, -2.5), Vector3(-0.2, 3.7, 0.9)]
		for i in 4:
			var foco := Vector3(0, 1.28, 0.22)
			cam.look_at_from_position(vistas[i], foco, Vector3.UP if i < 3 else Vector3(0, 0, 1))
			await process_frame
			await RenderingServer.frame_post_draw
			var im := sala.get_texture().get_image()
			im.convert(Image.FORMAT_RGB8)
			tira.blit_rect(im, Rect2i(0, 0, 420, 520), Vector2i(420 * i, 0))
		tira.save_png(OS.get_environment("SAIDA").path_join("pegada_%s.png" % a))
	quit()
