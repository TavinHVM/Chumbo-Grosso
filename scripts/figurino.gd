class_name Figurino
## Ajustes no molde em repouso. Os ossos, a pegada e a altura dos pés não mudam.
## Vetor com acréscimos na largura do tórax, cintura e profundidade da barriga.

const MOLDES := {
	"capanga1": Vector3(0.12, 0.04, 0.045),
	"capanga2": Vector3(-0.04, -0.08, -0.035),
	"capanga3": Vector3(-0.05, -0.05, -0.02),
	"capanga4": Vector3(0.09, 0.18, 0.23),
	"capanga5": Vector3(0.06, 0.01, 0.03),
	"capanga6": Vector3(-0.05, -0.07, -0.04),
	"capanga7": Vector3(0.02, 0.13, 0.25),
	"capanga8": Vector3(0.12, 0.08, 0.19),
	"capanga9": Vector3(-0.045, -0.06, -0.05),
	"tamandua1": Vector3(0.04, 0.13, 0.21),
	"tamandua2": Vector3(0.12, 0.02, 0.03),
	"tamandua3": Vector3(-0.06, -0.05, -0.05),
	"tamandua4": Vector3(0.06, 0.09, 0.12),
	"bruto": Vector3(0.20, 0.16, 0.17),
	"guarda": Vector3(0.09, 0.09, 0.11),
	"guarda2": Vector3(-0.02, -0.06, -0.04)
}
static var _prontos := {}

static func vestir(m: MeshInstance3D, nome: String, mat: ShaderMaterial) -> void:
	if not MOLDES.has(nome) or m.mesh.get_surface_count() != 1 or m.mesh.get_blend_shape_count() > 0:
		return
	if not _prontos.has(nome):
		_prontos[nome] = _ajustar(m.mesh, MOLDES[nome])
	m.mesh = _prontos[nome]
	var grupo := 1 if nome.begins_with("tamandua") else 2 if nome.begins_with("guarda") else 3 if nome == "bruto" else 0
	mat.set_shader_parameter("tecido", true)
	mat.set_shader_parameter("uniforme", grupo)
	if grupo > 0:
		mat.set_shader_parameter("emblemas", load("res://assets/texturas/distintivos.png"))

static func _ajustar(original: Mesh, corte: Vector3) -> ArrayMesh:
	var dados := original.surface_get_arrays(0)
	var pontos: PackedVector3Array = dados[Mesh.ARRAY_VERTEX]
	var normais: PackedVector3Array = dados[Mesh.ARRAY_NORMAL]
	var molde := PackedVector2Array()
	var lado := PackedColorArray()
	molde.resize(pontos.size())
	lado.resize(pontos.size())
	for i in pontos.size():
		var p := pontos[i]
		molde[i] = Vector2(p.x, p.y)
		lado[i] = Color(clampf(p.z*2.0+0.5, 0, 1), 0, 0, 1)
		var meio := 1.0 - smoothstep(0.19, 0.41, absf(p.x))
		var tronco := smoothstep(0.63, 1.07, p.y) * (1.0 - smoothstep(1.423, 1.568, p.y)) * meio
		var ombro := smoothstep(1.06, 1.38, p.y)
		var largura := 1.0 + tronco * lerpf(corte.y, corte.x, ombro)
		var frente := smoothstep(-0.05, 0.098, p.z)
		var fundo := 1.0 + tronco * lerpf(corte.z*(0.55+frente), corte.x, ombro)
		pontos[i] = Vector3(p.x*largura, p.y, p.z*fundo)
		var n := normais[i]
		normais[i] = Vector3(n.x/largura, n.y, n.z/fundo).normalized()
	dados[Mesh.ARRAY_VERTEX] = pontos
	dados[Mesh.ARRAY_NORMAL] = normais
	dados[Mesh.ARRAY_TEX_UV2] = molde
	dados[Mesh.ARRAY_COLOR] = lado
	var pronto := ArrayMesh.new()
	var opcoes: int = Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS if dados[Mesh.ARRAY_BONES].size() == pontos.size()*8 else 0
	pronto.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, dados, [], {}, opcoes)
	pronto.surface_set_material(0, original.surface_get_material(0))
	return pronto
