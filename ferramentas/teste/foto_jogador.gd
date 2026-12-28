extends SceneTree
# fotos da camera do jogo: POSES="nome:x,z:guinada:inclin[:arma]" CENA=; precisa --fixed-fps
var q=0; var L=[]; var j
func _initialize() -> void:
	# A janela do Windows pode ser menor que a foto solicitada.
	var tamanho := OS.get_environment("TAMANHO_FOTO").split("x")
	if tamanho.size() == 2 and int(tamanho[0]) > 0 and int(tamanho[1]) > 0:
		root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
		root.content_scale_aspect = Window.CONTENT_SCALE_ASPECT_KEEP
		root.content_scale_size = Vector2i(int(tamanho[0]), int(tamanho[1]))
		root.content_scale_factor = 1.0
	load("res://scripts/fase.gd").pular_menu=true; load("res://scripts/fase.gd").marco=int(OS.get_environment("MARCO")); change_scene_to_file(OS.get_environment("CENA")); L=Array(OS.get_environment("POSES").split(";",false))
func _process(_d)->bool:
	q+=1
	if q==1: root.get_node("Efeitos").quente=true; root.get_node("Ajustes").desfoque=false
	RenderingServer.render_loop_enabled=false
	if q<70: return false
	if q==70: j=current_scene.jogador; j.camera.make_current()
	var k=(q-70)%40; var i=(q-70)/40
	if i>=L.size(): OS.kill(OS.get_process_id()); return true
	if k==0:
		var p=L[i].split(":"); var a=p[1].split_floats(","); j.position=Vector3(a[0],a[2] if a.size()>2 else 0.05,a[1]); j.guinada=deg_to_rad(float(p[2])); j.inclinacao=deg_to_rad(float(p[3])); j.vida=100
		if p.size()>4: j.armas[p[4]]={"balas":6,"reserva":9,"tem":2}; j.trocar_arma(p[4],p.size()>5)
	j.vida=100; j.ativo=false
	RenderingServer.render_loop_enabled=k>=34 and k<=38
	if k==38: foto(L[i].split(":")[0]); printerr("DESENHO visto ",RenderingServer.viewport_get_render_info(root.get_viewport_rid(),0,2)," sombra ",RenderingServer.viewport_get_render_info(root.get_viewport_rid(),1,2)," tri visto ",RenderingServer.viewport_get_render_info(root.get_viewport_rid(),0,1)," tri sombra ",RenderingServer.viewport_get_render_info(root.get_viewport_rid(),1,1)); printerr("MEM textura ",int(RenderingServer.get_rendering_info(3)/1048576)," buffer ",int(RenderingServer.get_rendering_info(4)/1048576)," total ",int(RenderingServer.get_rendering_info(5)/1048576)," objetos ",RenderingServer.get_rendering_info(0)," chamadas ",RenderingServer.get_rendering_info(2)," tri ",RenderingServer.get_rendering_info(1))
	return false
func foto(n): await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png(OS.get_environment("SAIDA")+"/%s.png"%n); printerr(n)
