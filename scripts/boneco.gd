class_name Boneco
extends Node3D
## O corpo visivel de jogador e capangas: modelo, materiais, animacao, areas de acerto e queda.
## Os modelos saem de ferramentas/gente_real.py (Microsoft Rocketbox + animacoes do Quaternius) e olham pra +Z.

## aspereza, luz por dentro da pele, verniz
const JEITO := {
	"Corpo": [0.75, 0.0, 0.0], "Cabeca": [0.5, 0.35, 0.0], "Fio": [0.55, 0.0, 0.0], "Bigode": [0.62, 0.0, 0.0],
}

const PASTA := "res://assets/gente/"
## pancada: [animacao de origem, comeco, fim, hora do acerto, precisa do corpo todo]. O comeco pula a preparacao, que e lenta demais pra jogo
const GOLPES := {
	"soco_e": ["m/soco_reto", 0.10, 0.70, 0.27, false], "soco_d": ["m/soco_cruzado", 0.12, 0.86, 0.36, false], "gancho": ["m/gancho", 0.10, 0.47, 0.27, true],
	"corte": ["m/corte_a", 0.0, 0.43, 0.24, true], "corte_b": ["m/corte_b", 0.0, 0.53, 0.24, true], "corte_c": ["m/corte_c", 0.16, 1.80, 0.80, true],
}
## O que vem depois do golpe: o braco volta pra guarda no tempo dele, em vez de sumir de la. Quem aperta de novo emenda o proximo golpe no meio da volta
const VOLTAS := {"corte": "m/corte_a_volta", "corte_b": "m/corte_b_volta", "gancho": "m/gancho_volta"}
## [ritmo, a partir de quanto depois do acerto ja da pra emendar o proximo]
const RITMOS := {"soco_e": [1.32, 0.12], "soco_d": [1.30, 0.15], "gancho": [1.22, 0.18], "corte": [1.12, 0.20], "corte_b": [1.12, 0.21], "corte_c": [1.35, 0.26]}
const SHADER := preload("res://shaders/personagem.gdshader")
const GRAO := preload("res://assets/texturas/grao.jpg")
const SHADER_PELO := preload("res://shaders/pelo.gdshader")
## [nome aqui, clipe de origem, em que ponto dele o pe esquerdo esta mais a frente]
const PASSADAS := [["anda", "Walk", 0.0], ["corre", "Run", 0.367], ["recua", "Run_Back", 0.633]]
const LACOS := ["Idle_Gun", "Idle_Gun_Pointing", "Idle_Neutral", "Run", "Run_Back", "Walk"]
const LACOS_M := ["parado", "parado_arma", "agacha", "agacha_anda", "trote", "corre", "passo", "guarda_faca", "no_ar"]

## osso de origem, osso da ponta, raio, parte do corpo
const AREAS := [
	["Head", "", 0.135, "cabeca"],
	["Torso", "Neck", 0.17, "tronco"],
	["Hips", "Torso", 0.16, "tronco"],
	["UpperArm.L", "LowerArm.L", 0.07, "membro"], ["UpperArm.R", "LowerArm.R", 0.07, "membro"],
	["UpperLeg.L", "LowerLeg.L", 0.095, "membro"], ["UpperLeg.R", "LowerLeg.R", 0.095, "membro"],
	["LowerLeg.L", "Foot.L", 0.075, "membro"], ["LowerLeg.R", "Foot.R", 0.075, "membro"],
]


var modelo: Node3D
var esqueleto: Skeleton3D
var arvore: AnimationTree
var mira: ModMira
var pernas: ModPernas
var bracos: ModBracos          ## so quem joga
var recarga: ModRecarga
var saque: ModSaque
var liga: ModLiga
var som_da_recarga := Callable()
var completo := false          ## o jogador: guarda arma nas costas e emenda uma pose na outra (ligar antes de montar)
var pistola: Arma              ## o que esta na mao direita
var pistola_e: Arma            ## o que esta na esquerda, na dupla
var arma_tipo := "pistola"
var arma_dupla := false
var _suporte: Array[BoneAttachment3D] = []
var queda: Queda
var pose_solta := {}           ## quem esta numa pose montada na mao entrega ela aqui antes de cair
var aba: ModAba
var _materiais: Array[ShaderMaterial] = []
var _areas: Array[Area3D] = []
var _osso_arma := -1
var _boca_arma := Vector3(0, 0.33, 0)
var _dor := 0.0
var _mancha: MeshInstance3D
var _no_golpe: AnimationNodeAnimation
var _no_rolar: AnimationNodeAnimation
var _filtro_rolar: AnimationNodeOneShot
var _filtro_golpe: AnimationNodeOneShot
var _gesto_no: Array[AnimationNodeAnimation] = []
var _gesto_lado := 0.0
var _gesto_alvo := 0.0
var _nome := ""
var expressao := Expressao.new()
var _gesto_quer := 0.0            ## 1 = no gesto, 0 = na animacao de sempre
var _gesto_tem := 0.0
var _gesto_vel := 3.0
var gesto_agora := ""
static var _gestos := {}          ## as bibliotecas de gesto captado, uma pra homem e outra pra mulher
const MULHERES := ["celine", "trava3", "trava4"]
var golpeando := 0.0            ## tempo que falta da pancada animada

var _roupa: ShaderMaterial
## Quem estava pronto no Elenco passa a ser o corpo de alguem
func assumir(dono: Node, tom: Color) -> void:
	for a in _areas:
		a.set_meta("dono", dono)
	if _roupa:
		_roupa.set_shader_parameter("tom", tom)

