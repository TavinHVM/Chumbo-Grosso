class_name Boneco
extends Node3D
## O corpo visivel de jogador e capangas: modelo, materiais, animacao, areas de acerto e queda.
## Os modelos saem de ferramentas/gente_real.py (Microsoft Rocketbox + animacoes do Quaternius) e olham pra +Z.

## aspereza, luz por dentro da pele, verniz
const JEITO := {
	"Corpo": [0.75, 0.0, 0.0], "Cabeca": [0.5, 0.35, 0.0], "Fio": [0.55, 0.0, 0.0],
}

const PASTA := "res://assets/gente/"
## pancada: [animacao de origem, comeco, fim, hora do acerto, precisa do corpo todo]. O comeco pula a preparacao, que e lenta demais pra jogo
const GOLPES := {
	"soco_e": ["Punch_Left", 0.26, 0.80, 0.47, false], "soco_d": ["Punch_Right", 0.26, 0.80, 0.50, false],
	"chute": ["Kick_Right", 0.20, 0.90, 0.53, true], "corte": ["Sword_Slash", 0.10, 0.80, 0.36, false],
}
const RITMO_GOLPE := 1.18
const LEVANTA := [0.93, 1.333]        ## o fim do rolamento serve de levantar: senta, apoia o pe, sobe
const SHADER := preload("res://shaders/personagem.gdshader")
const GRAO := preload("res://assets/texturas/grao.jpg")
const SHADER_PELO := preload("res://shaders/pelo.gdshader")
const LACOS := ["Idle_Gun", "Idle_Gun_Pointing", "Idle_Neutral", "Run", "Run_Back", "Run_Left", "Run_Right", "Walk"]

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
var golpeando := 0.0            ## tempo que falta da pancada animada

func montar(nome: String, dono: Node, camada: int, tom := Color.WHITE) -> void:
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

## tipo vazio = mao livre
func empunhar(tipo: String, dupla := false) -> void:
	arma_tipo = tipo
	arma_dupla = dupla
	for a: Arma in [pistola, pistola_e]:
		if is_instance_valid(a):
			a.queue_free()
	pistola = null
	pistola_e = null
	if tipo != "":
		pistola = Arma.nova(tipo)
		# no osso da mao o cano aponta pra +Y e o topo da arma pra -X; na esquerda o topo vai pra +X
		pistola.transform = Transform3D(Basis(Vector3(0, 1, 0), Vector3(-1, 0, 0), Vector3(0, 0, 1)), Vector3(-0.036, 0.1, -0.022))
		_suporte[0].add_child(pistola)
		_boca_arma = pistola.transform * pistola.boca()
		if dupla:
			pistola_e = Arma.nova(tipo)
			pistola_e.transform = Transform3D(Basis(Vector3(0, 1, 0), Vector3(1, 0, 0), Vector3(0, 0, -1)), Vector3(0.036, 0.1, -0.022))
			_suporte[1].add_child(pistola_e)

func _vestir(nome: String, tom: Color) -> void:
	for m: MeshInstance3D in esqueleto.find_children("*", "MeshInstance3D", true, false):
		if m.get_parent() != esqueleto:
			continue
		m.extra_cull_margin = 1.5
		var parte := String(m.name)
		var arq: String = {
						"Corpo": "corpo_" + nome, "Cabeca": "cabeca_" + nome, "Fio": "fio_" + nome,
		}[parte]
		var pelo := parte == "Fio"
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
		mat.set_shader_parameter("tom", tom if parte == "Corpo" else Color(0.5, 0.48, 0.46) if pelo and nome == "professor" else Color.WHITE)
		mat.set_shader_parameter("aspereza", JEITO[parte][0])
		mat.set_shader_parameter("pele", JEITO[parte][1])
		mat.set_shader_parameter("verniz", JEITO[parte][2])
		m.set_surface_override_material(0, mat)
		_materiais.append(mat)

