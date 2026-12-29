class_name Cenario
## Traz pro jogo o que foi modelado no Blender: troca os materiais pelo nome e separa as pecas soltas.

const PASTA := "res://assets/cenario/"
const CAMADA := 1 << 3             ## camada visual do que ja vem com luz assada

static var _mats := {}
static var _dados := {}
static var _pecas := {}
# Canto superior esquerdo, largura e altura no espaço local da peça.
const CUNHOS := {
	"arma_revolver": [0, Vector4(0.927, 0.413, 0.40, 0.141)],
	"arma_doze": [1, Vector4(-0.323, 0.503, 0.584, 0.254)],
	"arma_metralha": [2, Vector4(0.27, 0.592, 0.54, 0.246)],
	"arma_aguia": [3, Vector4(0.801, 0.54, 0.59, 0.13)],
	"arma_ak": [4, Vector4(-0.594, 0.511, 0.413, 0.161)],
	"arma_spas": [5, Vector4(-0.299, 0.73, 0.634, 0.234)],
	"arma_thompson": [6, Vector4(-0.38, 0.571, 0.752, 0.201)],
	"arma_m4": [7, Vector4(-0.337, 0.695, 0.586, 0.194)],
	"arma_awm": [8, Vector4(-2.615, 0.254, 0.518, 0.462)],
	"arma_scar": [9, Vector4(-0.43, 0.722, 0.675, 0.215)],
	"arma_machete": [10, Vector4(0.91, 0.127, 0.621, 0.225)]
}
static var _cunhados := {}
static var _sonda: ImageTexture3D
static var _mapas := {}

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
	if nome == "luz_letra":
		m.emission_energy_multiplier = 0.32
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
	m.set_shader_parameter("mancha_tex", load("res://assets/texturas/mancha.jpg"))
	match d[0] as String:
		"paleta":
			m.shader = load("res://shaders/%s_liso.gdshader" % base)
			if not assado:
				m.set_shader_parameter("marcas", load("res://assets/texturas/marcas.png"))
			m.set_shader_parameter("paleta", load(PASTA + "tex/paleta.png"))
			m.set_shader_parameter("paleta_r", load(PASTA + "tex/paleta_r.png"))
			m.set_shader_parameter("aspereza_tex", load("res://assets/texturas/lata_r.jpg"))
			return m
		"alfa":
			m.shader = load("res://shaders/cenario_folha.gdshader")
			m.set_shader_parameter("folha_tex", load(PASTA + "tex/%s.png" % d[2]))
			m.set_shader_parameter("tinta", Color.WHITE)
			return m
	if d[0] == "pixo":
		m.shader = load("res://shaders/cenario_pixo.gdshader")
		m.set_shader_parameter("spray", load(PASTA + "tex/%s.png" % d[2]))
		return m
	m.shader = load("res://shaders/%s.gdshader" % base)
	var tex: String = d[0]
	if tex == "fig":
		var caminho := PASTA + "tex/%s.jpg" % d[2]
		# O quarto 34 também funciona numa cópia pública, sem os retratos locais.
		if d[2] == "fotos" and not ResourceLoader.exists(caminho):
			caminho = PASTA + "tex/recortes.png"
		m.set_shader_parameter("cor_tex", load(caminho))
		m.set_shader_parameter("relevo", 0.0)
	else:
		if tex != "":
			m.set_shader_parameter("cor_tex", load("res://assets/texturas/%s.jpg" % tex))
			m.set_shader_parameter("normal_tex", load("res://assets/texturas/%s_n.jpg" % tex))
			m.set_shader_parameter("aspereza_tex", load("res://assets/texturas/%s_r.jpg" % tex))
		m.set_shader_parameter("tinta", Color(d[2] as String))
		m.set_shader_parameter("relevo", d[6])
	if assado and nome in ["ocre", "creme", "parede", "parede_verde", "azulejo", "granilite", "concreto", "desc_creme", "desc_branco", "desc_verde", "desc_azul", "tijolo", "azulejo_a", "azulejo_b", "azulejo_v", "ocre_h", "teto"]:
		m.set_shader_parameter("reboco", 1.0)
	m.set_shader_parameter("metros", d[1])
	m.set_shader_parameter("aspereza", d[3])
	m.set_shader_parameter("metal", d[4])
	m.set_shader_parameter("verniz", d[5])
	return m

## Mapa ja comprimido no formato da placa (ferramentas/blocos.cpp)
static func _blocos(arq: String) -> ImageTexture:
	var b := FileAccess.get_file_as_bytes(arq)
	return ImageTexture.create_from_image(Image.create_from_data(b.decode_s32(4), b.decode_s32(8), false, Image.FORMAT_BPTC_RGBFU if b.decode_s32(0) == 1 else Image.FORMAT_BPTC_RGBA, b.slice(12)))