func montar(nome: String, dono: Node, camada: int, tom := Color.WHITE) -> void:
	# os rostos de gente de verdade nao vao pro repositorio; sem eles entra um figurante no lugar
	if not ResourceLoader.exists(PASTA + nome + ".glb"):
		nome = {"celine": "trava3", "cido": "trava1"}.get(nome, "capanga5")
	_nome = nome
	modelo = (load(PASTA + nome + ".glb") as PackedScene).instantiate()
	add_child(modelo)
	esqueleto = modelo.find_children("*", "Skeleton3D", true, false)[0]
	_por_pistola()
	_vestir(nome, tom)
	_animar()
	_criar_areas(dono, camada)
	_sombra_de_contato()

## Mancha escura e mole embaixo dos pes: e o que cola o boneco no chao quando a luz vem de todo lado
func _sombra_de_contato() -> void:
	_mancha = MeshInstance3D.new()
	var q := PlaneMesh.new()
	q.size = Vector2(1.15, 1.15)
	_mancha.mesh = q
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_texture = load("res://assets/texturas/sombra_pe.png")
	m.albedo_color = Color(0, 0, 0, 0.62)
	m.render_priority = -1
	_mancha.material_override = m
	_mancha.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_mancha.top_level = true
	add_child(_mancha)

func _por_mancha() -> void:
	if queda:
		_mancha.visible = false
		return
	var q := posicao("Hips")
	_mancha.global_position = Vector3(q.x, (get_parent() as Node3D).global_position.y + 0.016, q.z)

## Um suporte em cada mao; empunhar() troca o que esta preso neles
func _por_pistola() -> void:
	_osso_arma = esqueleto.find_bone("Middle1.R")
	for n in ["Middle1.R", "Middle1.L"]:
		var preso := BoneAttachment3D.new()
		preso.bone_name = n
		esqueleto.add_child(preso)
		_suporte.append(preso)
	empunhar("pistola")

## Coisa solta na mao: telefone, copo. Quem pos e que tira
func segurar(n: Node3D) -> void:
	_suporte[0].add_child(n)

## tipo vazio = mao livre
func empunhar(tipo: String, dupla := false) -> void:
	arma_tipo = tipo
	arma_dupla = dupla
	if recarga:
		recarga.parar()
		recarga.peso = 0.0
	for a: Arma in [pistola, pistola_e]:
		if is_instance_valid(a):
			a.queue_free()
	pistola = null
	pistola_e = null
	if mira:
		mira.apoio_arma = (Armas.T.get(tipo, {}).get("mao_e", Vector3.ZERO) as Vector3)
		mira.apoio_lado = Armas.T.get(tipo, {}).get("abraca", false)
	if tipo != "":
		pistola = Arma.nova(tipo)
		# no osso da mao o cano aponta pra +Y e o topo da arma pra -X; na esquerda o topo vai pra +X
		var encaixe := Vector3(-0.036, 0.1, -0.022) if Armas.T[tipo].get("longa", false) else Vector3(-0.023, 0.080, -0.026)
		pistola.transform = Transform3D(Basis(Vector3(0, 1, 0), Vector3(-1, 0, 0), Vector3(0, 0, 1)), encaixe)
		if Armas.lamina(tipo):
			var folha := Vector3(-0.94, 0.34, 0.0).normalized()
			var dorso := Vector3(-0.34, -0.94, 0.0).normalized()
			pistola.transform = Transform3D(Basis(folha, dorso, folha.cross(dorso)), Vector3(0.02, 0.045, -0.012))
		_suporte[0].add_child(pistola)
		_boca_arma = pistola.transform * pistola.boca()
		if mira:
			mira.arma_local = pistola.transform
		if dupla:
			pistola_e = Arma.nova(tipo)
			pistola_e.transform = Transform3D(Basis(Vector3(0, 1, 0), Vector3(1, 0, 0), Vector3(0, 0, -1)), Vector3(0.023, 0.080, -0.026))
			_suporte[1].add_child(pistola_e)

var _perigo := -1.0
## Quem e ameaca sai em vermelho na camera lenta. Morto, inocente e amigo ficam na cor do papel
func perigo(q: float) -> void:
	if q == _perigo:
		return
	_perigo = q
	for m in _materiais:
		m.set_shader_parameter("perigo", q)
	_marcar(q > 0.5 and Tempo.intensidade() > 0.02)

static var _demao: ShaderMaterial
var _marcado := false
var _pele_e_roupa: Array[MeshInstance3D] = []
## A segunda demao de vermelho por cima do corpo: so existe durante a camera lenta
func _marcar(sim: bool) -> void:
	if sim == _marcado:
		return
	_marcado = sim
	if _demao == null:
		_demao = ShaderMaterial.new()
		_demao.shader = preload("res://shaders/alvo.gdshader")
		_demao.render_priority = 2
	for m in _pele_e_roupa:
		m.material_overlay = _demao if sim else null

