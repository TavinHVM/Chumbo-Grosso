extends SceneTree
# Diz se um objeto cabe num lugar. CENA=... LISTA="nome:x,y,z:giro;..."
var q := 0
func _initialize() -> void: change_scene_to_file(OS.get_environment("CENA"))
func _process(_d) -> bool:
	q += 1
	if q == 1:
		root.get_node("Efeitos").quente = true
		RenderingServer.render_loop_enabled = false
	if q < 30: return false
	var esp = root.world_3d.direct_space_state
	for l in OS.get_environment("LISTA").split(";", false):
		var p = l.split(":")
		var a = p[1].split_floats(",")
		var tam: Vector3 = load("res://scripts/objeto.gd").tamanho(p[0])
		var ch = esp.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(a[0], a[1] + 1.2, a[2]), Vector3(a[0], a[1] - 2.0, a[2]), 1))
		var y: float = ch.position.y if not ch.is_empty() else a[1]
		var cx := BoxShape3D.new()
		cx.size = tam - Vector3.ONE * 0.06
		var qq := PhysicsShapeQueryParameters3D.new()
		qq.shape = cx
		qq.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(float(p[2]))), Vector3(a[0], y + tam.y * 0.5 + 0.05, a[2]))
		qq.collision_mask = 0xffff
		var h = esp.intersect_shape(qq, 6)
		print(l, " chao ", snappedf(y, 0.001), " ", "LIVRE" if h.is_empty() else "bate em " + ", ".join(h.map(func(x): return str(x.collider.name) + str(x.collider.global_position.snappedf(0.1)))))
	OS.kill(OS.get_process_id())
	return true
