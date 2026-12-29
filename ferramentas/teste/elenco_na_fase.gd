extends SceneTree
# Junta gente dentro de uma fase, com a luz do lugar. GESTO="espera1,olha" poe um gesto em cada um. GENTE="capanga1,capanga5" CENA=... ONDE="x,y,z" (meio do grupo) DE="x,y,z" (camera) LENTE=35 PASSO=0.8 ARMA=pistola
var q := 0
func _v(n: String) -> Vector3:
	var a := OS.get_environment(n).split_floats(","); return Vector3(a[0], a[1], a[2])
func _initialize() -> void:
	load("res://scripts/fase.gd").pular_menu = true; change_scene_to_file(OS.get_environment("CENA"))
func _process(_d) -> bool:
	q += 1
	if q == 1: root.get_node("Ajustes").qualidade = 2; root.get_node("Efeitos").quente = true; root.get_node("Ajustes").desfoque = false
	RenderingServer.render_loop_enabled = q < 10 or q > 110
	if q == 60:
		var j = current_scene.jogador; j.set_process(false); j.set_physics_process(false); j.hide(); current_scene.tela.hide()
		var o := _v("ONDE"); var de := _v("DE"); var lado := (o - de).cross(Vector3.UP).normalized(); var nomes := OS.get_environment("GENTE").split(","); var passo := float(OS.get_environment("PASSO"))
		for i in nomes.size():
			var b: Node3D = load("res://scripts/boneco.gd").new(); current_scene.add_child(b); b.montar(nomes[i], current_scene, 0); b.empunhar(OS.get_environment("ARMA"))
			b.global_position = o + lado * (i - (nomes.size() - 1) * 0.5) * passo + (o - de).normalized() * 0.35 * (i % 2); b.global_position.y = o.y; var p := de - b.global_position; b.rotation.y = atan2(p.x, p.z) + [0.25, -0.15, 0.1, -0.3][i % 4]; b.locomover(Vector2.ZERO)
			var g := OS.get_environment("GESTO").split(",")
			if g[i % g.size()] != "": b.gesto(g[i % g.size()], 0.05)
	if q > 60:
		var c: Camera3D = current_scene.jogador.camera; var de := _v("DE"); c.fov = float(OS.get_environment("LENTE")); c.global_transform = Transform3D(Basis.looking_at((_v("ONDE") + Vector3(0, float(OS.get_environment("ALTO")), 0) - de).normalized()), de)
	if q == 130: _foto()
	return false
func _foto() -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(OS.get_environment("SAIDA") + "/%s.png" % OS.get_environment("NOME")); OS.kill(OS.get_process_id())