func _vestir(nome: String, tom: Color) -> void:
	for m: MeshInstance3D in esqueleto.find_children("*", "MeshInstance3D", true, false):
		if m.get_parent() != esqueleto:
			continue
		m.extra_cull_margin = 1.5
		m.layers |= CAMADA_GENTE
		var parte := String(m.name)
		if nome == "bruto" and (parte.begins_with("Peca") or parte == "Fio"):
			m.visible = false              # o capacete de bombeiro saiu: agora e o homem da camara fria
			continue
		if parte == "Armacao" or parte == "Lente":
			var tinta: bool = parte == "Lente" and (m.mesh.surface_get_format(0) & Mesh.ARRAY_FORMAT_COLOR) != 0
			m.set_surface_override_material(0, _oculos(parte == "Lente", tinta))
			_vidros.append(m)
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			continue
		if parte in ENFEITES:
			m.set_surface_override_material(0, _enfeite(parte))
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			continue
		var arq: String = {
						"Bigode": "fio_bigode",
						"Corpo": "corpo_" + nome, "Cabeca": "cabeca_" + nome, "Fio": "fio_" + nome,
		}.get(parte, parte.to_lower() + "_" + nome)
		var jeito: Array = JEITO.get(parte, [0.5, 0.0, 0.25])
		var pelo := parte == "Fio" or parte == "Bigode"
		var mat := ShaderMaterial.new()
		mat.shader = SHADER_PELO if pelo else SHADER
		mat.set_shader_parameter("foto", load(PASTA + "tex/" + arq + (".png" if pelo else ".jpg")))
		if ResourceLoader.exists(PASTA + "tex/" + arq + "_n.jpg"):
			mat.set_shader_parameter("relevo_tex", load(PASTA + "tex/" + arq + "_n.jpg"))
			mat.set_shader_parameter("relevo", 1.0)
		if ResourceLoader.exists(PASTA + "tex/" + arq + "_r.jpg"):
			mat.set_shader_parameter("orm", load(PASTA + "tex/" + arq + "_r.jpg"))
			mat.set_shader_parameter("usa_orm", 1.0)
		mat.set_shader_parameter("grao", GRAO)
		mat.set_shader_parameter("tom", tom if parte == "Corpo" else BIGODES.get(nome, Color("5f4e44")) if parte == "Bigode" else Color.WHITE)
		mat.set_shader_parameter("aspereza", jeito[0])
		mat.set_shader_parameter("pele", jeito[1])
		if not pelo:
			mat.set_shader_parameter("sobretudo", nome == "heroi" and parte == "Corpo")
			mat.set_shader_parameter("rosto", parte == "Cabeca")
			if parte == "Corpo":
				_roupa = mat
				Figurino.vestir(m, nome, mat)
			elif parte == "Cabeca":
				expressao.preparar(m, nome in MULHERES)
		mat.set_shader_parameter("verniz", jeito[2])
		if pelo:
			mat.set_shader_parameter("fio", 1.0)
			if parte == "Fio":
				expressao.acompanhar(m)
		m.set_surface_override_material(0, mat)
		_materiais.append(mat)
		if not pelo:
			_pele_e_roupa.append(m)

## Coisa que o sujeito usa, posta por ferramentas/cara_de_gente.py: corrente, aro e lente de oculos escuro, palito
const ENFEITES := {
	"Ouro": [Color("b98a34"), 0.95, 0.27], "Aro": [Color("a08550"), 0.9, 0.30],
	"Fume": [Color("0b0a0a"), 0.35, 0.09], "Palito": [Color("b59a6a"), 0.0, 0.85],
}
const BIGODES := {"tamandua1": Color("8d8780"), "guarda": Color("a09a92"), "guarda2": Color("1c1715"), "tamandua4": Color("1c1715")}
static var _enfeites := {}
static func _enfeite(parte: String) -> StandardMaterial3D:
	if not _enfeites.has(parte):
		var d: Array = ENFEITES[parte]
		var m := StandardMaterial3D.new()
		m.albedo_color = d[0]
		m.metallic = d[1]
		m.roughness = d[2]
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		_enfeites[parte] = m
	return _enfeites[parte]

## tinta = a lente traz cor por ponto: miolo quase invisivel e beirada polida que pega luz
static func _oculos(vidro: bool, tinta := false) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	if vidro and tinta:
		m.vertex_color_use_as_albedo = true
		m.roughness = 0.08
		m.metallic_specular = 0.30
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		return m
	if not vidro:
		# aro fino de metal prateado: pouco metalico, porque de noite nao tem o que refletir e ele sumiria
		m.albedo_color = Color("c9c8c4")
		m.metallic = 0.35
		m.roughness = 0.28
		m.grow = true
		m.grow_amount = 0.00025
		return m
	m.roughness = 0.11
	m.albedo_color = Color(0.12, 0.18, 0.22, 0.022)
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.metallic_specular = 0.22
	return m

