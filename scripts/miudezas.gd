class_name Miudezas
extends RefCounted
## Junta os objetos pequenos num desenho por movel ou trecho de parede.
## Coordenadas locais em metros. O papel sai da folha de ferramentas/impressos.cjs.

static var _material: ShaderMaterial
var _pos := PackedVector3Array()
var _normais := PackedVector3Array()
var _cores := PackedColorArray()
var _uv := PackedVector2Array()
var _indices := PackedInt32Array()
var eixo := Transform3D.IDENTITY

func _por(malha: PrimitiveMesh, pos: Vector3, giro: Vector3, tinta: Color, rugosa: float, figura := -1) -> void:
	var a := malha.get_mesh_arrays()
	var vertices: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var normais: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
	var indices: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	var uv: PackedVector2Array = a[Mesh.ARRAY_TEX_UV]
	var t := eixo * Transform3D(Basis.from_euler(giro * (PI / 180.0)), pos)
	var cor := tinta.srgb_to_linear()
	cor.a = rugosa
	var base := _pos.size()
	for i in vertices.size():
		_pos.append(t * vertices[i])
		_normais.append(t.basis * normais[i])
		_cores.append(cor)
		if figura >= 0:
			var q := Vector2(figura % 4, floori(figura / 4.0))
			_uv.append((q + uv[i] * 0.982 + Vector2.ONE * 0.009) * Vector2(0.25, 0.25))
		else:
			_uv.append(Vector2(-1, -1))
	if indices.is_empty():
		for i in vertices.size():
			_indices.append(base + i)
	else:
		for i in indices:
			_indices.append(base + i)

func caixa(pos: Vector3, tam: Vector3, cor: String, giro := Vector3.ZERO, rugosa := 0.76) -> void:
	var m := BoxMesh.new()
	m.size = tam
	_por(m, pos, giro, Color(cor), rugosa)

func lata(pos: Vector3, raio: float, altura: float, cor: String, topo := -1.0, rugosa := 0.36, giro := Vector3.ZERO, lados := 12) -> void:
	var m := CylinderMesh.new()
	m.radial_segments = lados
	m.rings = 0
	m.height = altura
	m.bottom_radius = raio
	m.top_radius = raio if topo < 0 else topo
	_por(m, pos, giro, Color(cor), rugosa)

func folha(n: int, pos: Vector3, largura: float, giro := Vector3.ZERO, cor := "ffffff") -> void:
	var m := QuadMesh.new()
	m.size = Vector2(largura, largura * 1.5)
	_por(m, pos, giro, Color(cor), 0.83, n)

func quadro(n: int, pos: Vector3, largura: float, giro := Vector3.ZERO) -> void:
	var anterior := eixo
	eixo = eixo * Transform3D(Basis.from_euler(giro * (PI / 180.0)), pos)
	caixa(Vector3.ZERO, Vector3(largura + 0.056, largura * 1.5 + 0.056, 0.042), "40281c")
	folha(n, Vector3(0, 0, 0.022), largura)
	for sinal in [-1.0, 1.0]:
		caixa(Vector3(0, sinal * (largura * 0.75 + 0.014), 0.022), Vector3(largura + 0.056, 0.022, 0.018), "88613e")
		caixa(Vector3(sinal * (largura * 0.5 + 0.014), 0, 0.022), Vector3(0.022, largura * 1.5, 0.018), "715038")
	eixo = anterior

func fechar(pai: Node3D) -> void:
	if _pos.is_empty():
		return
	if _material == null:
		_material = ShaderMaterial.new()
		_material.shader = preload("res://shaders/miudezas.gdshader")
		_material.set_shader_parameter("papel", load("res://assets/cenario/tex/impressos.png"))
		_material.set_shader_parameter("mancha", load("res://assets/texturas/mancha.jpg"))
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = _pos
	a[Mesh.ARRAY_NORMAL] = _normais
	a[Mesh.ARRAY_COLOR] = _cores
	a[Mesh.ARRAY_TEX_UV] = _uv
	a[Mesh.ARRAY_INDEX] = _indices
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	Obra.malha(pai, m, _material, Vector3.ZERO, Vector3.ZERO, false)