func _animar() -> void:
	var ap := modelo.find_child("AnimationPlayer", true, false) as AnimationPlayer
	for n: String in LACOS:
		ap.get_animation(n).loop_mode = Animation.LOOP_LINEAR
	ap.play("Idle_Gun_Pointing")
	ap.seek(0.0, true)
	mira = ModMira.new()
	mira.guardar_referencia(esqueleto)
	ap.stop()
	if not ap.has_animation("voo"):
		var bib := ap.get_animation_library(ap.get_animation_library_list()[0])
		bib.add_animation("voo", _congelar_pose(ap.get_animation("Run"), 0.13))
		bib.add_animation("levanta", _recortar(ap.get_animation("Roll"), LEVANTA[0], LEVANTA[1]))
		for g: String in GOLPES:
			if ap.has_animation(GOLPES[g][0]):
				bib.add_animation(g, _recortar(ap.get_animation(GOLPES[g][0]), GOLPES[g][1], GOLPES[g][2]))

	var corrida := AnimationNodeBlendSpace2D.new()
	for p: Array in [["Idle_Gun", Vector2.ZERO], ["Walk", Vector2(0, 0.4)], ["Run", Vector2(0, 1)], ["Run_Back", Vector2(0, -1)], ["Run_Left", Vector2(-1, 0)], ["Run_Right", Vector2(1, 0)]]:
		corrida.add_blend_point(_no(p[0]), p[1], -1, p[0])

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
	r.connect_node("voo", 0, "ritmo")
	r.connect_node("voo", 1, "pose_voo")
	r.connect_node("ritmo_rolar", 0, "anim_rolar")
	r.connect_node("rolar", 0, "voo")
	r.connect_node("rolar", 1, "ritmo_rolar")
	r.connect_node("dor", 0, "rolar")
	r.connect_node("dor", 1, "anim_dor")
	# pancada por cima de tudo
	_no_golpe = _no("soco_d")
	_filtro_golpe = AnimationNodeOneShot.new()
	_filtro_golpe.fadein_time = 0.05
	_filtro_golpe.fadeout_time = 0.22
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
	esqueleto.add_child(mira)
	if esqueleto.find_bone("Aba0_0") >= 0:
		aba = ModAba.new()
		aba.preparar(esqueleto)
		esqueleto.add_child(aba)

func _no(nome: String) -> AnimationNodeAnimation:
	var n := AnimationNodeAnimation.new()
	n.animation = nome
	return n

static func _recortar(origem: Animation, de: float, ate: float) -> Animation:
	var a := Animation.new()
	a.length = ate - de
	for i in origem.get_track_count():
		var tipo := origem.track_get_type(i)
		var j := a.add_track(tipo)
		a.track_set_path(j, origem.track_get_path(i))
		var n := maxi(2, roundi((ate - de) * 30.0))
		for k in n + 1:
			var t := (ate - de) * k / n
			match tipo:
				Animation.TYPE_POSITION_3D: a.position_track_insert_key(j, t, origem.position_track_interpolate(i, de + t))
				Animation.TYPE_ROTATION_3D: a.rotation_track_insert_key(j, t, origem.rotation_track_interpolate(i, de + t))
				Animation.TYPE_SCALE_3D: a.scale_track_insert_key(j, t, origem.scale_track_interpolate(i, de + t))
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
	_por_mancha()
	mira.recuo = move_toward(mira.recuo, 0.0, delta * (3.0 + mira.recuo * 9.0))
	mira.recuo_e = move_toward(mira.recuo_e, 0.0, delta * (3.0 + mira.recuo_e * 9.0))
	mira.golpe = move_toward(mira.golpe, 0.0, delta * 1.75)
	golpeando = maxf(0.0, golpeando - delta)
	var ficha: Dictionary = Armas.T.get(arma_tipo, {})
	mira.longa = move_toward(mira.longa, 1.0 if ficha.get("longa", false) else 0.0, delta * 6.0)
	mira.dupla = move_toward(mira.dupla, 1.0 if arma_dupla else 0.0, delta * 6.0)
	if _dor > 0.0:
		_dor = maxf(0.0, _dor - delta * 5.0)
		for m in _materiais:
			m.set_shader_parameter("dor", _dor)

## v: velocidade local normalizada (x direita, y frente); ritmo: velocidade da passada
func locomover(v: Vector2, ritmo: float) -> void:
	arvore.set("parameters/corrida/blend_position", v)
	arvore.set("parameters/ritmo/scale", ritmo)

func voar(peso: float) -> void:
	arvore.set("parameters/voo/blend_amount", peso)

func rolar(duracao: float) -> void:
	_no_rolar.animation = "Roll"
	_filtro_rolar.fadein_time = 0.08
	_filtro_rolar.fadeout_time = 0.16
	arvore.set("parameters/ritmo_rolar/scale", 1.333 / duracao)
	arvore.set("parameters/rolar/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE)

func levantar(duracao: float) -> void:
	_no_rolar.animation = "levanta"
	_filtro_rolar.fadein_time = 0.20
	_filtro_rolar.fadeout_time = 0.34
	arvore.set("parameters/ritmo_rolar/scale", (LEVANTA[1] - LEVANTA[0]) / duracao)
	arvore.set("parameters/rolar/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE)

func parar_rolar() -> void:
	arvore.set("parameters/rolar/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FADE_OUT)

## Comeca uma pancada. Devolve [quanto falta pro acerto, quanto dura]
func golpear(qual: String, andando: bool) -> Array:
	if qual == "coronhada":
		mira.golpe = 1.0
		return [0.23, 0.57]
	var g: Array = GOLPES[qual]
	_no_golpe.animation = qual
	_filtro_golpe.filter_enabled = andando and not g[4]
	arvore.set("parameters/ritmo_golpe/scale", RITMO_GOLPE)
	arvore.set("parameters/golpe/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE)
	golpeando = (g[2] - g[1]) / RITMO_GOLPE
	return [(g[3] - g[1]) / RITMO_GOLPE, golpeando]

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
	queda = Queda.new()
	add_child(queda)
	queda.soltar(self, velocidade, osso, impulso)
