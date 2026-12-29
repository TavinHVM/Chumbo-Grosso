extends SceneTree
# Confere se os objetos ficam quietos sozinhos: quem se mexeu ou tombou sem ninguem encostar. CENA=...
var q := 0
var de := {}
func _initialize() -> void: change_scene_to_file(OS.get_environment("CENA"))
func _process(_d) -> bool:
	q += 1
	if q == 1:
		root.get_node("Efeitos").quente = true
		RenderingServer.render_loop_enabled = false
	if q == 3:
		for o in get_nodes_in_group("objetos"): de[o] = o.global_transform
	if q == 400:
		var n := 0
		for o in de:
			if not is_instance_valid(o): print("sumiu"); continue
			var t: Transform3D = de[o]
			var foi: float = o.global_position.distance_to(t.origin)
			var tomb: float = rad_to_deg(o.global_basis.y.angle_to(t.basis.y))
			if foi > 0.12 or tomb > 12.0:
				n += 1
				print("%s %s andou %.2f girou %.0f" % [o.nome, t.origin.snappedf(0.01), foi, tomb])
		print("objetos ", de.size(), " inquietos ", n, " acordados ", de.keys().filter(func(x): return is_instance_valid(x) and not x.sleeping and not x.freeze).size())
		if OS.get_environment("GRAVA") != "":
			var l := []
			var fora := 0
			var li := 0
			for a in JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("GRAVA"))):
				li += 1
				for o in de:
					if is_instance_valid(o) and o.get_meta("linha", 0) == li:
						var p: Vector3 = o.global_position
						var e: Vector3 = o.global_basis.get_euler() * 180.0 / PI
						var tomb2: float = rad_to_deg(o.global_basis.y.angle_to(de[o].basis.y))
						if tomb2 > 38.0 or p.distance_to(de[o].origin) > 0.45:
							fora += 1
						else:
							var n2 := [a[0], snappedf(p.x, 0.001), snappedf(p.y, 0.001), snappedf(p.z, 0.001), snappedf(e.x, 0.1), snappedf(e.y, 0.1), snappedf(e.z, 0.1), a[7]]
							if a.size() > 8: n2.append(a[8])
							l.append(JSON.stringify(n2))
						break
			var arq := FileAccess.open(OS.get_environment("GRAVA"), FileAccess.WRITE)
			arq.store_string("[\n" + ",\n".join(PackedStringArray(l)) + "\n]\n")
			arq.close()
			print("assentados ", l.size(), " tirados ", fora)
		OS.kill(OS.get_process_id())
	return false
