class_name Filme
extends Node
## Cena de cinema com o jogo rodando: planos com zoom, lente torta e tremor, um atras do outro.
## Cada plano: {de, ate, pra, lente: [abre, fecha], torce: [a, b], rola: [a, b], dur, fala, folga, faz, tremor, tempo}
## pra pode ser um ponto ou um Boneco (ai a camera olha pro rosto). E ou espaco pula; o que estiver em "faz" acontece do mesmo jeito.

var fase: Fase
var planos: Array = []
var no_fim := Callable()
var _i := -1
var _t := 0.0
var _aberta := 0.0            ## ha quanto tempo a cena comecou: o mesmo aperto que abriu nao pode pular
var _semente := FastNoiseLite.new()
var _antes_ativo := true
var _rebatedor: OmniLight3D

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	process_priority = 50
	_semente.frequency = 1.0
	_antes_ativo = fase.jogador.ativo
	fase.jogador.ativo = false
	fase.jogador.velocity = Vector3.ZERO
	fase.jogador.filmando = true
	fase.jogador.boneco.visible = true
	fase.tela.cinema(true)
	# Luz curta de rosto. Sai da cena junto com a câmera de cinema.
	_rebatedor = OmniLight3D.new()
	_rebatedor.light_cull_mask = Fase.SO_GENTE
	_rebatedor.light_volumetric_fog_energy = 0.0
	_rebatedor.light_color = Color("ffdfb8")
	_rebatedor.omni_range = 1.85
	_rebatedor.light_specular = 0.35
	_rebatedor.visible = false
	add_child(_rebatedor)
	_proximo()

func _proximo() -> void:
	_i += 1
	_t = 0.0
	if _i >= planos.size():
		_acabar()
		return
	var p: Dictionary = planos[_i]
	Tempo.drama = p.get("tempo", 1.0)
	if p.has("faz"):
		(p["faz"] as Callable).call()
	if p.has("fala"):
		if p["pra"] is Boneco and String(p["fala"]).contains(":"):
			(p["pra"] as Boneco).expressao.falar(maxf(p["dur"], Som.duracao_da_voz(p["fala"])))
		fase.tela.narrar(p["fala"], p.get("folga", 1.2))

func _acabar() -> void:
	set_process(false)
	Tempo.drama = 1.0
	fase.tela.cinema(false)
	fase.tela.torcer(0.0)
	fase.jogador.filmando = false
	fase.jogador.ativo = _antes_ativo
	if no_fim.is_valid():
		no_fim.call()
	queue_free()

static func _ponto(v: Variant) -> Vector3:
	if v is Boneco:
		return (v as Boneco).posicao("Head") + Vector3.UP * 0.07
	if v is Node3D:
		return (v as Node3D).global_position
	return v

func _process(delta: float) -> void:
	if _i >= planos.size() or not is_instance_valid(fase.jogador):
		return
	var real := minf(delta / maxf(Engine.time_scale, 0.001), 0.05)
	_t += real
	_aberta += real
	if _aberta > 0.45 and (Input.is_action_just_pressed("usar") or Input.is_action_just_pressed("ui_accept")):
		while _i < planos.size() - 1:      # pula tudo, mas o que tinha que acontecer acontece
			_i += 1
			if planos[_i].has("faz"):
				(planos[_i]["faz"] as Callable).call()
		_i = planos.size()
		_acabar()
		return
	var p: Dictionary = planos[_i]
	var k := clampf(_t / p["dur"], 0.0, 1.0)
	var m := smoothstep(0.0, 1.0, k)
	var de := _ponto(p["de"])
	var onde := de.lerp(_ponto(p.get("ate", de)), m)
	var pra := _ponto(p["pra"])
	if p.has("pra2"):
		pra = pra.lerp(_ponto(p["pra2"]), m)
	var c := fase.jogador.camera
	var q: float = p.get("tremor", 0.15)
	var bal := Vector3(_semente.get_noise_2d(_t * 0.9, 3), _semente.get_noise_2d(_t * 0.9, 60), 0) * 0.02 * q
	if onde.distance_to(pra) > 0.02:
		c.global_transform = Transform3D(Basis.looking_at(pra - onde), onde)
	_rebatedor.visible = p["pra"] is Boneco and onde.distance_squared_to(pra) < 16.0
	if _rebatedor.visible:
		var lado := c.global_basis.x * 0.48
		_rebatedor.global_position = pra + c.global_basis.z * 0.84 - lado + Vector3.UP * 0.28
		_rebatedor.light_energy = 0.64
	var r: Array = _par(p, "rola", [0.0, 0.0])
	c.rotate_object_local(Vector3.BACK, deg_to_rad(lerpf(r[0], r[1], m)))
	c.rotate_object_local(Vector3.RIGHT, bal.x)
	c.rotate_object_local(Vector3.UP, bal.y)
	var l: Array = _par(p, "lente", [50.0, 50.0])
	c.fov = lerpf(l[0], l[1], m)
	var o: Array = _par(p, "torce", [0.0, 0.0])
	fase.tela.torcer(lerpf(o[0], o[1], m))
	if _t >= p["dur"]:
		_proximo()

## Aceita [de, ate] ou um numero so
static func _par(p: Dictionary, k: String, padrao: Array) -> Array:
	var v: Variant = p.get(k, padrao)
	return v if v is Array else [v, v]