func _animar() -> void:
	var ap := modelo.find_child("AnimationPlayer", true, false) as AnimationPlayer
	for n: String in LACOS:
		ap.get_animation(n).loop_mode = Animation.LOOP_LINEAR
	ap.play("Idle_Gun_Pointing")
	ap.seek(0.0, true)
	mira = ModMira.new()
	mira.guardar_referencia(esqueleto)
	mira.arma_local = pistola.transform
	ap.stop()
	if not ap.has_animation_library("m"):
		ap.add_animation_library("m", _movimento())
		ap.add_animation_library("c", _captura())
	if not ap.has_animation("voo"):
		var bib := ap.get_animation_library(ap.get_animation_library_list()[0])
		bib.add_animation("voo", _congelar_pose(ap.get_animation("Run"), 0.13))
		# as tres passadas ficam com a mesma duracao e o pe esquerdo na frente no instante zero: assim dao pra misturar sem embolar
		for g: Array in PASSADAS:
			bib.add_animation(g[0], _passada(ap.get_animation(g[1]), g[2]))
		bib.add_animation("rola_tras", _recortar(ap.get_animation("Roll"), ap.get_animation("Roll").length, 0.0))
		for g: String in GOLPES:
			if ap.has_animation(GOLPES[g][0]):
				var a := _recortar(ap.get_animation(GOLPES[g][0]), GOLPES[g][1], GOLPES[g][2])
				if VOLTAS.has(g) and ap.has_animation(VOLTAS[g]):
					a = _emendar(a, ap.get_animation(VOLTAS[g]))
				bib.add_animation(g, a)

	if not ap.has_animation_library("g"):
		ap.add_animation_library("g", _biblioteca(MULHERES.has(_nome)))

	# uma reta so: recuando, parado, andando, correndo. Pra que lado ele vai quem resolve e o quadril (ver locomover).
	# O parado e a pose de pes paralelos e quadril reto; as outras duas do pacote ficam com um pe virado de lado
	var corrida := AnimationNodeBlendSpace1D.new()
	corrida.min_space = -1.0
	corrida.max_space = 1.1
	corrida.sync = true
	for p: Array in [["recua", -0.78], ["Idle_Neutral", 0.0], ["anda", 0.34], ["corre", 0.92]]:
		corrida.add_blend_point(_no(p[0]), p[1], -1, p[0])
	var baixo := AnimationNodeBlendSpace1D.new()
	baixo.min_space = 0.0
	baixo.max_space = 1.0
	baixo.add_blend_point(_no("m/agacha"), 0.0, -1, "parado")
	baixo.add_blend_point(_no("m/agacha_anda"), 1.0, -1, "anda")

	var filtro_dor := AnimationNodeOneShot.new()
	filtro_dor.filter_enabled = true
	filtro_dor.fadein_time = 0.04
	filtro_dor.fadeout_time = 0.2
	for b in ["Abdomen", "Torso", "Chest", "Neck", "Head", "Shoulder.L", "UpperArm.L", "LowerArm.L"]:
		filtro_dor.set_filter_path(NodePath("CharacterArmature/Skeleton3D:" + b), true)
	var rolar := AnimationNodeOneShot.new()
	rolar.fadein_time = 0.08
	rolar.fadeout_time = 0.16

	var r := AnimationNodeBlendTree.new()
	r.add_node("corrida", corrida)
	r.add_node("ritmo", AnimationNodeTimeScale.new())
	r.add_node("baixo", baixo)
	r.add_node("ritmo_baixo", AnimationNodeTimeScale.new())
	r.add_node("abaixa", AnimationNodeBlend2.new())
	r.add_node("pose_voo", _no("voo"))
	r.add_node("voo", AnimationNodeBlend2.new())
	_no_rolar = _no("Roll")
	_filtro_rolar = rolar
	r.add_node("anim_rolar", _no_rolar)
	r.add_node("ritmo_rolar", AnimationNodeTimeScale.new())
	r.add_node("rolar", rolar)
	r.add_node("anim_dor", _no("HitRecieve"))
	r.add_node("dor", filtro_dor)
	r.connect_node("ritmo", 0, "corrida")
	r.connect_node("ritmo_baixo", 0, "baixo")
	# parado e sem arma na mao, descansa numa pose captada de gente de verdade; a do pacote fica de braco aberto feito manequim
	_no_repouso = _no("g/" + (REPOUSO_M if MULHERES.has(_nome) else REPOUSO_H)[0])
	r.add_node("anim_repouso", _no_repouso)
	r.add_node("repouso", AnimationNodeBlend2.new())
	r.connect_node("repouso", 0, "ritmo")
	r.connect_node("repouso", 1, "anim_repouso")
	r.connect_node("abaixa", 0, "repouso")
	r.connect_node("abaixa", 1, "ritmo_baixo")
	# pulo parado: o jogo diz em que ponto do clipe o corpo esta (encolhe, estica, cai, amortece)
	r.add_node("anim_pulo", _no("c/pulo"))
	r.add_node("pulo_t", AnimationNodeTimeSeek.new())
	r.add_node("pulo", _so_embaixo())
	r.connect_node("pulo_t", 0, "anim_pulo")
	r.connect_node("pulo", 0, "abaixa")
	r.connect_node("pulo", 1, "pulo_t")
	r.connect_node("voo", 0, "pulo")
	r.connect_node("voo", 1, "pose_voo")
	r.connect_node("ritmo_rolar", 0, "anim_rolar")
	r.connect_node("rolar", 0, "voo")
	r.connect_node("rolar", 1, "ritmo_rolar")
	for l in 2:
		_gesto_no.append(_no("Idle_Neutral"))
		r.add_node("gesto_%d" % l, _gesto_no[l])
	r.add_node("gesto_ab", AnimationNodeBlend2.new())
	r.add_node("gesto", AnimationNodeBlend2.new())
	r.connect_node("gesto_ab", 0, "gesto_0")
	r.connect_node("gesto_ab", 1, "gesto_1")
	r.connect_node("gesto", 0, "rolar")
	r.connect_node("gesto", 1, "gesto_ab")
	r.connect_node("dor", 0, "gesto")
	r.connect_node("dor", 1, "anim_dor")
	# pancada por cima de tudo
	_no_golpe = _no("soco_d")
	_filtro_golpe = AnimationNodeOneShot.new()
	_filtro_golpe.fadein_time = 0.07
	_filtro_golpe.fadeout_time = 0.20
	for i in esqueleto.get_bone_count():
		var n := esqueleto.get_bone_name(i)
		if not ("Leg" in n or "Foot" in n or "PT." in n or n in ["Root", "Body", "Hips"] or n.begins_with("Aba")):
			_filtro_golpe.set_filter_path(NodePath("CharacterArmature/Skeleton3D:" + n), true)
	r.add_node("anim_golpe", _no_golpe)
	r.add_node("ritmo_golpe", AnimationNodeTimeScale.new())
	r.add_node("golpe", _filtro_golpe)
	r.connect_node("ritmo_golpe", 0, "anim_golpe")
	r.connect_node("golpe", 0, "dor")
	r.connect_node("golpe", 1, "ritmo_golpe")
	r.connect_node("output", 0, "golpe")

	arvore = AnimationTree.new()
	arvore.tree_root = r
	modelo.add_child(arvore)
	arvore.anim_player = arvore.get_path_to(ap)
	arvore.active = true
	pernas = ModPernas.new()
	esqueleto.add_child(pernas)
	if completo:
		bracos = ModBracos.new()
		esqueleto.add_child(bracos)
	esqueleto.add_child(mira)
	recarga = ModRecarga.new()
	recarga.mira = mira
	recarga.boneco = self
	if som_da_recarga.is_valid():
		recarga.som.connect(som_da_recarga)
	esqueleto.add_child(recarga)
	if completo:
		saque = ModSaque.new()
		saque.mira = mira
		saque.boneco = self
		if som_da_recarga.is_valid():
			saque.som.connect(som_da_recarga)
		esqueleto.add_child(saque)
		var corpo := esqueleto.get_node_or_null("Corpo") as MeshInstance3D
		if corpo:
			saque.preparar(corpo, _nome)
	if esqueleto.find_bone("Aba0_0") >= 0:
		aba = ModAba.new()
		aba.preparar(esqueleto)
		esqueleto.add_child(aba)
	if completo:
		liga = ModLiga.new()
		liga.dono = get_parent() as Node3D
		esqueleto.add_child(liga)
	else:
		_por_folga()

