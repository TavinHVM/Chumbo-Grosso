extends SceneTree
# mede cada camada de som no jogo de verdade: menu -> comecar -> rua -> dentro
var q=0
func pico(b): return AudioServer.get_bus_peak_volume_left_db(AudioServer.get_bus_index(b),0)
func _initialize(): change_scene_to_file("res://cenas/boteco.tscn")
func est(n):
	var s=root.get_node("Som"); var l=[]
	for i in AudioServer.bus_count: l.append("%s>%s mudo=%s vol=%.1f"%[AudioServer.get_bus_name(i),AudioServer.get_bus_send(i),AudioServer.is_bus_mute(i),AudioServer.get_bus_volume_db(i)])
	print(n," chuva toca=",s.chuva.playing," vol=%.1f pos=%.1f"%[s.chuva.volume_db,s.chuva.get_playback_position()]," tema toca=",s.tema.playing," vol=%.1f"%s.tema.volume_db," | ",l," picos chuva %.1f jogo %.1f mestre %.1f"%[pico("Chuva"),pico("Jogo"),pico("Master")])
func _process(_d)->bool:
	q+=1
	if q==1: var a=root.get_node("Ajustes"); print("ajustes vol ",a.volume," trilha ",a.volume_trilha," chuva ",a.volume_chuva)
	if q==60: est("menu")
	if q==61:
		var c=current_scene
		for m in ["_comecar","comecar","iniciar","_novo_jogo"]: if c.has_method(m): print("metodo ",m)
		c.tela._menu.hide() if false else null
	if q==62 and true: current_scene.jogador.ativo=true; current_scene.tela._apertou()
	if q in [200,500]: est("depois %d"%q)
	if q==501: current_scene.jogador.position=Vector3(0,0.1,0)
	if q==620: est("dentro do bar")
	if q==621: current_scene.tela.pausar()
	if q==700: est("pausa"); quit()
	return false
