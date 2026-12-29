extends SceneTree
## Confere se da pra ir andando de cada ponto da rota do robo ao seguinte pela malha de caminho. CENA, ROTA, ESCALA (opcional)
var q := 0
func _initialize() -> void:
	load("res://scripts/fase.gd").pular_menu = true
	change_scene_to_file(OS.get_environment("CENA"))
func _process(_d) -> bool:
	q += 1
	if q == 1: root.get_node("Efeitos").quente = true
	if q < 45: return false
	var m = root.world_3d.navigation_map
	if OS.get_environment("ESCALA") != "" and q == 45:
		NavigationServer3D.map_set_merge_rasterizer_cell_scale(m, float(OS.get_environment("ESCALA")))
		current_scene._regiao.enabled = false
	if q == 48: current_scene._regiao.enabled = true
	if q < 60: return false
	var ant = null
	var ruim := 0
	var n := 0
	for s in OS.get_environment("ROTA").split(";", false):
		var a := Array(s.split(",")).filter(func(x): return String(x).is_valid_float())
		if a.size() < 2: continue
		var p := Vector3(float(a[0]), float(a[2]) if a.size() > 2 else 0.0, float(a[1]))
		if ant != null:
			var c := NavigationServer3D.map_get_path(m, ant, p, true)
			var perto := NavigationServer3D.map_get_closest_point(m, p)
			if c.is_empty() or c[-1].distance_to(perto) > 0.5:
				ruim += 1
				print("CORTADO entre os pontos ", n - 1, " e ", n, ": ", ant, " -> ", p, " para em ", c[-1] if c.size() else null)
		ant = p
		n += 1
	print("CAMINHO ", OS.get_environment("CENA").get_file(), " pontos ", n, " cortes ", ruim)
	OS.kill(OS.get_process_id())
	return true
