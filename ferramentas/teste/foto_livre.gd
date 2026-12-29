extends SceneTree
# fotos: FOTOS="nome:x,y,z:ax,ay,az;..." CENA=...
var q=0; var lista=[]; var cam: Camera3D; var ini:=0
func _initialize() -> void:
	# A janela do Windows pode ser menor que a foto solicitada.
	var tamanho := OS.get_environment("TAMANHO_FOTO").split("x")
	if tamanho.size() == 2 and int(tamanho[0]) > 0 and int(tamanho[1]) > 0:
		root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
		root.content_scale_aspect = Window.CONTENT_SCALE_ASPECT_KEEP
		root.content_scale_size = Vector2i(int(tamanho[0]), int(tamanho[1]))
		root.content_scale_factor = 1.0
	for f in OS.get_environment("FOTOS").split(";",false):
		var p=f.split(":"); var a=p[1].split_floats(","); var b=p[2].split_floats(",")
		lista.append([p[0],Vector3(a[0],a[1],a[2]),Vector3(b[0],b[1],b[2]),float(p[3]) if p.size()>3 else 62.0])
	var c=OS.get_environment("CENA"); change_scene_to_file(c if c!="" else "res://cenas/boteco.tscn")
func _process(_d)->bool:
	q+=1
	if q==1:
		root.get_node("Ajustes").qualidade=2; root.get_node("Efeitos").quente=true; root.get_node("Ajustes").desfoque=false
	if q==14:
		current_scene.tela.visible=true
		if OS.get_environment("SEMHUD")!="": current_scene.tela._painel.hide(); current_scene.tela._frase.hide()
		if OS.get_environment("MENU")=="": current_scene.tela._apertou()
		else: current_scene.tela._menu.ir(OS.get_environment("MENU"))
		if OS.has_environment("MIRA"): root.get_node("Ajustes").mira_tipo=int(OS.get_environment("MIRA")); current_scene.tela._menu.repintar()
		var j=current_scene.jogador
		for a in current_scene.get_children():
			if a is CanvasLayer and OS.get_environment("HUD")=="": pass
		cam=j.camera
	if q>=14 and q<90: RenderingServer.render_loop_enabled=q>=86; return false   # espera a fase clarear sem desenhar (precisa de --fixed-fps)
	if q>=90:
		var i=(q-90)/3; var k=(q-90)%3
		if i>=lista.size():
			if q>=93+lista.size()*3: OS.kill(OS.get_process_id())
			return false
		var f=lista[i]
		if f[1]!=f[2]:
			cam.fov=f[3]
			current_scene.jogador.set_process(false); current_scene.jogador.set_physics_process(false)
			cam.global_transform=Transform3D(Basis.looking_at((f[2]-f[1]).normalized()),f[1])
		if k==2:
			foto(f[0])
	return false
func foto(k):
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(OS.get_environment("SAIDA")+"/%s.png"%k); printerr(k," ",Time.get_ticks_msec()/1000)
