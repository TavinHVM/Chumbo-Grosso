class_name Ceu
extends MeshInstance3D
## O ceu de verdade da fase: nuvem andando, lua tampada, a cidade em volta e relampago de vez em quando.
## O panorama HDR continua existindo por tras, so pra iluminar e refletir.

var _mat: ShaderMaterial
var _luz: DirectionalLight3D
var _falta := 14.0
var _clarao := 0.0
var _pulsos := 0
var _entre := 0.0

## giro = de que lado da cidade a fase fica (0 a 1)
func preparar(giro: float) -> void:
	var m := SphereMesh.new()
	m.radius = 1.0
	m.height = 2.0
	m.radial_segments = 48
	m.rings = 24
	mesh = m
	_mat = ShaderMaterial.new()
	_mat.shader = load("res://shaders/ceu.gdshader")
	_mat.set_shader_parameter("horizonte", load("res://assets/texturas/horizonte.png"))
	_mat.set_shader_parameter("nuvem", load("res://assets/texturas/nuvem.png"))
	_mat.set_shader_parameter("giro", giro)
	material_override = _mat
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	extra_cull_margin = 16000.0
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_luz = DirectionalLight3D.new()
	_luz.light_color = Color("b9c8ff")
	_luz.light_energy = 0.0
	_luz.rotation_degrees = Vector3(-47, -38, 0)
	_luz.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY
	_luz.visible = false
	add_child(_luz)

func _process(delta: float) -> void:
	_falta -= delta
	if _falta <= 0.0:
		_falta = randf_range(28.0, 75.0)
		_pulsos = randi_range(2, 4)
		_entre = 0.0
		var longe := randf_range(1.2, 4.5)
		get_tree().create_timer(longe).timeout.connect(func() -> void: Som.tocar("trovao", -6.0 - longe * 2.2))
	if _pulsos > 0:
		_entre -= delta
		if _entre <= 0.0:
			_pulsos -= 1
			_clarao = randf_range(0.45, 1.0)
			_entre = randf_range(0.05, 0.16)
	if _clarao > 0.0:
		_clarao = maxf(0.0, _clarao - delta * 3.6)
		_mat.set_shader_parameter("raio", _clarao)
		_luz.visible = _clarao > 0.01
		_luz.light_energy = _clarao * 0.5
