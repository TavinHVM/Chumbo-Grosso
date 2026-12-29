class_name LonaQueCai
extends MeshInstance3D
## O tamanduá inflável caindo de verdade. A queda foi simulada no Blender (ferramentas/inflavel.py palco) e vem numa folha
## com o lugar de cada ponto em cada quadro; o shader só passeia por ela.

const ARQUIVO := "res://assets/cenario/inflavel_queda.bin"
var quadros := 1
var quando := 0.0:
	set(v):
		quando = clampf(v, 0.0, quadros - 1.0)
		_mat.set_shader_parameter("quando", quando)
var _mat := ShaderMaterial.new()

func _init() -> void:
	var b := FileAccess.get_file_as_bytes(ARQUIVO)
	b = b.slice(4).decompress(b.decode_s32(0), FileAccess.COMPRESSION_DEFLATE)
	var nv := b.decode_s32(0)
	var ni := b.decode_s32(4)
	quadros = b.decode_s32(8)
	var faixa := b.decode_s32(12)
	var p := 16
	var uv := b.slice(p, p + nv * 8).to_float32_array()
	p += nv * 8
	var ao := b.slice(p, p + nv)
	p += nv
	var indices := b.slice(p, p + ni * 4).to_int32_array()
	p += ni * 4
	var alto := faixa * quadros
	var pos := Image.create_from_data(2048, alto, false, Image.FORMAT_RGBAH, b.slice(p, p + 2048 * alto * 8))
	p += 2048 * alto * 8
	var nor := Image.create_from_data(2048, alto, false, Image.FORMAT_RGBA8, b.slice(p, p + 2048 * alto * 4))
	var pontos := PackedVector3Array()
	var normais := PackedVector3Array()
	var folha := PackedVector2Array()
	var cor := PackedColorArray()
	pontos.resize(nv)
	normais.resize(nv)
	folha.resize(nv)
	cor.resize(nv)
	for i in nv:
		var c := pos.get_pixel(i % 2048, i / 2048)
		pontos[i] = Vector3(c.r, c.g, c.b)
		normais[i] = Vector3.UP
		folha[i] = Vector2(uv[i * 2], uv[i * 2 + 1])
		cor[i] = Color(0, 0, 0, ao[i] / 255.0)
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = pontos
	a[Mesh.ARRAY_NORMAL] = normais
	a[Mesh.ARRAY_TEX_UV] = folha
	a[Mesh.ARRAY_COLOR] = cor
	a[Mesh.ARRAY_INDEX] = indices
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	mesh = m
	custom_aabb = AABB(Vector3(-9, -1, -46), Vector3(20, 14, 26))
	var igual := Cenario.material("fig_inflavel", false) as ShaderMaterial
	_mat.shader = load("res://shaders/lona_que_cai.gdshader")
	for u: String in ["cor_tex", "normal_tex", "aspereza_tex", "mancha_tex", "tinta", "metros", "aspereza", "metal", "verniz", "relevo"]:
		var v: Variant = igual.get_shader_parameter(u)
		if v != null:
			_mat.set_shader_parameter(u, v)
	_mat.set_shader_parameter("passos", ImageTexture.create_from_image(pos))
	_mat.set_shader_parameter("passos_n", ImageTexture.create_from_image(nor))
	_mat.set_shader_parameter("faixa", faixa)
	_mat.set_shader_parameter("quadros", quadros)
	material_override = _mat
	quando = 0.0
