class_name Fogo
extends Node3D
## Fogo de tambor: chama, faisca, fumaca e a luz tremendo.

var luz: OmniLight3D
var tamanho := 1.0
var _forca := 0.0
var _t := randf() * 20.0

func _ready() -> void:
	_particulas("brilho", 26, 0.75, Vector2(0.34, 0.5) * tamanho, [Color(1.0, 0.75, 0.3, 0.0), Color(1.0, 0.55, 0.16, 0.55), Color(0.9, 0.2, 0.04, 0.3), Color(0.3, 0.04, 0.0, 0.0)], 1.1, 0.1, true)
	_particulas("brilho", 9, 1.5, Vector2(0.022, 0.022), [Color(1, 0.7, 0.3, 1), Color(1, 0.4, 0.1, 0.8), Color(0.8, 0.1, 0, 0)], 1.8, 0.9, true)
	_particulas("fumaca", 9, 3.2, Vector2(0.8, 0.8) * tamanho, [Color(0.1, 0.1, 0.1, 0.0), Color(0.12, 0.11, 0.1, 0.17), Color(0.1, 0.1, 0.1, 0.0)], 0.9, 0.25, false)
	if luz:
		_forca = luz.light_energy

func _particulas(foto: String, n: int, vida: float, tam: Vector2, cores: Array, sobe: float, espalha: float, soma: bool) -> void:
	var q := QuadMesh.new()
	q.size = tam
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD if soma else BaseMaterial3D.BLEND_MODE_MIX
	m.albedo_texture = load("res://assets/texturas/%s.png" % foto)
	m.vertex_color_use_as_albedo = true
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	q.material = m
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	pm.emission_sphere_radius = 0.13 * tamanho
	pm.direction = Vector3.UP
	pm.spread = 14.0
	pm.initial_velocity_min = sobe * 0.6 * tamanho
	pm.initial_velocity_max = sobe * tamanho
	pm.gravity = Vector3(0, 0.25, 0)
	pm.turbulence_enabled = true
	pm.turbulence_noise_strength = espalha
	pm.turbulence_noise_scale = 2.2
	pm.scale_min = 0.6
	pm.scale_max = 1.15
	var c := Curve.new()
	c.add_point(Vector2(0, 0.55)); c.add_point(Vector2(0.3, 1.0)); c.add_point(Vector2(1, 0.25 if soma else 1.7))
	c.max_value = 2.0
	var ct := CurveTexture.new()
	ct.curve = c
	pm.scale_curve = ct
	var g := Gradient.new()
	g.colors = PackedColorArray(cores)
	var pos := PackedFloat32Array()
	for i in cores.size():
		pos.append(i / float(cores.size() - 1))
	g.offsets = pos
	var gt := GradientTexture1D.new()
	gt.gradient = g
	pm.color_ramp = gt
	var p := GPUParticles3D.new()
	p.draw_pass_1 = q
	p.process_material = pm
	p.amount = n
	p.lifetime = vida
	p.preprocess = vida
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.visibility_aabb = AABB(Vector3(-1.5, -0.5, -1.5), Vector3(3, 5, 3))
	add_child(p)

func _process(delta: float) -> void:
	if luz:
		_t += delta
		luz.light_energy = _forca * (0.86 + 0.13 * sin(_t * 11.0) * sin(_t * 7.3 + 1.0) + 0.1 * sin(_t * 23.0) * sin(_t * 3.1))
