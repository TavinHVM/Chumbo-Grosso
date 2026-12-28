extends SceneTree
## Fotografa cada arma de lado, com fundo transparente, pra rodela. Uso: godot --path . -s ferramentas/icones.gd
var q := 0
var vistas: Array = []

func _initialize() -> void:
	for t in ["pistola", "revolver", "doze", "metralha"]:
		var v := SubViewport.new()
		v.size = Vector2i(640, 256)
		v.transparent_bg = true
		v.own_world_3d = true
		v.msaa_3d = Viewport.MSAA_8X
		v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		root.add_child(v)
		var a: Node3D = load("res://scripts/arma.gd").nova(t)
		v.add_child(a)
		var larg: float = {"pistola": 0.36, "revolver": 0.36, "doze": 0.92, "metralha": 0.56}[t]
		var c := Camera3D.new()
		c.projection = Camera3D.PROJECTION_ORTHOGONAL
		c.keep_aspect = Camera3D.KEEP_WIDTH
		c.size = larg
		c.position = {"pistola": Vector3(0.07, -0.005, 1), "revolver": Vector3(0.065, 0, 1), "doze": Vector3(0.085, 0.0, 1), "metralha": Vector3(0.02, -0.05, 1)}[t]
		v.add_child(c)
		for l: Array in [[Vector3(-35, 25, 0), 1.6], [Vector3(-70, -30, 0), 2.4], [Vector3(30, -50, 0), 0.7]]:
			var d := DirectionalLight3D.new()
			d.rotation_degrees = l[0]
			d.light_energy = l[1]
			v.add_child(d)
		var we := WorldEnvironment.new()
		var e := Environment.new()
		e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
		e.ambient_light_color = Color.WHITE
		e.ambient_light_energy = 1.2
		we.environment = e
		v.add_child(we)
		vistas.append([t, v])

func _process(_d: float) -> bool:
	q += 1
	if q < 8:
		return false
	for x: Array in vistas:
		var im: Image = x[1].get_texture().get_image()
		im.convert(Image.FORMAT_RGBA8)
		im.save_png("res://assets/interface/arma_%s.png" % x[0])
	return true