## Parede e laje tapam o que esta atras: o que nao aparece nem vai pra placa de video
static func tapar(pai: Node3D, nome: String) -> void:
	var p := PASTA + "luz/%s_tapa.bin" % nome
	if not FileAccess.file_exists(p):
		return
	var v := FileAccess.get_file_as_bytes(p).to_float32_array()
	var pontos := PackedVector3Array()
	pontos.resize(v.size() / 3)
	var ordem := PackedInt32Array()
	ordem.resize(pontos.size())
	for i in pontos.size():
		pontos[i] = Vector3(v[i * 3], v[i * 3 + 1], v[i * 3 + 2])
		ordem[i] = i
	var o := ArrayOccluder3D.new()
	o.set_arrays(pontos, ordem)
	var no := OccluderInstance3D.new()
	no.occluder = o
	pai.add_child(no)

## Cerca que so a camera sente, feita das paredes, lajes e vigas de verdade (ferramentas/cerca_da_camera.py)
const SO_CAMERA := 1 << 9
static func cercar(pai: Node3D, nome: String) -> void:
	var p := PASTA + "luz/%s_camera.bin" % nome
	if not FileAccess.file_exists(p):
		return
	var f := ConcavePolygonShape3D.new()
	f.backface_collision = true
	f.set_faces(FileAccess.get_file_as_bytes(p).to_vector3_array())
	var c := CollisionShape3D.new()
	c.shape = f
	var b := StaticBody3D.new()
	b.name = "CercaDaCamera"
	b.collision_layer = SO_CAMERA
	b.collision_mask = 0
	b.add_child(c)
	pai.add_child(b)

## Liga os mapas de luz da fase: parede, chao e a grade de sondas que ilumina gente e coisa solta
static func ligar_luz(nome: String, d: Dictionary) -> bool:
	var p := PASTA + "luz/" + nome
	var tem := FileAccess.file_exists(p + ".bin") and d.has("sonda")
	RenderingServer.global_shader_parameter_set("chao_area", Vector4.ZERO)
	RenderingServer.global_shader_parameter_set("sonda_n", Vector3.ZERO)
	if not tem:
		return false
	for q: Array in [["mapa_luz", ""], ["mapa_dir", "_dir"], ["chao_luz", "_chao"], ["chao_dir", "_chao_dir"]]:
		_mapas[q[0]] = _blocos(p + q[1] + ".bin")
		RenderingServer.global_shader_parameter_set(q[0], _mapas[q[0]])
	var c: Array = d["chao"]
	if c[2] > 2.0:
		RenderingServer.global_shader_parameter_set("chao_area", Vector4(c[0], c[1], c[2], c[3]))
	var s: Dictionary = d["sonda"]
	var n := Vector3i(s["n"][0], s["n"][1], s["n"][2])
	var bruto := FileAccess.get_file_as_bytes(p + "_sonda.bin")
	var folha := n.x * 6 * n.y * 8
	var fatias: Array[Image] = []
	for z in n.z:
		fatias.append(Image.create_from_data(n.x * 6, n.y, false, Image.FORMAT_RGBAH, bruto.slice(z * folha, (z + 1) * folha)))
	_sonda = ImageTexture3D.new()
	_sonda.create(Image.FORMAT_RGBAH, n.x * 6, n.y, n.z, false, fatias)
	RenderingServer.global_shader_parameter_set("sonda_tex", _sonda)
	RenderingServer.global_shader_parameter_set("sonda_origem", Vector3(s["origem"][0], s["origem"][1], s["origem"][2]))
	RenderingServer.global_shader_parameter_set("sonda_passo", Vector3(s["passo"][0], s["passo"][1], s["passo"][2]))
	RenderingServer.global_shader_parameter_set("sonda_n", Vector3(n))
	return true

## Poe o cenario parado na cena
static func montar(pai: Node3D, arquivo: String) -> void:
	var raiz: Node3D = (load(PASTA + arquivo + ".glb") as PackedScene).instantiate()
	for mi: MeshInstance3D in raiz.find_children("*", "MeshInstance3D", true, false):
		var nome := (mi.mesh.surface_get_material(0) as Material).resource_name
		mi.material_override = material(nome)
		mi.layers = CAMADA
		if nome.begins_with("luz_") or nome.begins_with("tela_") or nome.begins_with("fig_") or nome == "carimbo" or nome.begins_with("pixo_"):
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
	return _pecas[arquivo].get(nome, [])

static func por_peca(pai: Node3D, nome: String, xf := Transform3D.IDENTITY, arquivo := "pecas") -> void:
	for p: Array in peca(nome, arquivo):
		var mi := MeshInstance3D.new()
		mi.mesh = p[0]
		mi.material_override = material(p[1], false)
		if p[1] == "paleta" and (nome == "arma_pistola_ferrolho" or CUNHOS.has(nome)):
			if not _cunhados.has(nome):
				var mat := mi.material_override.duplicate() as ShaderMaterial
				if nome == "arma_pistola_ferrolho":
					mat.set_shader_parameter("gravar", true)
				else:
					mat.set_shader_parameter("cunhos", load("res://assets/texturas/cunhos.png"))
					mat.set_shader_parameter("selo", CUNHOS[nome][0])
					mat.set_shader_parameter("quadro", CUNHOS[nome][1])
				_cunhados[nome] = mat
			mi.material_override = _cunhados[nome]
		mi.transform = xf
		if (p[1] as String).begins_with("luz_") or p[1] == "vidro":
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		pai.add_child(mi)
