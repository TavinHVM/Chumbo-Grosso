class_name Obra
## Caixa de ferramentas pra levantar cenario por codigo: materiais e pecas prontas.

const TEX := "res://assets/texturas/"
static var _mats := {}

## Textura que se repete sozinha pelo tamanho real da peca (metros por repeticao)
static func textura(nome: String, metros := 2.0, aspereza := 0.85, tinta := Color.WHITE, relevo := 1.0) -> StandardMaterial3D:
	var k := "%s|%s|%s|%s" % [nome, metros, aspereza, tinta]
	if not _mats.has(k):
		var m := StandardMaterial3D.new()
		m.albedo_texture = load(TEX + nome + ".jpg")
		m.albedo_color = tinta
		m.roughness = aspereza
		if ResourceLoader.exists(TEX + nome + "_n.jpg"):
			m.normal_enabled = true
			m.normal_texture = load(TEX + nome + "_n.jpg")
			m.normal_scale = relevo
		if ResourceLoader.exists(TEX + nome + "_r.jpg"):
			m.roughness_texture = load(TEX + nome + "_r.jpg")
		m.uv1_triplanar = true
		m.uv1_world_triplanar = true
		m.uv1_scale = Vector3.ONE / metros
		m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		_mats[k] = m
	return _mats[k]

static func liso(cor: Color, aspereza := 0.6, metal := 0.0, brilho := 0.0) -> StandardMaterial3D:
	var k := "%s|%s|%s|%s" % [cor, aspereza, metal, brilho]
	if not _mats.has(k):
		var m := StandardMaterial3D.new()
		m.albedo_color = cor
		m.roughness = aspereza
		m.metallic = metal
		if brilho > 0.0:
			m.emission_enabled = true
			m.emission = cor
			m.emission_energy_multiplier = brilho
		_mats[k] = m
	return _mats[k]

## Camada de verniz por cima do material (madeira encerada, lata pintada, bola de sinuca)
static func verniz(m: StandardMaterial3D, quanto := 0.8, aspereza := 0.12) -> StandardMaterial3D:
	m.clearcoat_enabled = true
	m.clearcoat = quanto
	m.clearcoat_roughness = aspereza
	return m

## Recorte por mapa alfa: grade, folha, cartaz
static func recorte(nome: String, metros := 1.0, tinta := Color.WHITE, metal := 0.0) -> StandardMaterial3D:
	var k := "alfa|%s|%s|%s" % [nome, metros, tinta]
	if not _mats.has(k):
		var m := StandardMaterial3D.new()
		m.albedo_texture = load(TEX + nome + ".png")
		m.albedo_color = tinta
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
		m.alpha_scissor_threshold = 0.4
		m.alpha_antialiasing_mode = BaseMaterial3D.ALPHA_ANTIALIASING_ALPHA_TO_COVERAGE
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.metallic = metal
		m.roughness = 0.5
		m.uv1_scale = Vector3.ONE / metros
		_mats[k] = m
	return _mats[k]

## Chao com reflexo planar
static func chao(nome: String, metros: float, tinta: Color, molhado: float, reflexo: float, relevo := 1.0) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/piso.gdshader")
	m.set_shader_parameter("cor_tex", load(TEX + nome + ".jpg"))
	m.set_shader_parameter("normal_tex", load(TEX + nome + "_n.jpg"))
	m.set_shader_parameter("aspereza_tex", load(TEX + nome + "_r.jpg"))
	m.set_shader_parameter("pocas_tex", load(TEX + "pocas.jpg"))
	m.set_shader_parameter("metros", metros)
	m.set_shader_parameter("tinta", tinta)
	m.set_shader_parameter("molhado", molhado)
	m.set_shader_parameter("reflexo", reflexo)
	m.set_shader_parameter("relevo", relevo)
	m.set_shader_parameter("espelho_srgb", not Grafico.forte)
	return m

static func vidro(cor: Color) -> StandardMaterial3D:
	var k := "vidro|%s" % cor
	if not _mats.has(k):
		var m := StandardMaterial3D.new()
		m.albedo_color = cor
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.roughness = 0.08
		m.metallic_specular = 0.9
		_mats[k] = m
	return _mats[k]

