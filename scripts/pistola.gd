class_name Pistola
extends Node3D
## Pistola 9 mm modelada por codigo: ferrolho que recua, cao, gatilho, mira, talas de madeira.
## Medidas em centimetros. X aponta pra frente (cano), Y pra cima, Z pro lado.

const BOCA := Vector3(0.197, 0.047, 0.0)
const JANELA := Vector3(0.085, 0.056, 0.014)

static var _pecas := {}

var _ferrolho: MeshInstance3D
var _cao: MeshInstance3D
var _recuo := 0.0
var _preso := false
var puxado := 0.0

func _ready() -> void:
	if _pecas.is_empty():
		_modelar()
	var aco := _aco(Color("23252a"), 0.36)
	var aco2 := _aco(Color("1a1b1e"), 0.5)
	var claro := _aco(Color("8d9096"), 0.24)
	var madeira := StandardMaterial3D.new()
	madeira.albedo_color = Color("5a2f18")
	madeira.albedo_texture = preload("res://assets/texturas/madeira.jpg")
	madeira.uv1_scale = Vector3.ONE * 9.0
	madeira.uv1_triplanar = true
	madeira.normal_enabled = true
	madeira.normal_texture = preload("res://assets/texturas/recartilha_n.jpg")
	madeira.roughness = 0.42
	madeira.clearcoat_enabled = true
	madeira.clearcoat = 0.7
	madeira.clearcoat_roughness = 0.18
	_por("armacao", aco2)
	_por("talas", madeira)
	_por("claro", claro)
	_ferrolho = _por("ferrolho", aco)
	_cao = _por("cao", claro)
	_cao.position = Vector3(-0.026, 0.036, 0)

func _aco(cor: Color, aspereza: float) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = cor
	m.metallic = 0.92
	m.roughness = aspereza
	m.roughness_texture = preload("res://assets/texturas/grao.jpg")
	m.uv1_triplanar = true
	m.uv1_scale = Vector3.ONE * 11.0
	m.clearcoat_enabled = true
	m.clearcoat = 0.25
	m.clearcoat_roughness = 0.3
	return m

func _por(nome: String, mat: Material) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = _pecas[nome]
	mi.material_override = mat
	add_child(mi)
	return mi

func atirou(ultima: bool) -> void:
	_recuo = 1.0
	_preso = ultima

func recarregou() -> void:
	_preso = false

func _process(delta: float) -> void:
	_recuo = move_toward(_recuo, 0.75 if _preso else 0.0, delta * 13.0)
	_ferrolho.position.x = -0.036 * maxf(_recuo, puxado)
	_cao.rotation.z = 0.75 * _recuo

# ---------------------------------------------------------------- modelagem