# ---- quem esta longe ou fora da tela se mexe com menos quadros: ninguem ve, e o processador agradece
var _de_olho: VisibleOnScreenNotifier3D
var _guardado := 0.0
var _pulados := 0

func _por_folga() -> void:
	_de_olho = VisibleOnScreenNotifier3D.new()
	_de_olho.aabb = AABB(Vector3(-0.9, -0.1, -0.9), Vector3(1.8, 2.3, 1.8))
	add_child(_de_olho)
	arvore.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	esqueleto.modifier_callback_mode_process = Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_MANUAL
	_pulados = 99

func _mexer(delta: float) -> void:
	_guardado += delta
	_pulados += 1
	var cam := get_viewport().get_camera_3d()
	var d := cam.global_position.distance_to(global_position) if cam else 0.0
	var cada := 1
	if d > 5.0:
		cada = (1 if d < 16.0 else 2 if d < 32.0 else 3) if _de_olho.is_on_screen() else 7
	if _pulados < cada:
		return
	if arvore.active:
		arvore.advance(_guardado)
	esqueleto.advance(_guardado)
	_guardado = 0.0
	_pulados = 0

## Mistura que so vale da bacia pra baixo. O ombro e a mao de quem foi filmado nao servem neste corpo: saia de ombro encolhido e mao torta
func _so_embaixo() -> AnimationNodeBlend2:
	var b := AnimationNodeBlend2.new()
	b.filter_enabled = true
	for i in esqueleto.get_bone_count():
		var n := esqueleto.get_bone_name(i)
		if "Leg" in n or "Foot" in n or "PT." in n or n in ["Root", "Body", "Hips", "Abdomen"]:
			b.set_filter_path(NodePath("CharacterArmature/Skeleton3D:" + n), true)
	return b

const REPOUSO_H := ["espera1", "espera2", "espera3"]
const REPOUSO_M := ["espera1", "ouve"]
var _no_repouso: AnimationNodeAnimation
var _repouso := 0.0
var sem_apoio := false            ## o travado se dobra do jeito dele
var _muda_perna := 0.0
var _perna_de_apoio := 0.0

## Quanto mais parado e desarmado, mais natural. Cada vez que para, sorteia outra pose
func _descansar(d: float) -> void:
	var quer := 1.0 if absf(_marcha) < 0.06 and mira.peso_braco < 0.05 and abaixado < 0.3 and golpeando <= 0.0 else 0.0
	if quer > 0.0 and _repouso < 0.01:
		_no_repouso.animation = "g/" + (REPOUSO_M if MULHERES.has(_nome) else REPOUSO_H).pick_random()
	_repouso = move_toward(_repouso, quer, d * (2.6 if quer > 0.0 else 6.0))
	arvore.set("parameters/repouso/blend_amount", smoothstep(0.0, 1.0, _repouso))
	# troca a perna de apoio de tempo em tempo
	_muda_perna -= d
	if _muda_perna <= 0.0:
		_muda_perna = randf_range(5.0, 13.0)
		_perna_de_apoio = (-1.0 if _perna_de_apoio > 0.0 or _perna_de_apoio == 0.0 and randf() < 0.5 else 1.0) * randf_range(0.65, 1.0)
		if pernas.peso_apoio < 0.01:
			pernas.apoio = _perna_de_apoio
	pernas.apoio = lerpf(pernas.apoio, _perna_de_apoio, 1.0 - exp(-2.2 * d))
	var solto := absf(_marcha) < 0.06 and abaixado < 0.3 and golpeando <= 0.0 and (mira.peso_braco < 0.05 or mira.descanso > 0.7) and not sem_apoio and not gesto_agora.begins_with("anda") and gesto_agora not in ["manca", "danca", "estica", "bebado"]
	pernas.peso_apoio = move_toward(pernas.peso_apoio, 1.0 if solto else 0.0, d * (2.0 if solto else 6.0))

static func _movimento() -> AnimationLibrary:
	if not _gestos.has("m"):
		var n := (load(PASTA + "movimento.glb") as PackedScene).instantiate()
		var ap := n.find_child("AnimationPlayer", true, false) as AnimationPlayer
		var b := ap.get_animation_library(ap.get_animation_library_list()[0])
		for a: String in LACOS_M:
			b.get_animation(a).loop_mode = Animation.LOOP_LINEAR
		_gestos["m"] = b
		n.free()
	return _gestos["m"]

## Passo de lado, levantar do chao, pulo e cambalhota de lado (ferramentas/gerar_captura.py)
static func _captura() -> AnimationLibrary:
	if not _gestos.has("c"):
		var n := (load(PASTA + "captura.glb") as PackedScene).instantiate()
		var ap := n.find_child("AnimationPlayer", true, false) as AnimationPlayer
		var b := ap.get_animation_library(ap.get_animation_library_list()[0])
		for a: String in ["lado_e", "lado_d"]:
			b.get_animation(a).loop_mode = Animation.LOOP_LINEAR
		_gestos["c"] = b
		n.free()
	return _gestos["c"]