static func malha(pai: Node, m: Mesh, mat: Material, pos: Vector3, rot := Vector3.ZERO, sombra := true) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = m
	mi.material_override = mat
	mi.position = pos
	mi.rotation_degrees = rot
	if not sombra:
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	pai.add_child(mi)
	return mi

static func caixa(pai: Node, tam: Vector3, mat: Material, pos: Vector3, rot := Vector3.ZERO, sombra := true) -> MeshInstance3D:
	var b := BoxMesh.new()
	b.size = tam
	return malha(pai, b, mat, pos, rot, sombra)

static func tubo(pai: Node, raio: float, alt: float, mat: Material, pos: Vector3, rot := Vector3.ZERO, topo := -1.0, lados := 12) -> MeshInstance3D:
	var c := CylinderMesh.new()
	c.bottom_radius = raio
	c.top_radius = raio if topo < 0.0 else topo
	c.height = alt
	c.radial_segments = lados
	c.rings = 1
	return malha(pai, c, mat, pos, rot)

## Junta as pecas paradas que usam o mesmo material numa malha so, em quadras de alguns metros.
## Sem isto o bar passa de 5 mil chamadas de desenho por quadro.
static func fundir(raiz: Node3D, quadra := 4.5) -> void:
	var grupos := {}
	for mi: MeshInstance3D in raiz.find_children("*", "MeshInstance3D", true, false):
		var p := mi.get_parent()
		if mi.material_override == null or mi.material_override is StandardMaterial3D and (mi.material_override as StandardMaterial3D).transparency == BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR or not (p == raiz or (p is StaticBody3D and not p is Quebravel and p.get_parent() == raiz)):
			continue
		var xf := raiz.global_transform.affine_inverse() * mi.global_transform
		var c := Vector3i((xf.origin / quadra).floor())
		if raiz is RigidBody3D:
			c = Vector3i.ZERO
		var k := [mi.material_override, c, mi.cast_shadow, mi.layers]
		if not grupos.has(k):
			grupos[k] = []
		grupos[k].append([mi, xf])
	for k: Array in grupos:
		if grupos[k].size() < 2:
			continue
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for g: Array in grupos[k]:
			var m := (g[0] as MeshInstance3D).mesh
			for s in m.get_surface_count():
				st.append_from(m, s, g[1])
			(g[0] as MeshInstance3D).queue_free()
		var novo := malha(raiz, st.commit(), k[0], Vector3.ZERO)
		novo.cast_shadow = k[2]
		novo.layers = k[3]

static func colisor(pai: Node, tam: Vector3, pos: Vector3, rot := Vector3.ZERO) -> void:
	var f := CollisionShape3D.new()
	var b := BoxShape3D.new()
	b.size = tam
	f.shape = b
	f.position = pos
	f.rotation_degrees = rot
	pai.add_child(f)

## Bloco solido: desenho + colisao. Paredes grandes sao fatiadas pra caber mais luz em cada pedaco.
static func bloco(pai: Node, tam: Vector3, mat: Material, pos: Vector3, fatia := 4.0, camada := 1) -> StaticBody3D:
	var s := StaticBody3D.new()
	s.position = pos
	s.add_to_group("chao_nav")
	pai.add_child(s)
	colisor(s, tam, Vector3.ZERO)
	var nx := maxi(1, roundi(tam.x / fatia))
	var nz := maxi(1, roundi(tam.z / fatia))
	var p := Vector3(tam.x / nx, tam.y, tam.z / nz)
	for i in nx:
		for j in nz:
			caixa(s, p, mat, Vector3((i + 0.5) * p.x - tam.x * 0.5, 0, (j + 0.5) * p.z - tam.z * 0.5)).layers = camada
	return s

static func texto(pai: Node, t: String, tam: float, cor: Color, pos: Vector3, rot := Vector3.ZERO, fonte := "bebas", brilha := false) -> Label3D:
	var l := Label3D.new()
	l.text = t
	l.font = load("res://assets/fontes/%s.woff2" % fonte)
	l.font_size = 128
	l.pixel_size = tam / 128.0
	l.modulate = cor
	l.outline_size = 0
	l.shaded = not brilha
	l.position = pos
	l.rotation_degrees = rot
	l.alpha_cut = Label3D.ALPHA_CUT_DISABLED
	pai.add_child(l)
	return l
