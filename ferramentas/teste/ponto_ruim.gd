extends SceneTree
# Acha de onde vem um ponto estourado (brilho branco com um pixel preto no meio): a mesma foto com uma coisa desligada por vez.
# FOTOS="nome:x,y,z:ax,ay,az:lente" CENA=... SAIDA=...
const MODOS := ["normal", "sem_ssao", "sem_nevoa", "sem_clarao", "sem_luz", "sem_assada", "sem_decal", "sem_taa", "sem_espelho", "normais"]
var q := 0; var p: PackedStringArray; var luzes: Array = []; var decais: Array = []
func _initialize() -> void:
	p = OS.get_environment("FOTOS").split(";")[0].split(":"); change_scene_to_file(OS.get_environment("CENA"))
func junta(n: Node, tipo: String, o: Array) -> void:
	if n.is_class(tipo) and (n as Node3D).visible: o.append(n)
	for f in n.get_children(): junta(f, tipo, o)
func _process(_d) -> bool:
	q += 1
	if q == 1: root.get_node("Ajustes").qualidade = 2; root.get_node("Efeitos").quente = true; root.get_node("Ajustes").desfoque = false
	if q == 14: current_scene.tela.visible = true; current_scene.tela._painel.hide(); current_scene.tela._frase.hide(); current_scene.tela._apertou()
	if q < 90: RenderingServer.render_loop_enabled = q < 14 or q >= 86; return false
	if q == 90: junta(current_scene, "Light3D", luzes); junta(current_scene, "Decal", decais); print(luzes.size(), " luzes, ", decais.size(), " decais, taa ", root.use_taa, " aa ", root.screen_space_aa)
	var i := (q - 90) / 8; var k := (q - 90) % 8
	if i >= MODOS.size():
		if q > 100 + MODOS.size() * 8: OS.kill(OS.get_process_id())
		return false
	var a := p[1].split_floats(","); var b := p[2].split_floats(","); var v := Vector3(a[0], a[1], a[2]); var o := Vector3(b[0], b[1], b[2])
	var c: Camera3D = current_scene.jogador.camera; c.fov = float(p[3]); current_scene.jogador.set_process(false); current_scene.jogador.set_physics_process(false)
	c.global_transform = Transform3D(Basis.looking_at((o - v).normalized()), v)
	if k == 0:
		var m: String = MODOS[i]; var e: Environment = current_scene._ambiente
		e.ssao_enabled = m != "sem_ssao"; e.volumetric_fog_enabled = m != "sem_nevoa"; e.glow_enabled = m != "sem_clarao"
		for l in luzes: if is_instance_valid(l): l.visible = m != "sem_luz"
		for l in decais: if is_instance_valid(l): l.visible = m != "sem_decal"
		RenderingServer.global_shader_parameter_set("claridade", 0.0 if m == "sem_assada" else current_scene._claridade)
		root.use_taa = root.get_node("Ajustes").suavizar == 3 and m != "sem_taa"
		root.debug_draw = Viewport.DEBUG_DRAW_NORMAL_BUFFER if m == "normais" else Viewport.DEBUG_DRAW_DISABLED
	if k == 7: foto("%s_%02d_%s" % [p[0], i, MODOS[i]])
	return false
func foto(k: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(OS.get_environment("SAIDA") + "/%s.png" % k)
