extends SceneTree
## Prova de figurino com o corpo, a pose e o material carregados pelo jogo.
## SAIDA deve apontar para build/teste. Nunca versionar imagens do elenco.

const GRUPOS := [
	["capanga1", "capanga2", "capanga3", "capanga4"],
	["capanga5", "capanga6", "capanga7", "capanga8"],
	["tamandua1", "tamandua2", "tamandua3", "tamandua4"],
	["capanga9", "bruto", "guarda", "guarda2"],
	["heroi", "celine", "tonho", "cido"],
	["trava1", "trava2", "trava3", "trava4"]
]
var sala: SubViewport

func _initialize() -> void:
	call_deferred("_fotos")

func _fotos() -> void:
	if OS.get_environment("SAIDA").is_empty():
		printerr("FALHA falta a pasta de destino")
		quit(1)
		return
	sala = SubViewport.new()
	sala.size = Vector2i(2056, 1120)
	sala.own_world_3d = true
	sala.msaa_3d = Viewport.MSAA_4X
	sala.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(sala)
	var ambiente := Environment.new()
	ambiente.background_mode = Environment.BG_COLOR
	ambiente.background_color = Color("393431")
	ambiente.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	ambiente.ambient_light_color = Color("e2e9f6")
	ambiente.ambient_light_energy = 0.58
	ambiente.tonemap_mode = Environment.TONE_MAPPER_ACES
	var camera := Camera3D.new()
	camera.environment = ambiente
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = 2.09
	camera.position = Vector3(0, 0.97, 4)
	sala.add_child(camera)
	camera.make_current()
	for luz: Array in [[Vector3(-36, 34, 0), "ffe5c7", 2.12], [Vector3(-18,-131,0), "aac7ed", 1.65]]:
		var sol := DirectionalLight3D.new()
		sol.rotation_degrees = luz[0]
		sol.light_color = Color(luz[1])
		sol.light_energy = luz[2]
		sala.add_child(sol)
	for i in GRUPOS.size():
		var grupo := Node3D.new()
		sala.add_child(grupo)
		for k in 4:
			var b: Node3D = load("res://scripts/boneco.gd").new()
			b.position.x = (k-1.5)*0.96
			b.rotation.y = -0.17 if k%2 == 0 else 0.17
			grupo.add_child(b)
			b.montar(GRUPOS[i][k], grupo, 0)
			b.empunhar("")
			b.locomover(Vector2.ZERO)
		for quadro in 24:
			await process_frame
		await RenderingServer.frame_post_draw
		var arquivo := OS.get_environment("SAIDA").path_join("elenco%d.png" % i)
		var erro := sala.get_texture().get_image().save_png(arquivo)
		if erro != OK:
			printerr("FALHA ", erro)
		grupo.queue_free()
		await process_frame
	sala.queue_free()
	await process_frame
	quit()