static func _modelar() -> void:
	# ferrolho
	var st := _novo()
	_perfil(st, [[-2.9, 3.25], [18.2, 3.25], [18.9, 3.75], [18.9, 5.55], [18.5, 5.95], [-2.4, 5.95], [-2.9, 5.45]], -1.25, 1.25, 0.32)
	for i in 8:          # ranhuras de puxar
		for z in [-1.0, 1.0]:
			_caixa(st, Vector3(0.17, 2.0, 0.09), Vector3(-2.1 + i * 0.42, 4.55, z * 1.27), 0.12)
	for i in 5:
		for z in [-1.0, 1.0]:
			_caixa(st, Vector3(0.15, 1.5, 0.08), Vector3(14.6 + i * 0.42, 4.6, z * 1.27), 0.12)
	_perfil(st, [[16.7, 5.9], [17.9, 5.9], [17.7, 6.45], [17.2, 6.45]], -0.16, 0.16, 0.03)      # massa de mira
	for z in [-0.42, 0.42]:                                                                          # alca de mira
		_perfil(st, [[-2.2, 5.9], [-1.0, 5.9], [-1.3, 6.5], [-2.2, 6.5]], z - 0.26, z + 0.26, 0.04)
	_pecas["ferrolho"] = _fim(st)

	# armacao, guarda-mato, gatilho
	st = _novo()
	_perfil(st, [[-3.4, 3.2], [-3.9, 2.7], [-2.7, 1.9], [-3.1, 0.2], [-5.1, -6.6], [-4.8, -7.5], [0.4, -7.9], [0.9, -7.2], [2.5, 0.2], [3.2, 1.35], [8.4, 1.35], [9.2, 1.75], [16.4, 1.75], [16.8, 2.1], [16.8, 3.2]], -1.02, 1.02, 0.22)
	var guarda := [[2.7, 0.55], [3.5, -1.0], [5.0, -1.65], [7.2, -1.5], [8.5, -0.6], [8.75, 1.4]]
	for i in guarda.size() - 1:
		_barra(st, guarda[i], guarda[i + 1], 0.42, 0.95)
	_perfil(st, [[-5.4, -7.5], [0.6, -7.95], [0.7, -8.6], [-5.5, -8.1]], -1.12, 1.12, 0.15)      # fundo do carregador
	for z in [-1.0, 1.0]:                                                                            # trava e retem
		_perfil(st, [[-1.9, 2.55], [0.1, 2.75], [0.3, 3.15], [-1.9, 3.15]], z * 1.18 - 0.14, z * 1.18 + 0.14, 0.04)
		_perfil(st, [[3.6, 2.45], [7.0, 2.6], [7.0, 3.0], [3.6, 3.05]], z * 1.12 - 0.12, z * 1.12 + 0.12, 0.04)
	_pecas["armacao"] = _fim(st)

	# talas do cabo
	st = _novo()
	for z in [-1.0, 1.0]:
		_perfil(st, [[-2.6, 1.3], [1.7, 0.9], [1.9, -0.2], [0.35, -6.6], [-0.1, -7.0], [-4.1, -6.7], [-4.4, -6.1], [-2.75, -0.2]], z * 1.2 - 0.27, z * 1.2 + 0.27, 0.2)
	_pecas["talas"] = _fim(st)

	# partes claras: cano, camara, gatilho, parafusos
	st = _novo()
	_cilindro(st, 0.62, 18.2, 19.5, Vector2(4.7, 0), 18, 0.42)
	_cilindro(st, 0.4, 17.6, 19.0, Vector2(3.7, 0), 12, 0.0)
	_perfil(st, [[6.4, 5.0], [10.6, 5.0], [10.6, 5.98], [6.4, 5.98]], 0.3, 1.275, 0.05)
	_perfil(st, [[4.4, 1.5], [5.5, 1.5], [5.35, 0.4], [5.7, -0.75], [5.35, -0.85], [4.85, 0.2]], -0.3, 0.3, 0.06)
	for p: Array in [[-1.9, 0.4], [-1.9, -5.6]]:
		for z in [-1.0, 1.0]:
			_disco(st, 0.3, Vector3(p[0], p[1], z * 1.49), z)
	_pecas["claro"] = _fim(st)

	st = _novo()
	_perfil(st, [[-0.5, -0.5], [0.6, -0.5], [0.45, 1.1], [-0.6, 1.95], [-1.25, 1.75], [-1.1, 1.3], [-0.45, 0.9]], -0.33, 0.33, 0.07)
	_pecas["cao"] = _fim(st)

static func _novo() -> SurfaceTool:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(-1)
	return st

static func _fim(st: SurfaceTool) -> ArrayMesh:
	st.generate_normals()
	st.index()
	return st.commit()

static func _tri(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, fora: Vector3) -> void:
	# no Godot a frente e no sentido horario
	if (b - a).cross(c - a).dot(fora) > 0.0:
		var t := b
		b = c
		c = t
	for v: Vector3 in [a, b, c]:
		st.add_vertex(v * 0.01)

static func _quad(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, fora: Vector3) -> void:
	_tri(st, a, b, c, fora)
	_tri(st, a, c, d, fora)