static func _biblioteca(mulher: bool) -> AnimationLibrary:
	var q := "gestos_m" if mulher else "gestos_h"
	if not _gestos.has(q):
		var n := (load(PASTA + q + ".glb") as PackedScene).instantiate()
		var ap := n.find_child("AnimationPlayer", true, false) as AnimationPlayer
		var b := ap.get_animation_library(ap.get_animation_library_list()[0])
		for a: String in b.get_animation_list():
			b.get_animation(a).loop_mode = Animation.LOOP_LINEAR
		_gestos[q] = b
		n.free()
	return _gestos[q]

## Entra num gesto captado (fala1, olha, sentado, agachado...) misturando com o que estava fazendo. Vazio = volta ao normal
func gesto(nome: String, mistura := 0.4) -> void:
	if nome == gesto_agora:
		return
	gesto_agora = nome
	_gesto_vel = 1.0 / maxf(mistura, 0.02)
	if nome == "":
		_gesto_quer = 0.0
		return
	if not _biblioteca(MULHERES.has(_nome)).has_animation(nome):
		nome = "espera1"
	var vago := 0 if _gesto_lado > 0.5 else 1
	if _gesto_tem < 0.02:
		_gesto_lado = float(vago)
	_gesto_no[vago].animation = "g/" + nome
	_gesto_quer = 1.0
	_gesto_alvo = float(vago)

func duracao_do_gesto(nome: String) -> float:
	var b := _biblioteca(MULHERES.has(_nome))
	return b.get_animation(nome).length if b.has_animation(nome) else 0.0

func _no(nome: String) -> AnimationNodeAnimation:
	var n := AnimationNodeAnimation.new()
	n.animation = nome
	return n

static func _recortar(origem: Animation, de: float, ate: float) -> Animation:
	var a := Animation.new()
	var dura := absf(ate - de)
	a.length = dura
	for i in origem.get_track_count():
		var tipo := origem.track_get_type(i)
		var j := a.add_track(tipo)
		a.track_set_path(j, origem.track_get_path(i))
		var n := maxi(2, roundi(dura * 30.0))
		for k in n + 1:
			var t := dura * k / n
			var o := lerpf(de, ate, float(k) / n)      # de maior que ate: o clipe sai de tras pra frente
			match tipo:
				Animation.TYPE_POSITION_3D: a.position_track_insert_key(j, t, origem.position_track_interpolate(i, o))
				Animation.TYPE_ROTATION_3D: a.rotation_track_insert_key(j, t, origem.rotation_track_interpolate(i, o))
				Animation.TYPE_SCALE_3D: a.scale_track_insert_key(j, t, origem.scale_track_interpolate(i, o))
	return a

## Um clipe seguido do outro
static func _emendar(a: Animation, b: Animation) -> Animation:
	var fim := a.length
	a.length = fim + b.length
	for i in b.get_track_count():
		var j := a.find_track(b.track_get_path(i), b.track_get_type(i))
		if j < 0:
			continue
		var n := maxi(2, roundi(b.length * 30.0))
		for k in range(1, n + 1):
			var o := b.length * k / n
			match b.track_get_type(i):
				Animation.TYPE_POSITION_3D: a.position_track_insert_key(j, fim + o, b.position_track_interpolate(i, o))
				Animation.TYPE_ROTATION_3D: a.rotation_track_insert_key(j, fim + o, b.rotation_track_interpolate(i, o))
				Animation.TYPE_SCALE_3D: a.scale_track_insert_key(j, fim + o, b.scale_track_interpolate(i, o))
	return a

## Um ciclo de passada com 1 segundo, comecando em outro ponto do clipe
static func _passada(origem: Animation, comeco: float) -> Animation:
	var a := Animation.new()
	a.length = 1.0
	a.loop_mode = Animation.LOOP_LINEAR
	for i in origem.get_track_count():
		var tipo := origem.track_get_type(i)
		var j := a.add_track(tipo)
		a.track_set_path(j, origem.track_get_path(i))
		for k in 33:
			var t := k / 32.0
			var de := fposmod(comeco + t, 1.0) * origem.length
			match tipo:
				Animation.TYPE_POSITION_3D: a.position_track_insert_key(j, t, origem.position_track_interpolate(i, de))
				Animation.TYPE_ROTATION_3D: a.rotation_track_insert_key(j, t, origem.rotation_track_interpolate(i, de))
				Animation.TYPE_SCALE_3D: a.scale_track_insert_key(j, t, origem.scale_track_interpolate(i, de))
	return a

static func _congelar_pose(origem: Animation, t: float) -> Animation:
	var a := Animation.new()
	a.length = 1.0
	a.loop_mode = Animation.LOOP_LINEAR
	for i in origem.get_track_count():
		var tipo := origem.track_get_type(i)
		var j := a.add_track(tipo)
		a.track_set_path(j, origem.track_get_path(i))
		match tipo:
			Animation.TYPE_POSITION_3D: a.position_track_insert_key(j, 0.0, origem.position_track_interpolate(i, t))
			Animation.TYPE_ROTATION_3D: a.rotation_track_insert_key(j, 0.0, origem.rotation_track_interpolate(i, t))
			Animation.TYPE_SCALE_3D: a.scale_track_insert_key(j, 0.0, origem.scale_track_interpolate(i, t))
	return a

