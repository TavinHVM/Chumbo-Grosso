class_name Cacos
extends MultiMeshInstance3D
## Caco de verdade: vidro, tabua, reboco. Cada um voa, bate no chao, quica uma vez e fica la deitado por um tempo.
## Tudo numa chamada de desenho so. Nada de fumaca.

const QUANTOS := 420
const FICA := 26.0

class Caco:
	var pos: Vector3
	var vel: Vector3
	var giro: Vector3
	var base: Basis
	var tam: Vector3
	var chao: float
	var idade := 0.0
	var parado := false
	var quiques := 0

var _todos: Array[Caco] = []
var _vez := 0
var _vivos := {}

func _ready() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	extra_cull_margin = 16000.0
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = _lasca()
	mm.instance_count = QUANTOS
	multimesh = mm
	for i in QUANTOS:
		_todos.append(Caco.new())
		mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), Vector3(0, -60, 0)))
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.vertex_color_is_srgb = true
	m.roughness = 0.12
	m.metallic_specular = 0.8
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	material_override = m

## Lasca de cinco pontas tortas, com um tiquinho de espessura
func _lasca() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var p := [Vector3(-0.5, 0, -0.22), Vector3(0.12, 0, -0.5), Vector3(0.52, 0, -0.05), Vector3(0.18, 0, 0.42), Vector3(-0.34, 0, 0.3)]
	for lado: float in [0.5, -0.5]:
		for i in 3:
			for k: int in ([0, i + 1, i + 2] if lado > 0.0 else [0, i + 2, i + 1]):
				st.set_normal(Vector3(0, signf(lado), 0))
				st.add_vertex(p[k] + Vector3(0, lado, 0))
	for i in 5:
		var a: Vector3 = p[i]
		var b: Vector3 = p[(i + 1) % 5]
		var n := (b - a).cross(Vector3.UP).normalized()
		for v: Vector3 in [a + Vector3(0, 0.5, 0), a - Vector3(0, 0.5, 0), b + Vector3(0, 0.5, 0), b + Vector3(0, 0.5, 0), a - Vector3(0, 0.5, 0), b - Vector3(0, 0.5, 0)]:
			st.set_normal(n)
			st.add_vertex(v)
	return st.commit()

## tam = tamanho medio em metros; fino = espessura em relacao ao tamanho
func espalhar(pos: Vector3, dir: Vector3, cor: Color, n: int, tam: float, forca := 2.6, fino := 0.06, espalha := 0.05) -> void:
	var q := PhysicsRayQueryParameters3D.create(pos + Vector3.UP * 0.05, pos + Vector3.DOWN * 6.0, 1)
	var r := get_world_3d().direct_space_state.intersect_ray(q)
	var chao: float = (r["position"] as Vector3).y + 0.006 if not r.is_empty() else pos.y - 6.0
	for i in n:
		var c := _todos[_vez]
		var t := tam * randf_range(0.35, 1.5)
		c.pos = pos + Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * espalha
		c.vel = dir * randf_range(0.1, 1.0) * forca + Vector3(randf_range(-1, 1), randf_range(-0.1, 1.2), randf_range(-1, 1)) * forca * 0.55
		c.giro = Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * 16.0
		c.base = Basis.from_euler(Vector3(randf() * TAU, randf() * TAU, randf() * TAU))
		c.tam = Vector3(t, maxf(t * fino, 0.0015), t * randf_range(0.4, 1.0))
		c.chao = chao + randf() * 0.004
		c.idade = 0.0
		c.parado = false
		c.quiques = 0
		multimesh.set_instance_color(_vez, cor.lightened(randf() * 0.28).darkened(randf() * 0.3))
		_vivos[_vez] = true
		_vez = (_vez + 1) % QUANTOS

func _process(delta: float) -> void:
	for i: int in _vivos.keys():
		var c := _todos[i]
		c.idade += delta
		if c.parado:
			if c.idade > FICA:
				multimesh.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), Vector3(0, -60, 0)))
				_vivos.erase(i)
			continue
		c.vel.y -= 9.8 * delta
		c.pos += c.vel * delta
		c.base = Basis.from_euler(c.giro * delta) * c.base
		if c.pos.y <= c.chao and c.vel.y < 0.0:
			c.pos.y = c.chao
			c.quiques += 1
			if c.quiques >= 3 or absf(c.vel.y) < 0.5:
				c.parado = true
				c.base = Basis(Vector3.UP, randf() * TAU)
			else:
				c.vel = Vector3(c.vel.x * 0.45, -c.vel.y * randf_range(0.15, 0.32), c.vel.z * 0.45)
				c.giro *= 0.6
		multimesh.set_instance_transform(i, Transform3D(c.base.orthonormalized() * Basis.from_scale(c.tam), c.pos))

func limpar() -> void:
	for i: int in _vivos:
		multimesh.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), Vector3(0, -60, 0)))
	_vivos.clear()
