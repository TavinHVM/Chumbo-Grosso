extends SceneTree
## Despeja a geometria que se ve na fase e as cameras que o jogador consegue ter (em pe, no pulo, colado na parede).
## Quem procura buraco com isso e o buracos.py. CENA, PONTOS (quantos lugares), SAIDA.

var q := 0

func _initialize() -> void:
	seed(7)
	physics_interpolation = false
	change_scene_to_file(OS.get_environment("CENA"))

func _process(_d: float) -> bool:
	q += 1
	if q == 14:
		current_scene.tela._apertou()
	if q == 110:
		_despejar()
		_cameras()
		OS.kill(OS.get_process_id())
	return false

func _malhas(n: Node, saida: Array) -> void:
	if n is CanvasLayer or n.get("arvore") != null and n.has_method("empunhar"):
		return
	if n is Node3D and not (n as Node3D).visible:
		return
	if n is MeshInstance3D and (n as MeshInstance3D).mesh or n is MultiMeshInstance3D:
		saida.append(n)
	for f in n.get_children():
		_malhas(f, saida)

func _duplo(m: Material) -> int:
	if m is BaseMaterial3D:
		if (m as BaseMaterial3D).transparency != 0: return 2
		return 1 if (m as BaseMaterial3D).cull_mode == BaseMaterial3D.CULL_DISABLED else 0
	if m is ShaderMaterial and (m as ShaderMaterial).shader:
		var c := (m as ShaderMaterial).shader.code
		var a := c.get_slice("render_mode", 1).get_slice(";", 0) if c.contains("render_mode") else ""
		if a.contains("blend_") or a.contains("cull_front"): return 2
		return 1 if a.contains("cull_disabled") else 0
	return 0

func _despejar() -> void:
	var nos := []
	_malhas(current_scene, nos)
	var f := FileAccess.open(OS.get_environment("SAIDA").path_join("geo.bin"), FileAccess.WRITE)
	var nomes := []
	for n: Node3D in nos:
		var mesh: Mesh = n.mesh if n is MeshInstance3D else (n as MultiMeshInstance3D).multimesh.mesh
		if mesh == null: continue
		var ts: Array[Transform3D] = []
		if n is MeshInstance3D:
			ts.append(n.global_transform)
		else:
			var mm := (n as MultiMeshInstance3D).multimesh
			for i in mini(mm.instance_count if mm.visible_instance_count < 0 else mm.visible_instance_count, 4000):
				ts.append(n.global_transform * mm.get_instance_transform(i))
		for s in mesh.get_surface_count():
			var mat: Material = n.material_override
			if mat == null and n is MeshInstance3D: mat = n.get_active_material(s)
			if mat == null: mat = mesh.surface_get_material(s)
			var d := _duplo(mat)
			if d == 2: continue
			var a := mesh.surface_get_arrays(s)
			if a.is_empty() or a[0] == null: continue
			var v: PackedVector3Array = a[0]
			var ix: PackedInt32Array = a[12] if a[12] != null else PackedInt32Array(range(v.size()))
			for t in ts:
				var w := t * v
				var virado := 1 if t.basis.determinant() < 0.0 else 0
				f.store_32(nomes.size()); f.store_32(d); f.store_32(virado); f.store_32(w.size()); f.store_32(ix.size())
				f.store_buffer(w.to_byte_array())
				f.store_buffer(ix.to_byte_array())
			nomes.append(String(n.name) + "|" + String(current_scene.get_path_to(n)).left(80))
	f.close()
	FileAccess.open(OS.get_environment("SAIDA").path_join("geo.json"), FileAccess.WRITE).store_string(JSON.stringify(nomes))
	print("malhas ", nomes.size())

