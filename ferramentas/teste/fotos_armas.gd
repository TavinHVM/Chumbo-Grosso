extends SceneTree
# Fotos das armas novas. ARMAS="ak,m4" VISTAS="lado,frente34,tras34,perto,esq,avesso"  sai na pasta SAIDA
var lista := []; var i := 0; var q := 0; var v: SubViewport; var Cen; var no: Node3D; var cam: Camera3D
func pega(nome, d): var s := OS.get_environment(nome); return Array((s if s != "" else d).split(","))
func _initialize():
	pass
	Cen = load("res://scripts/cenario.gd")
	for a in pega("ARMAS", "aguia,ak,spas,thompson,m4,awm,scar,machete"):
		for t in pega("VISTAS", "lado,frente34,tras34"): lista.append([a, t])
	v = SubViewport.new(); v.size = Vector2i(1400, 620); v.own_world_3d = true; v.msaa_3d = Viewport.MSAA_4X; v.render_target_update_mode = SubViewport.UPDATE_ALWAYS; root.add_child(v)
	var we := WorldEnvironment.new(); var e := Environment.new(); we.environment = e
	e.background_mode = Environment.BG_COLOR; e.background_color = Color(.42, .44, .47)
	var sky := Sky.new(); var pm := ProceduralSkyMaterial.new(); pm.sky_top_color = Color(.75, .8, .9); pm.sky_horizon_color = Color(.95, .9, .82); pm.ground_bottom_color = Color(.18, .17, .16); pm.ground_horizon_color = Color(.5, .47, .43); sky.sky_material = pm
	e.sky = sky; e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY; e.ambient_light_energy = .7; e.tonemap_mode = Environment.TONE_MAPPER_ACES; v.add_child(we)
	for l in [[Vector3(-42, 28, 0), 1.7], [Vector3(-25, -150, 0), 1.0], [Vector3(25, 60, 0), .5]]:
		var d := DirectionalLight3D.new(); d.rotation_degrees = l[0]; d.light_energy = l[1]; v.add_child(d)
	cam = Camera3D.new(); cam.near = .01; v.add_child(cam); cam.make_current(); no = Node3D.new(); v.add_child(no)
func monta(a, avesso):
	for c in no.get_children(): c.free()
	var x := Transform3D(Basis.from_scale(Vector3.ONE * 0.1), Vector3.ZERO)
	for p in ["arma_" + a, "arma_" + a + "_move", "arma_" + a + "_ferrolho", "arma_" + a + "_cao", "arma_" + a + "_tambor", "arma_" + a + "_bomba", "arma_" + a + "_pente"]:
		if Cen.peca(p, "objetos").is_empty(): continue
		if a == "machete" and p.ends_with("_move"): continue
		# A .45 ja tem o fundo do cabo. O pente avulso so aparece na recarga.
		if p == "arma_pistola_pente": continue
		var t := x
		if p == "arma_pistola_cao": t.origin = Vector3(-0.026, 0.036, 0)
		Cen.por_peca(no, p, t, "objetos")
	if a == "pistola": load("res://scripts/pistola.gd")._acabamento(no)
	var cx := AABB(); var pri := true; var tri := 0
	for mi in no.get_children():
		var b: AABB = mi.transform * mi.mesh.get_aabb(); cx = b if pri else cx.merge(b); pri = false
		for s in mi.mesh.get_surface_count(): tri += mi.mesh.surface_get_arrays(s)[Mesh.ARRAY_INDEX].size() / 3
		if avesso:
			var sh := Shader.new(); sh.code = "shader_type spatial; render_mode unshaded, cull_disabled; void fragment(){ ALBEDO = FRONT_FACING ? vec3(.25+.5*abs(NORMAL.z)) : vec3(1.,0.,0.); }"; var m := ShaderMaterial.new(); m.shader = sh; mi.material_override = m
	return [cx, tri]
const CURSO := {"aguia": -.045, "ak": -.065, "spas": -.075, "thompson": -.06, "m4": -.055, "awm": -.075, "scar": -.042}
func _process(_d) -> bool:
	if i >= lista.size(): return true
	var a: String = lista[i][0]; var t: String = lista[i][1]
	if q == 0:
		var r = monta(a, t.begins_with("avesso")); var cx: AABB = r[0]; var c := cx.get_center(); var L := cx.size.x
		if t == "lado" or t.begins_with("avesso"): print(a, " tri ", r[1], " cm x ", snappedf(cx.position.x * 100, .1), "..", snappedf(cx.end.x * 100, .1), " y ", snappedf(cx.position.y * 100, .1), "..", snappedf(cx.end.y * 100, .1), " z ", snappedf(cx.size.z * 100, .1))
		cam.projection = Camera3D.PROJECTION_ORTHOGONAL if t in ["lado", "esq", "avesso", "avesso2"] else Camera3D.PROJECTION_PERSPECTIVE
		cam.keep_aspect = Camera3D.KEEP_WIDTH; cam.fov = 40; cam.size = maxf(L * 1.06, cx.size.y * 2.4)
		var alvo := c; var de := Vector3(0, 0, 1)
		match t:
			"esq", "avesso2": de = Vector3(0, 0, -1)
			"frente34": de = Vector3(.75, .35, .95).normalized() * L * 1.25
			"tras34": de = Vector3(-.8, .45, .9).normalized() * L * 1.2
			"esq34": de = Vector3(.55, .3, -1).normalized() * L * 1.3
			"move":
				cam.projection = Camera3D.PROJECTION_PERSPECTIVE
				for p in Cen.peca("arma_" + a + "_move", "objetos"):
					for mi in no.get_children():
						if mi.mesh == p[0]: mi.position.x = CURSO[a]
				alvo = Vector3(.33 if a == "spas" else -.03 if a == "awm" else .06, .035, 0); de = Vector3(.1, .16, .4) * (1.4 if a in ["awm", "spas"] else 1.)
			"icone": cam.size = {"aguia": 0.47, "ak": 0.94, "spas": 1.08, "thompson": 0.86, "m4": 0.89, "awm": 1.24, "scar": 0.94, "machete": 0.64}[a]
			"boca": alvo = Vector3(cx.end.x - .04, .055, 0); de = Vector3(.24, .07, .1)
			"perto": alvo = Vector3(.05, .035, 0); de = Vector3(.1, .12, .36)
			"perto2": alvo = Vector3(cx.end.x - minf(.14, L * .25), .05, 0); de = Vector3(.2, .08, .24)
			"perto3": alvo = Vector3(cx.position.x + .13, .02, 0); de = Vector3(-.1, .12, .34)
		cam.position = alvo + de; cam.look_at(alvo)
	q += 1
	if q >= 5:
		v.get_texture().get_image().save_png(OS.get_environment("SAIDA") + "/%s_%s.png" % [a, t]); q = 0; i += 1
	return false
