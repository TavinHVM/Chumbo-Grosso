class_name GuardaChuva
extends Node3D
## Guarda-chuva preto de oito varetas, aberto. Segue a mao de quem segura e cobre quem esta do lado.

const RAIO := 0.62
const GOMOS := 8
static var _pano: ArrayMesh
var de: Boneco                    ## quem segura
var cobre: Node3D                 ## quem fica embaixo

static func novo(quem_segura: Boneco, quem_cobre: Node3D) -> GuardaChuva:
	var g := GuardaChuva.new()
	g.de = quem_segura
	g.cobre = quem_cobre
	g.top_level = true
	g.process_priority = 60
	return g

func _ready() -> void:
	var tecido := StandardMaterial3D.new()
	tecido.albedo_color = Color("0e0f12")
	tecido.roughness = 0.42
	tecido.cull_mode = BaseMaterial3D.CULL_DISABLED
	tecido.backlight_enabled = true
	tecido.backlight = Color("1a1c22")
	var ferro := Obra.liso(Color("8a8c90"), 0.35, 0.9)
	Obra.malha(self, _tecido(), tecido, Vector3.ZERO)
	Obra.tubo(self, 0.006, 0.86, ferro, Vector3(0, -0.36, 0), Vector3.ZERO, -1.0, 8)
	Obra.tubo(self, 0.012, 0.12, Obra.liso(Color("3a2112"), 0.4), Vector3(0, -0.79, 0), Vector3.ZERO, -1.0, 10)
	Obra.tubo(self, 0.005, 0.07, ferro, Vector3(0, 0.10, 0), Vector3.ZERO, 0.002, 8)
	for i in GOMOS:
		var a := TAU * i / GOMOS
		var fora := Vector3(cos(a), 0, sin(a))
		_vareta(fora * RAIO * 0.52 + Vector3.UP * (_alto(0.52) - 0.006), Vector3(0, -0.24, 0), ferro)

func _vareta(a: Vector3, b: Vector3, m: Material) -> void:
	var t := Obra.tubo(self, 0.0022, a.distance_to(b), m, (a + b) * 0.5, Vector3.ZERO, -1.0, 5)
	t.quaternion = Quaternion(Vector3.UP, (b - a).normalized())

static func _alto(u: float) -> float:
	return 0.07 - 0.27 * u * u

## O pano estica entre as varetas: afunda no meio do gomo e a barra faz uma curva pra dentro
static func _tecido() -> ArrayMesh:
	if _pano:
		return _pano
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var voltas := GOMOS * 6
	var aneis := 9
	var ponto := func(i: int, j: int) -> Vector3:
		var u := float(j) / aneis
		var a := TAU * i / voltas
		var meio := sin(PI * float(i % 6) / 6.0)
		var r := RAIO * u * (1.0 - 0.085 * meio * u)
		return Vector3(cos(a) * r, _alto(u) - 0.030 * meio * u * u, sin(a) * r)
	for i in voltas:
		for j in aneis:
			var p := [ponto.call(i, j), ponto.call(i + 1, j), ponto.call(i + 1, j + 1), ponto.call(i, j + 1)]
			for k: int in ([0, 1, 2, 0, 2, 3] if j > 0 else [0, 2, 3]):
				st.set_smooth_group(i / 6)
				st.add_vertex(p[k])
	st.generate_normals()
	_pano = st.commit()
	return _pano

func _process(_d: float) -> void:
	if not is_instance_valid(de) or not is_instance_valid(cobre):
		queue_free()
		return
	var mao := de.posicao("Middle1.R")
	var alvo := cobre.global_position
	var pende := Vector3(alvo.x - mao.x, 0, alvo.z - mao.z).limit_length(1.0) * 0.62
	var sobe := (Vector3.UP + pende).normalized()
	global_transform = Transform3D(Basis(Quaternion(Vector3.UP, sobe)), mao + sobe * 0.79)