func _cameras() -> void:
	var j = current_scene.jogador
	var mapa: RID = j.get_world_3d().navigation_map
	j.filmando = false
	j.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	j._vitima_t = 0.0
	j.luneta = 0.0
	j.set_process(false)
	j.set_physics_process(false)
	var malha: NavigationMesh = current_scene._regiao.navigation_mesh
	var v := malha.get_vertices()
	var tris := []
	var soma := 0.0
	for p in malha.get_polygon_count():
		var pl := malha.get_polygon(p)
		for k in range(1, pl.size() - 1):
			var t := [v[pl[0]], v[pl[k]], v[pl[k + 1]]]
			soma += (t[1] - t[0]).cross(t[2] - t[0]).length() * 0.5
			tris.append([soma, t])
	# so conta lugar aonde da pra ir andando de algum ponto de volta: a malha de caminho tambem cobre tampo de mesa e laje
	var inicios: Array[Vector3] = []
	for m in 14:
		current_scene.get_script().marco = m
		var de: Vector3 = NavigationServer3D.map_get_closest_point(mapa, current_scene.nascimento()[0])
		if inicios.all(func(x: Vector3) -> bool: return x.distance_to(de) > 1.0):
			inicios.append(de)
	var n := int(OS.get_environment("PONTOS")) if OS.get_environment("PONTOS") != "" else 500
	var saida := PackedFloat32Array()
	var esp: PhysicsDirectSpaceState3D = j.get_world_3d().direct_space_state
	var cab := SphereShape3D.new()
	cab.radius = 0.27
	var i := 0
	var tentou := 0
	while i < n and tentou < n * 12:
		tentou += 1
		var r := randf() * soma
		var t: Array = tris[0][1]
		for x: Array in tris:
			if x[0] >= r:
				t = x[1]
				break
		var a := sqrt(randf()); var b := randf()
		var ponto: Vector3 = t[0] * (1.0 - a) + t[1] * (a * (1.0 - b)) + t[2] * (a * b)
		if not inicios.any(func(x: Vector3) -> bool:
				var c := NavigationServer3D.map_get_path(mapa, x, ponto, false)
				return not c.is_empty() and c[-1].distance_to(ponto) < 0.35):
			continue
		i += 1
		# encosta na parede mais perto, metade das vezes: e ali que a camera sofre
		if i % 2 == 0:
			var g := randf() * TAU
			var q2 := PhysicsShapeQueryParameters3D.new()
			q2.shape = cab
			q2.transform = Transform3D(Basis.IDENTITY, ponto + Vector3.UP * 0.8)
			q2.motion = Vector3(cos(g), 0, sin(g)) * 3.0
			q2.collision_mask = 1 | (1 << 8)
			ponto += q2.motion * esp.cast_motion(q2)[0]
		for pulo: float in [0.0, 0.55, 1.05]:
			var q3 := PhysicsShapeQueryParameters3D.new()
			q3.shape = cab
			q3.transform = Transform3D(Basis.IDENTITY, ponto + Vector3.UP * 1.42)
			q3.motion = Vector3.UP * pulo
			q3.collision_mask = 1
			var sobe: float = pulo * esp.cast_motion(q3)[0]
			if pulo > 0.0 and sobe < 0.1: continue
			j.global_position = ponto + Vector3.UP * sobe
			j.reset_physics_interpolation()
			for g in 8:
				for inc: float in [-1.1, -0.35, 0.05, 0.6, 1.1]:
					j.guinada = TAU * g / 8.0 + 0.2
					j.inclinacao = inc
					j._ombro_suave = j._ombro
					for k in 3: j._mover_camera(3.0)
					var c: Transform3D = j.camera.global_transform
					saida.append_array([c.origin.x, c.origin.y, c.origin.z, c.basis.x.x, c.basis.x.y, c.basis.x.z, c.basis.y.x, c.basis.y.y, c.basis.y.z, c.basis.z.x, c.basis.z.y, c.basis.z.z, j.camera.fov, ponto.x, ponto.y + sobe, ponto.z])
	var f := FileAccess.open(OS.get_environment("SAIDA").path_join("cam.bin"), FileAccess.WRITE)
	f.store_buffer(saida.to_byte_array())
	f.close()
	print("cameras ", saida.size() / 16, " de ", inicios.size(), " pontos de partida, aproveitou ", i, " de ", tentou)