func _criar_areas(dono: Node, camada: int) -> void:
	for a: Array in AREAS:
		var b := esqueleto.find_bone(a[0])
		var preso := BoneAttachment3D.new()
		preso.bone_name = a[0]
		esqueleto.add_child(preso)
		var area := Area3D.new()
		area.collision_layer = camada
		area.collision_mask = 0
		area.monitoring = false
		area.set_meta("dono", dono)
		area.set_meta("parte", a[3])
		area.set_meta("osso", a[0])
		var forma := CollisionShape3D.new()
		if a[1] == "":
			var e := SphereShape3D.new()
			e.radius = a[2]
			forma.shape = e
			forma.position = Vector3(0, 0.12, 0.02)
		else:
			var de := esqueleto.get_bone_global_rest(b)
			var ate := de.affine_inverse() * esqueleto.get_bone_global_rest(esqueleto.find_bone(a[1])).origin
			var c := CapsuleShape3D.new()
			c.radius = a[2]
			c.height = maxf(ate.length() + a[2], a[2] * 2.0)
			forma.shape = c
			forma.position = ate * 0.5
			forma.quaternion = ModMira.arco(Vector3.UP, ate.normalized())
		area.add_child(forma)
		preso.add_child(area)
		_areas.append(area)

func _process(delta: float) -> void:
	if _perigo > 0.5 or _marcado:
		_marcar(_perigo > 0.5 and Tempo.intensidade() > 0.02)
	_por_mancha()
	_caminhar(delta)
	if not queda and (_de_olho == null or _pulados == 0):
		expressao.atualizar(delta)
	if _gesto_tem > 0.0 or _gesto_quer > 0.0:
		_gesto_tem = move_toward(_gesto_tem, _gesto_quer, delta * _gesto_vel)
		_gesto_lado = move_toward(_gesto_lado, _gesto_alvo, delta * _gesto_vel)
		arvore.set("parameters/gesto/blend_amount", smoothstep(0.0, 1.0, _gesto_tem))
		arvore.set("parameters/gesto_ab/blend_amount", smoothstep(0.0, 1.0, _gesto_lado))
	mira.recuo = move_toward(mira.recuo, 0.0, delta * (3.0 + mira.recuo * 9.0))
	mira.recuo_e = move_toward(mira.recuo_e, 0.0, delta * (3.0 + mira.recuo_e * 9.0))
	mira.golpe = move_toward(mira.golpe, 0.0, delta * 1.75)
	golpeando = maxf(0.0, golpeando - delta)
	if not queda:
		_descansar(delta)
	var ficha: Dictionary = Armas.T.get(arma_tipo, {})
	mira.longa = move_toward(mira.longa, 1.0 if ficha.get("longa", false) else 0.0, delta * 6.0)
	mira.dupla = move_toward(mira.dupla, 1.0 if arma_dupla else 0.0, delta * 6.0)
	if _dor > 0.0:
		_dor = maxf(0.0, _dor - delta * 5.0)
		for m in _materiais:
			m.set_shader_parameter("dor", _dor)
	if _de_olho and not queda:
		_mexer(delta)

var _giro_passo := 0.0            ## quanto o quadril virou pro lado em que ele anda
var _pra_tras := false
var _marcha := 0.0                ## -1 recuando, 0 parado, 1 correndo, ja suavizado
var abaixado := 0.0               ## 0 em pe, 1 agachado
const VIRA := 1.36                ## o maximo que o quadril vira (78 graus); o resto quem faz e o tronco

var _indo := []                   ## [pontos que faltam, velocidade, o que fazer quando chega]
## Vai andando ate la pelas proprias pernas, passando por cada ponto
func ir_ate(pontos: Array, vel := 1.5, no_fim := Callable()) -> void:
	gesto("", 0.25)
	_indo = [pontos.duplicate(), vel, no_fim]

func _caminhar(d: float) -> void:
	if _indo.is_empty():
		return
	var pts: Array = _indo[0]
	var falta: Vector3 = (pts[0] as Vector3) - global_position
	falta.y = 0.0
	var passo: float = float(_indo[1]) * d
	if falta.length() <= passo + 0.04:
		pts.pop_front()
		if pts.is_empty():
			var f: Callable = _indo[2]
			_indo = []
			locomover(Vector2.ZERO)
			if f.is_valid():
				f.call()
		return
	var pra := falta.normalized()
	global_position += pra * passo
	global_position.y = move_toward(global_position.y, (pts[0] as Vector3).y, passo)
	rotation.y = rotate_toward(rotation.y, atan2(pra.x, pra.z), d * 7.0)
	locomover(Vector2(0, float(_indo[1]) / 5.2))

## v: velocidade local (x direita, y frente; 1 = correndo); ritmo: pressa do relogio de quem se mexe.
## O quadril vira pra onde ele vai e a perna corre inteira pra la, ate de lado; o tronco e a arma ficam na mira. Pra tras, vira ao contrario e recua
func locomover(v: Vector2, ritmo := 1.0) -> void:
	var d := get_process_delta_time() * ritmo
	var q := v.length()
	var alvo := 0.0
	var a := atan2(v.x, v.y)
	if q > 0.06:
		# de lado puro e sempre corrida pra frente com o quadril virado; so a diagonal de tras recua
		_pra_tras = absf(a) > (1.85 if not _pra_tras else 1.68)
		alvo = clampf(a - signf(a) * PI if _pra_tras else a, -VIRA, VIRA)
	_giro_passo = lerpf(_giro_passo, alvo, 1.0 - exp(-13.0 * d))
	# trocar de frente pra re passa pelo parado, nunca de um quadro pro outro
	_marcha = lerpf(_marcha, -q if _pra_tras else q, 1.0 - exp(-16.0 * d))
	var m := absf(_marcha)
	modelo.rotation.y = -_giro_passo
	arvore.set("parameters/corrida/blend_position", _marcha)
	# passadas por segundo: devagar acompanha o chao, na corrida fica no compasso de sempre
	arvore.set("parameters/ritmo/scale", ritmo * (lerpf(0.75, 1.42, smoothstep(0.0, 0.8, m)) if _marcha < 0.0 else lerpf(0.85, 1.46, smoothstep(0.05, 0.92, m))))
	arvore.set("parameters/baixo/blend_position", clampf(m * 6.0, 0.0, 1.0))
	arvore.set("parameters/ritmo_baixo/scale", ritmo * clampf(m * 5.2 / 0.85, 1.0, 2.3) * (-1.0 if _marcha < 0.0 else 1.0))
	arvore.set("parameters/abaixa/blend_amount", smoothstep(0.0, 1.0, abaixado))

