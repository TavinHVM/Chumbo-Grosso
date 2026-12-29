extends SceneTree
# CENA=... ALVO=arquivo.json N=quantos: sorteia pontos onde da pra andar (com a altura do piso) e o que nao pode tapar na parede
var q := 0
func _initialize() -> void: change_scene_to_file(OS.get_environment("CENA"))
func _process(_d) -> bool:
	q += 1
	if q == 1:
		root.get_node("Efeitos").quente = true
		RenderingServer.render_loop_enabled = false
	if q < 30: return false
	var mapa = root.world_3d.navigation_map
	var esp = root.world_3d.direct_space_state
	var P := []
	for i in int(OS.get_environment("N")):
		var p := NavigationServer3D.map_get_random_point(mapa, 1, true)
		var h: Dictionary = esp.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 0.8, p + Vector3.DOWN * 1.0, 1))
		if h: P.append([snappedf(p.x, 0.001), snappedf(h.position.y, 0.001), snappedf(p.z, 0.001)])
	var a := FileAccess.open(OS.get_environment("ALVO"), FileAccess.WRITE)
	a.store_string(JSON.stringify(P)); a.close()
	print("pontos ", P.size())
	OS.kill(OS.get_process_id())
	return true