## Extruda um contorno em Z com as bordas chanfradas
static func _perfil(st: SurfaceTool, pontos: Array, z0: float, z1: float, ch: float) -> void:
	var p := PackedVector2Array()
	for q: Array in pontos:
		p.append(Vector2(q[0], q[1]))
	if not Geometry2D.is_polygon_clockwise(p):
		p.reverse()
	var n := p.size()
	var dentro := PackedVector2Array()
	for i in n:
		var a := (p[i] - p[(i + n - 1) % n]).normalized()
		var b := (p[(i + 1) % n] - p[i]).normalized()
		var na := Vector2(a.y, -a.x)
		var nb := Vector2(b.y, -b.x)
		var m := (na + nb).normalized()
		dentro.append(p[i] + m * ch / maxf(m.dot(na), 0.45))
	if absf(_area(dentro)) > absf(_area(p)):
		for i in n:
			dentro[i] = p[i] * 2.0 - dentro[i]
	var tri := Geometry2D.triangulate_polygon(dentro)
	for lado: Array in [[z0, -1.0], [z1, 1.0]]:
		var z: float = lado[0]
		var s: float = lado[1]
		for i in range(0, tri.size(), 3):
			_tri(st, _v(dentro[tri[i]], z), _v(dentro[tri[i + 1]], z), _v(dentro[tri[i + 2]], z), Vector3(0, 0, s))
		for i in n:
			var j := (i + 1) % n
			var meio := (p[i] + p[j]) * 0.5 - (dentro[i] + dentro[j]) * 0.5
			_quad(st, _v(dentro[i], z), _v(dentro[j], z), _v(p[j], z - s * ch), _v(p[i], z - s * ch), Vector3(meio.x, meio.y, s * ch))
	for i in n:
		var j := (i + 1) % n
		var meio := (p[i] + p[j]) * 0.5 - (dentro[i] + dentro[j]) * 0.5
		_quad(st, _v(p[i], z0 + ch), _v(p[j], z0 + ch), _v(p[j], z1 - ch), _v(p[i], z1 - ch), Vector3(meio.x, meio.y, 0))

static func _area(p: PackedVector2Array) -> float:
	var a := 0.0
	for i in p.size():
		a += p[i].cross(p[(i + 1) % p.size()])
	return a * 0.5

static func _v(p: Vector2, z: float) -> Vector3:
	return Vector3(p.x, p.y, z)

static func _caixa(st: SurfaceTool, t: Vector3, c: Vector3, inclina := 0.0) -> void:
	var x := t.x * 0.5
	var y := t.y * 0.5
	_perfil(st, [[c.x - x - y * inclina, c.y - y], [c.x + x - y * inclina, c.y - y], [c.x + x + y * inclina, c.y + y], [c.x - x + y * inclina, c.y + y]], c.z - t.z * 0.5, c.z + t.z * 0.5, minf(t.x, t.z) * 0.2)

static func _barra(st: SurfaceTool, a: Array, b: Array, grossura: float, largura: float) -> void:
	var p := Vector2(a[0], a[1])
	var q := Vector2(b[0], b[1])
	var d := (q - p).normalized()
	var n := Vector2(-d.y, d.x) * grossura * 0.5
	p -= d * 0.12
	q += d * 0.12
	_perfil(st, [[p.x - n.x, p.y - n.y], [q.x - n.x, q.y - n.y], [q.x + n.x, q.y + n.y], [p.x + n.x, p.y + n.y]], -largura * 0.5, largura * 0.5, 0.08)

static func _cilindro(st: SurfaceTool, r: float, x0: float, x1: float, c: Vector2, n: int, furo: float) -> void:
	for i in n:
		var a := TAU * i / n
		var b := TAU * (i + 1) / n
		var u := Vector3(0, cos(a), sin(a))
		var w := Vector3(0, cos(b), sin(b))
		var o := Vector3(0, c.x, c.y)
		var e0 := Vector3(x0, 0, 0)
		var e1 := Vector3(x1, 0, 0)
		_quad(st, o + u * r + e0, o + w * r + e0, o + w * r + e1, o + u * r + e1, u + w)
		if furo > 0.0:
			_quad(st, o + u * r + e1, o + w * r + e1, o + w * furo + e1, o + u * furo + e1, Vector3.RIGHT)
			_quad(st, o + u * furo + e1, o + w * furo + e1, o + w * furo + e1 - Vector3(1.2, 0, 0), o + u * furo + e1 - Vector3(1.2, 0, 0), -(u + w))
		else:
			_tri(st, o + e1, o + u * r + e1, o + w * r + e1, Vector3.RIGHT)

static func _disco(st: SurfaceTool, r: float, c: Vector3, s: float) -> void:
	for i in 10:
		var a := TAU * i / 10
		var b := TAU * (i + 1) / 10
		_tri(st, c, c + Vector3(cos(a), sin(a), 0) * r, c + Vector3(cos(b), sin(b), 0) * r, Vector3(0, 0, s))
