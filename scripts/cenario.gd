class_name Cenario
## Traz pro jogo o que foi modelado no Blender: troca os materiais pelo nome e separa as pecas soltas.

const PASTA := "res://assets/cenario/"
const CAMADA := 1 << 3             ## camada visual do que ja vem com luz assada

static var _mats := {}
static var _dados := {}
static var _pecas := {}

static func _ler() -> void:
	if _dados.is_empty():
		_dados = JSON.parse_string(FileAccess.get_file_as_string(PASTA + "materiais.json"))

static func material(nome: String, assado := true) -> Material:
	_ler()
	var k := nome + ("" if assado else "|solto")
	if _mats.has(k):
		return _mats[k]
	var m: Material
	if (_dados["luz"] as Dictionary).has(nome):
		m = _luz(nome)
	else:
		m = _comum(nome, _dados["mat"][nome], assado)
	_mats[k] = m
	return m

static func _luz(nome: String) -> StandardMaterial3D:
	var d: Array = _dados["luz"][nome]
	var m := StandardMaterial3D.new()
	m.albedo_color = Color.BLACK
	m.roughness = 0.35
	m.emission_enabled = true
	m.emission_energy_multiplier = d[1]
	if nome.begins_with("tela_"):
		m.emission_texture = load(PASTA + "tex/%s.jpg" % nome.trim_prefix("tela_"))
		m.emission = Color.BLACK
		m.emission_operator = BaseMaterial3D.EMISSION_OP_ADD
		m.disable_fog = nome == "tela_predio"
	else:
		m.emission = Color(d[0] as String)
	return m

static func _comum(nome: String, d: Array, assado: bool) -> Material:
	if d[0] == "vidro":
		return Obra.vidro(Color(0.75, 0.82, 0.82, 0.14))
	var m := ShaderMaterial.new()
	var base := "cenario" if assado else "peca"
	m.set_shader_parameter("mancha_tex", load("res://assets/texturas/pocas.jpg"))
	match d[0] as String:
		"paleta":
			m.shader = load("res://shaders/%s_liso.gdshader" % base)
			m.set_shader_parameter("paleta", load(PASTA + "tex/paleta.png"))
			m.set_shader_parameter("paleta_r", load(PASTA + "tex/paleta_r.png"))
			m.set_shader_parameter("aspereza_tex", load("res://assets/texturas/lata_r.jpg"))
			return m
		"alfa":
			m.shader = load("res://shaders/cenario_folha.gdshader")
			m.set_shader_parameter("folha_tex", load(PASTA + "tex/%s.png" % d[2]))
			m.set_shader_parameter("tinta", Color("b8b8a8") if nome == "folhagem" else Color.WHITE)
			return m
	m.shader = load("res://shaders/%s.gdshader" % base)
	var tex: String = d[0]
	if tex == "fig":
		m.set_shader_parameter("cor_tex", load(PASTA + "tex/%s.jpg" % d[2]))
		m.set_shader_parameter("relevo", 0.0)
	else:
		if tex != "":
			m.set_shader_parameter("cor_tex", load("res://assets/texturas/%s.jpg" % tex))
			m.set_shader_parameter("normal_tex", load("res://assets/texturas/%s_n.jpg" % tex))
			m.set_shader_parameter("aspereza_tex", load("res://assets/texturas/%s_r.jpg" % tex))
		m.set_shader_parameter("tinta", Color(d[2] as String))
		m.set_shader_parameter("relevo", d[6])
	m.set_shader_parameter("metros", d[1])
	m.set_shader_parameter("aspereza", d[3])
	m.set_shader_parameter("metal", d[4])
	m.set_shader_parameter("verniz", d[5])
	return m

## Poe o cenario parado na cena
static func montar(pai: Node3D, arquivo: String) -> void:
	var raiz: Node3D = (load(PASTA + arquivo + ".glb") as PackedScene).instantiate()
	for mi: MeshInstance3D in raiz.find_children("*", "MeshInstance3D", true, false):
		var nome := (mi.mesh.surface_get_material(0) as Material).resource_name
		mi.material_override = material(nome)
		mi.layers = CAMADA
		if nome.begins_with("luz_") or nome.begins_with("tela_") or nome.begins_with("fig_") or nome == "carimbo":
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	raiz.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	pai.add_child(raiz)

## Malhas de uma peca solta: lista de [malha, material]
static func peca(nome: String, arquivo := "pecas") -> Array:
	if not _pecas.has(arquivo):
		var d := {}
		var raiz: Node3D = (load(PASTA + arquivo + ".glb") as PackedScene).instantiate()
		for mi: MeshInstance3D in raiz.find_children("*", "MeshInstance3D", true, false):
			var g := String(mi.name).split("~")[0]
			if not d.has(g):
				d[g] = []
			d[g].append([mi.mesh, (mi.mesh.surface_get_material(0) as Material).resource_name])
		raiz.free()
		_pecas[arquivo] = d
	return _pecas[arquivo][nome]

static func por_peca(pai: Node3D, nome: String, xf := Transform3D.IDENTITY, arquivo := "pecas") -> void:
	for p: Array in peca(nome, arquivo):
		var mi := MeshInstance3D.new()
		mi.mesh = p[0]
		mi.material_override = material(p[1], false)
		mi.transform = xf
		if (p[1] as String).begins_with("luz_") or p[1] == "vidro":
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		pai.add_child(mi)