const CAMADA_GENTE := 1 << 6         ## so a mancha de sangue da ferida enxerga esta camada visual
var _sumico := 0.0
var _vidros: Array[MeshInstance3D] = []      ## armacao e lente do oculos
## Fica rendado quando a camera encosta (0 = inteiro, 1 = some)
func sumico(q: float) -> void:
	q = clampf(q, 0.0, 0.92)
	if absf(q - _sumico) < 0.01:
		return
	_sumico = q
	for m in _materiais:
		m.set_shader_parameter("sumico", q)
	for o in _vidros:
		o.visible = q < 0.3

func voar(peso: float) -> void:
	arvore.set("parameters/voo/blend_amount", peso)

const ROLA := {"frente": "Roll", "tras": "rola_tras", "dir": "c/rola_dir", "esq": "c/rola_esq"}
func rolar(duracao: float, pra := "frente") -> void:
	_acao(ROLA[pra], 1.333 / duracao, 0.10, 0.20)

const LEVANTA := {"frente": 1.75, "costas": 1.9, "dir": 1.9, "esq": 1.9}
## pra = como ele esta caido: de brucos (frente), de costas, ou deitado sobre o lado direito ou esquerdo
func levantar(duracao: float, pra := "costas") -> void:
	_acao("c/levanta_" + pra, float(LEVANTA[pra]) / duracao, 0.02, 0.32)

func _acao(clipe: String, pressa: float, entra: float, sai: float) -> void:
	_no_rolar.animation = clipe
	_filtro_rolar.fadein_time = entra
	_filtro_rolar.fadeout_time = sai
	arvore.set("parameters/ritmo_rolar/scale", pressa)
	arvore.set("parameters/rolar/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE)

## Pulo: t = ponto do clipe em segundos, peso = quanto dele aparece
func pular(t: float, peso: float) -> void:
	arvore.set("parameters/pulo/blend_amount", peso)
	if peso > 0.001:
		arvore.set("parameters/pulo_t/seek_request", t)
	if bracos:
		bracos.t = t
		bracos.peso = peso

static var _anda := {}
## Quanto o corpo ja andou (x direita, z frente, em metros) nessa altura do levantar
static func andou_levantando(pra: String, u: float) -> Vector2:
	if _anda.is_empty():
		_anda = JSON.parse_string(FileAccess.get_file_as_string(PASTA + "captura.json"))
	var l: Array = _anda["levanta_" + pra]
	var x := clampf(u, 0.0, 1.0) * (l.size() - 1)
	var i := mini(int(x), l.size() - 2)
	var a := Vector2(l[i][0], l[i][1])
	return a.lerp(Vector2(l[i + 1][0], l[i + 1][1]), x - i) * Vector2(-1, 1)

func parar_rolar() -> void:
	arvore.set("parameters/rolar/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FADE_OUT)

## O golpe ja bateu e ele quer andar: larga o resto da volta, senao o corpo sai andando com os pes plantados
func soltar_golpe() -> void:
	if golpeando <= 0.0 or arma_tipo != "" and Armas.T[arma_tipo].get("longa", false):
		return
	golpeando = 0.0
	arvore.set("parameters/golpe/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FADE_OUT)

## Comeca uma pancada. Devolve [quanto falta pro acerto, quanto dura]
func golpear(qual: String, andando: bool) -> Array:
	if qual == "coronhada":
		mira.golpe = 1.0
		return [0.23, 0.57]
	var g: Array = GOLPES[qual]
	_no_golpe.animation = qual
	_filtro_golpe.filter_enabled = andando and not g[4]       # soco andando mexe so da cintura pra cima
	var ritmo: float = RITMOS[qual][0]
	arvore.set("parameters/ritmo_golpe/scale", ritmo)
	arvore.set("parameters/golpe/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE)
	golpeando = arvore.get_animation(qual).length / ritmo
	var acerta: float = (g[3] - g[1]) / ritmo
	return [acerta, minf(golpeando, acerta + float(RITMOS[qual][1]))]

func sentir() -> void:
	_dor = 1.0
	arvore.set("parameters/dor/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE)

func boca_da_arma(esquerda := false) -> Vector3:
	if esquerda and pistola_e:
		return esqueleto.global_transform * (_pose(mira._mao_e) * (pistola_e.transform * pistola_e.boca()))
	return esqueleto.global_transform * (_pose(_osso_arma) * _boca_arma)

## Janela de onde a capsula pula
func janela_da_arma(esquerda := false) -> Vector3:
	if esquerda and pistola_e:
		return esqueleto.global_transform * (_pose(mira._mao_e) * (pistola_e.transform * pistola_e.janela()))
	return esqueleto.global_transform * (_pose(_osso_arma) * (pistola.transform * pistola.janela()))

func _pose(osso: int) -> Transform3D:
	return mira.poses.get(osso, esqueleto.get_bone_global_pose(osso))

func posicao(osso: String) -> Vector3:
	return esqueleto.global_transform * _pose(esqueleto.find_bone(osso)).origin

func derrubar(velocidade: Vector3, osso: String, impulso: Vector3) -> void:
	for a in _areas:
		a.collision_layer = 0
	if _de_olho:
		esqueleto.modifier_callback_mode_process = Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_IDLE
	queda = Queda.new()
	add_child(queda)
	queda.soltar(self, velocidade, osso, impulso)
