extends Fase
## Fase 5: Praca Civica, sexta, meia-noite. Quem joga e a Celine.
## Quarto da alfaiataria, Avenida Goias, praca as escuras, Edificio Alencastro, terraco com a luneta, travessia e gabinete.
## Planta: ferramentas/pra_praca.py (centro em 0,0; z+ e o norte) e pra_predios.py.

const VOLTA := [
	[Vector3(18.6, 0.05, 77.4), 0.35],          # o quarto
	[Vector3(12.6, 0.05, 74.7), 0.5],           # avenida
	[Vector3(4.6, 0.05, 45.6), 0.0],            # boca da praca
	[Vector3(22.6, 0.05, 17.4), -0.6],          # casinha da fonte
	[Vector3(46.6, 0.05, 4.0), -1.57],          # saguao do Alencastro
	[Vector3(58.0, 10.25, 7.6), 1.2],           # terraco
	[Vector3(47.6, 10.25, 2.6), 1.57],          # terraco, depois do tamandua
	[Vector3(42.4, 0.05, 4.0), 1.57],           # de volta na calcada
	[Vector3(-6.4, 7.65, -40.6), 0.0],          # andaime, na janela do gabinete
]
const PECAS := "praca_pecas"
const CLARO := 4.6
const ESCURO := 2.9
const SOB := 10.2                 ## altura do terraco
const CABOS := [Vector3(-10.6, 0, -23.0), Vector3(11.4, 0, -22.6), Vector3(-9.4, 0, -37.2), Vector3(11.0, 0, -36.8)]
const ALTO_DO_BICHO := Vector3(1.0, 5.4, -35.0)

var _mapa: Dictionary
var _chave := {"POSTES": true, "CORETO": true, "FONTE": false}
var _luz_dos_postes: Array[Light3D] = []
var _luz_do_coreto: Array[Light3D] = []
var _bicho: Node3D
var _murcho: LonaQueCai
var _cabos: Array[Cabo] = []
var _soltos := 0
var _perua: Node3D
var _carregadores: Array[Boneco] = []
var _agua: GPUParticles3D
var _voz_da_agua: AudioStreamPlayer3D
var _facas := {}
var _etapa := ""
var _brasa: OmniLight3D
var _rondas: Array[Capanga] = []

func quem_joga() -> String:
	return "celine"

func bagagem() -> Dictionary:
	return {"pistola": 1}

func nascimento() -> Array:
	return VOLTA[mini(marco, VOLTA.size() - 1)]

func area_de_andar() -> AABB:
	# os 5 cm tiram a grade de cima da quina das lajes: sem eles o corredor do Alencastro sai cortado (rodar.py caminho praca)
	return AABB(Vector3(-43.05, -0.6, -51.05), Vector3(104.0, 12.6, 136))

func aviso_de_espera() -> String:
	return "Acendendo os postes..."

func elenco() -> Dictionary: return super().merged({13: 1, 14: 3})

func camera_do_menu() -> Array:
	return [Vector3(9.0, 1.2, 40.0), Vector3(0, 5.0, 0), 58.0]

## Cabo de aco que segura o bicho. Um tiro na bandeirinha e ele vai embora
class Cabo extends StaticBody3D:
	var linha: MeshInstance3D
	var solta: Callable
	func levar_bala(pos: Vector3, _dir: Vector3) -> bool:
		if linha == null or Fase.marco < 5:
			return false
		linha.queue_free()
		linha = null
		Efeitos.faisca(pos, Vector3.UP)
		Som.em("pra_cabo", pos, 12.0)
		solta.call()
		return true

func montar() -> void:
	raio_de_andar = 0.4
	celula = 0.2
	armas_da_turma = ["pistola", "pistola", "revolver", "metralha"]
	clima(CLARO, 4.8, 0.89, 2.1)
	_ambiente.glow_intensity = 0.58
	_ambiente.tonemap_exposure = 2.51
	_ambiente.fog_density = 0.0085
	_ambiente.ambient_light_energy = 1.25
	carregar("praca")
	DetalhesPraca.montar(self)
	luz(Vector3(16.11, 2.26, 73.81), Color("b2bfd1"), 0.53, 4.6, false)
	_mapa = JSON.parse_string(FileAccess.get_file_as_string(Cenario.PASTA + "praca_mapa.json"))
	_pisos()
	_rampas()
	_luzes()
	porta(Vector3(15.0, 0, 75.46), 90, false)                       # quarto > avenida
	_fonte()
	_tamandua()
	_casinha()
	_gente()
	_quarto()
	_roteiro()
	chuva(Vector3(0, 0, 0), Vector3(34, 0, 34), 4200)
	chuva(Vector3(0, 0, 63), Vector3(15, 0, 21), 1800)
	sonda(Vector3(0, 4, 0), Vector3(90, 18, 90), false)
	sonda(Vector3(0, 4, 63), Vector3(31, 14, 42), false)
	sonda(Vector3(18.3, 1.6, 76), Vector3(6.6, 3.0, 8), true)
	sonda(Vector3(49.6, 1.6, 6), Vector3(9, 3.2, 17), true)
	sonda(Vector3(49, 8.4, 2), Vector3(7.6, 3.2, 21), true)
	if marco >= 3:
		_chave = {"POSTES": false, "CORETO": true, "FONTE": true}
		_mudar_postes(true)
		_mudar_fonte()
	if marco >= 6:
		_bicho.visible = false
		_murcho.visible = true
		_murcho.quando = _murcho.quadros
		for c: Cabo in _cabos:
			if c.linha:
				c.linha.queue_free()
				c.linha = null

func _pisos() -> void:
	# A mureta mede 1,07 m. Só o corpo precisa de uma proteção mais alta na borda.
	for lado: Array in [[45.0, 3.0, 0.3, 24.0], [52.0, -9.0, 14.0, 0.3], [59.0, 0.0, 0.3, 18.0]]:
		solido(Vector3(lado[2], 0.48, lado[3]), Vector3(lado[0], SOB + 1.31, lado[1])).collision_layer = 1 << 8
	var asf := Obra.chao("asfalto_ruim", 4.2, Color(0.95, 0.96, 1.0), 1.0, 0.95, 1.0)
	var cal := Obra.chao("concreto", 2.4, Color("807c74"), 0.7, 0.85, 1.0)
	# calcadao da praca em faixas, asfalto em volta. O chao de verdade e um so
	piso(-48, 48, -44, 47, cal)
	piso(-16, 15, 47, 86, asf)
	piso(15, 22, 71, 81, cal)
	piso(48, 60, -10, 16, cal)
	var anel := MeshInstance3D.new()
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 72:
		for j in 3:
			var r0 := 34.3 + j * 3.07
			var r1 := r0 + 3.07
			var a := TAU * i / 72.0
			var b := TAU * (i + 1) / 72.0
			var q := [Vector3(cos(a) * r0, 0, sin(a) * r0), Vector3(cos(a) * r1, 0, sin(a) * r1), Vector3(cos(b) * r1, 0, sin(b) * r1), Vector3(cos(b) * r0, 0, sin(b) * r0)]
			for k: int in [0, 1, 2, 0, 2, 3]:
				st.set_normal(Vector3.UP)
				st.set_tangent(Plane(1, 0, 0, 1))
				st.set_uv(Vector2(q[k].x, q[k].z))
				st.add_vertex(q[k])
	anel.mesh = st.commit()
	anel.material_override = asf
	anel.position.y = 0.012
	add_child(anel)

func _rampas() -> void:
	for r: Array in _mapa["rampas"]:
		_rampa(Vector3((r[0] + r[1]) * 0.5, r[3], r[2]), Vector3((r[0] + r[1]) * 0.5, r[5], r[4]), r[1] - r[0])
	for r: Array in _mapa["rampas_x"]:
		_rampa(Vector3(r[2], r[3], (r[0] + r[1]) * 0.5), Vector3(r[4], r[5] + 0.06, (r[0] + r[1]) * 0.5), r[1] - r[0])     # um tico acima do pranchao, senao o pe engancha
	# degraus do palanque e do coreto
	for s: float in [-7.6, 7.6]:
		_rampa(Vector3(s, 0, -23.0), Vector3(s, 1.2, -25.05), 1.9)
	var k: Array = _mapa["coreto"]
	var d := Basis(Vector3.UP, deg_to_rad(k[2])) * Vector3.BACK
	var c := Vector3(k[0], 0, k[1])
	_rampa(c + d * 5.1, c + d * 3.5 + Vector3.UP * 0.9, 2.2)

func _rampa(a: Vector3, b: Vector3, larg: float) -> void:
	var s := StaticBody3D.new()
	s.add_to_group("chao_nav")
	add_child(s)
	s.look_at_from_position((a + b) * 0.5, b, Vector3.UP)
	Obra.colisor(s, Vector3(larg, 0.24, a.distance_to(b) + 0.1), Vector3(0, -0.12, 0))

func _luzes() -> void:
	for l: Light3D in find_children("*", "Light3D", true, false):
		if not l.has_meta("nota"):
			continue
		var n: Dictionary = l.get_meta("nota")
		if n.has("poste"):
			_luz_dos_postes.append(l)
			# do terraco a praca inteira tem que aparecer acesa
			l.distance_fade_begin = 75.0
			l.distance_fade_length = 15.0
			l.distance_fade_shadow = 16.0
		elif n.has("coreto"):
			_luz_do_coreto.append(l)
			l.distance_fade_begin = 75.0
		elif n.has("bicho") or l.position.z < -20.0:
			l.distance_fade_begin = 80.0
			l.distance_fade_shadow = 24.0
	for p: Array in _mapa["postes"]:
		halo(Vector3(p[0], p[1], p[2]), Vector2(2.2, 1.6), Color(1.0, 0.8, 0.5, 0.16))

func _peca(nome: String, pos: Vector3, giro := 0.0) -> Node3D:
	var n := Node3D.new()
	n.position = pos
	n.rotation_degrees.y = giro
	add_child(n)
	Cenario.por_peca(n, nome, Transform3D.IDENTITY, PECAS)
	return n

func _voz(nome: String, pos: Vector3, db: float, laco := false, alcance := 9.0) -> AudioStreamPlayer3D:
	var p := AudioStreamPlayer3D.new()
	var s := (load("res://assets/sons/%s.wav" % nome) as AudioStreamWAV).duplicate() as AudioStreamWAV
	if laco:
		s.loop_mode = AudioStreamWAV.LOOP_FORWARD
		s.loop_end = int(s.get_length() * s.mix_rate)
	p.stream = s
	p.volume_db = db
	p.unit_size = alcance
	p.bus = "Lugar"
	p.position = pos
	add_child(p)
	return p

# ------------------------------------------------------------------ casinha da fonte

func _no_quadro(q: Vector3) -> Vector3:
	var c: Array = _mapa["casinha"]
	return Vector3(c[0], 0, c[1]) + Basis(Vector3.UP, deg_to_rad(c[2])) * q

func _casinha() -> void:
	var i := 0
	for nome: String in ["POSTES", "CORETO", "FONTE"]:
		var f := Node3D.new()
		f.position = _no_quadro(Vector3(-0.2 + i * 0.4, 1.52, -0.855))
		f.rotation_degrees.y = _mapa["casinha"][2]
		add_child(f)
		Cenario.por_peca(f, "faca", Transform3D.IDENTITY, PECAS)
		_facas[nome] = f
		usavel(_no_quadro(Vector3(-0.35 + i * 0.55, 1.5, -0.7)), "Chave: " + nome, _virar_chave.bind(nome), 1.9, true)
		i += 1
	_mostrar_facas()

func _mostrar_facas() -> void:
	for nome: String in _facas:
		(_facas[nome] as Node3D).rotation.z = 0.0 if _chave[nome] else PI

func _virar_chave(nome: String) -> void:
	Som.em("ferrolho", (_facas[nome] as Node3D).position, 2.0, 0.7)
	var ligadas := 0
	for k: String in _chave:
		ligadas += int(_chave[k])
	if not _chave[nome] and ligadas >= 2:
		Efeitos.faisca((_facas[nome] as Node3D).position, Vector3.UP)
		Som.em("tambor", (_facas[nome] as Node3D).position, 0.0, 0.6)
		conversa([["São três chaves. O fusível aguenta duas.", 2.6]])
		return
	_chave[nome] = not _chave[nome]
	_mostrar_facas()
	match nome:
		"POSTES":
			_mudar_postes()
		"FONTE":
			_mudar_fonte()
		"CORETO":
			for l: Light3D in _luz_do_coreto:
				l.visible = _chave["CORETO"]
			if not _chave["CORETO"]:
				_vem_conferir()
	if _chave == {"POSTES": false, "CORETO": true, "FONTE": true} and marco < 3:
		marco = 3
		no_marco[jogador.quem] = jogador.fechar_mochila()
		_tarefa("Subir no Alencastro")
		_preparar_portaria()
		conversa([["GUTO: Moça, tá me ouvindo?", 0.8], ["CELINE: Senhora.", 0.8], ["GUTO: Senhora, tá me ouvindo?", 0.9], ["CELINE: Agora estou.", 1.0],
			["GUTO: Apagaram os postes.", 0.9], ["CELINE: Fui eu. Ande quando ouvir a fonte.", 2.0]])
		Som.tocar("pra_radio", -8.0)

func _mudar_postes(calado := false) -> void:
	var acesos: bool = _chave["POSTES"]
	for l: Light3D in _luz_dos_postes:
		l.visible = acesos
	var t := create_tween()
	t.tween_method(func(v: float) -> void: RenderingServer.global_shader_parameter_set("claridade", v), CLARO if not acesos else ESCURO, CLARO if acesos else ESCURO, 0.01 if calado else 0.2)
	if not calado:
		Som.em("tambor", jogador.global_position, 4.0, 0.5)
	for c: Capanga in _rondas:
		if is_instance_valid(c):
			c.vista = 24.0 if acesos else 10.0

func _mudar_fonte() -> void:
	var on: bool = _chave["FONTE"]
	_agua.emitting = on
	if on:
		_voz_da_agua.play()
	else:
		_voz_da_agua.stop()
	for c: Capanga in _rondas:
		if is_instance_valid(c):
			c.ouvido = 1.3 if on else 3.4

## Coreto apagado chama atencao: o guarda mais perto vem ver o quadro
func _vem_conferir() -> void:
	var melhor: Capanga = null
	for c: Capanga in _rondas:
		if is_instance_valid(c) and c.estado == Capanga.Estado.FOLGADO and (melhor == null or c.global_position.distance_to(jogador.global_position) < melhor.global_position.distance_to(jogador.global_position)):
			melhor = c
	if melhor:
		tela.narrar("GUARDA: Ô, o coreto apagou! Vou lá ver.", 2.0)
		melhor.acordar(1.5)

func _fonte() -> void:
	_voz_da_agua = _voz("pra_fonte", Vector3(15.5, 1.5, 16.5), 3.0, true, 8.0)
	_agua = GPUParticles3D.new()
	_agua.amount = 900 if Grafico.forte else 420
	_agua.lifetime = 1.35
	_agua.emitting = false
	_agua.position = Vector3(15.5, 0.55, 16.5)
	_agua.visibility_aabb = AABB(Vector3(-6, -1, -6), Vector3(12, 8, 12))
	var m := ParticleProcessMaterial.new()
	m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
	m.emission_ring_axis = Vector3.UP
	m.emission_ring_radius = 3.25
	m.emission_ring_inner_radius = 3.1
	m.emission_ring_height = 0.05
	m.direction = Vector3.UP
	m.spread = 4.0
	m.radial_velocity_min = -1.6
	m.radial_velocity_max = -1.3
	m.initial_velocity_min = 5.6
	m.initial_velocity_max = 6.4
	m.gravity = Vector3(0, -9.4, 0)
	m.scale_min = 0.5
	m.scale_max = 1.3
	_agua.process_material = m
	var q := QuadMesh.new()
	q.size = Vector2(0.09, 0.2)
	var mt := StandardMaterial3D.new()
	mt.albedo_texture = load("res://assets/texturas/brilho.png")
	mt.albedo_color = Color(0.72, 0.8, 0.9, 0.35)
	mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mt.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	q.material = mt
	_agua.draw_pass_1 = q
	add_child(_agua)

# ------------------------------------------------------------------ o tamandua

func _tamandua() -> void:
	_bicho = _peca("bicho_cheio", Vector3(1.0, 0, -35.2))
	_murcho = LonaQueCai.new()
	add_child(_murcho)
	_murcho.visible = false
	var aco := StandardMaterial3D.new()
	aco.albedo_color = Color("26282b")
	aco.metallic = 0.6
	aco.roughness = 0.5
	for p: Vector3 in CABOS:
		var e := _peca("estaca", p, randf_range(0, 360))
		e.rotation_degrees.y = 0.0
		var c := Cabo.new()
		c.position = p + Vector3.UP * 0.8
		add_child(c)
		Obra.colisor(c, Vector3(0.95, 1.1, 0.95), Vector3.ZERO)
		c.collision_layer = 1 << 7
		c.solta = _soltou_um
		var a := p + Vector3.UP * 0.9
		var b := ALTO_DO_BICHO + (p - ALTO_DO_BICHO).normalized() * 1.7 + Vector3.UP * 0.9
		var ci := CylinderMesh.new()
		ci.top_radius = 0.018
		ci.bottom_radius = 0.018
		ci.height = a.distance_to(b)
		ci.radial_segments = 6
		ci.material = aco
		var mi := MeshInstance3D.new()
		mi.mesh = ci
		add_child(mi)
		mi.look_at_from_position((a + b) * 0.5, b, Vector3.UP if absf((b - a).normalized().y) < 0.95 else Vector3.RIGHT)
		mi.rotate_object_local(Vector3.RIGHT, PI * 0.5)
		c.linha = mi
		_cabos.append(c)

func _soltou_um() -> void:
	_soltos += 1
	_tarefa("Soltar os cabos do tamanduá  %d/4" % _soltos)
	var g := [Vector3(-3, 0, 4), Vector3(4, 0, -5), Vector3(-6, 0, 6)]
	if _soltos < 4:
		var t := create_tween().set_trans(Tween.TRANS_SINE)
		t.tween_property(_bicho, "rotation_degrees", g[_soltos - 1] * 1.8, 0.7)
		t.tween_property(_bicho, "rotation_degrees", g[_soltos - 1], 0.9)
		return
	marco = 6
	no_marco[jogador.quem] = jogador.fechar_mochila()
	depois(0.5, _deita)

## O bicho perde o ar e deita devagar em cima de todo mundo
func _deita() -> void:
	var b := _bicho
	filmar([
		{"de": Vector3(-6.0, 1.5, -13.0), "ate": Vector3(-4.6, 1.4, -14.6), "pra": Vector3(0.6, 5.6, -34), "pra2": Vector3(0.4, 3.0, -30), "lente": [58, 66], "dur": 4.2, "faz": func() -> void:
			_voz("pra_bicho", b.global_position + Vector3.UP * 4, 10.0, false, 24.0).play()
			# solta o ultimo cabo, bambeia e perde o ar: dali em diante e a queda simulada
			var t := create_tween()
			t.tween_property(b, "rotation_degrees", Vector3(2.5, 0, -2.0), 0.25).set_trans(Tween.TRANS_SINE)
			t.tween_property(b, "rotation_degrees", Vector3.ZERO, 0.35).set_trans(Tween.TRANS_SINE)
			t.tween_callback(func() -> void:
				b.scale = Vector3.ONE
				b.visible = false
				_murcho.visible = true)
			t.tween_property(_murcho, "quando", _murcho.quadros * 0.62, 3.5)
			t.tween_callback(func() -> void:
				for k in 7:
					Efeitos.poeira_chao(Vector3(-6.0 + k * 2.2, 1.25, -24.6)))
			t.tween_property(_murcho, "quando", float(_murcho.quadros), 3.0)},
		{"de": Vector3(3.0, 11.6, -14.0), "ate": Vector3(2.0, 12.4, -13.0), "pra": Vector3(0, 1.6, -28), "lente": 52, "dur": 2.6, "fala": "GUARDA: Caiu tudo em cima da gente!\nGUARDA: Nélson! Cadê o Nélson?", "folga": 1.4},
	], func() -> void:
		conversa([["Quatro tiros. Nenhum em gente.", 2.4]], _o_da_brasa))

## Sobra um no telhado da Secretaria. Quem fuma avisa onde esta
func _o_da_brasa() -> void:
	_tarefa("Achar o atirador no telhado")
	var s: Array = _mapa["sentinela"]
	var p := Vector3(s[0], 13.05, s[2])
	_brasa = luz(p + Vector3(0.12, 1.62, 0.3), Color("ff4a18"), 1.6, 2.2, false)
	_brasa.distance_fade_enabled = false
	halo(_brasa.position, Vector2(0.55, 0.55), Color(1.0, 0.3, 0.08, 0.75))
	var h := get_child(get_child_count() - 1) as Node3D
	var t := create_tween().set_loops()
	t.tween_property(h, "scale", Vector3.ONE * 1.5, 1.1).set_trans(Tween.TRANS_SINE)
	t.tween_property(h, "scale", Vector3.ONE * 0.5, 1.7).set_trans(Tween.TRANS_SINE)
	var c := por_capanga(p, 0.7, 14, true, "awm", 40.0)
	c.teimoso = true
	c.caiu.connect(func(_c: Capanga, _t: String) -> void:
		t.kill()
		h.queue_free()
		_brasa.visible = false
		# A cena depende do atirador. Os homens do palanque podem continuar vivos.
		_etapa = ""
		depois(3.0, _ve_o_cido))
	conversa([["Telhado da Secretaria. Uma brasa de cigarro.", 2.6]])
	_etapa = "brasa"
	depois(9.0, func() -> void:
		if is_instance_valid(c) and c.estado != Capanga.Estado.MORTO:
			c.de_paz = false
			c.acordar())

## Pela luneta passa um homem magro, algemado, com o andar do Guto
func _ve_o_cido() -> void:
	_etapa = "cido"
	var cido := Boneco.new()
	add_child(cido)
	cido.montar("cido", self, 0)
	cido.empunhar("")
	cido.position = Vector3(16.4, 0, -40.3)
	cido.rotation.y = -PI / 2
	cido.gesto("anda")
	var g := Boneco.new()
	add_child(g)
	g.montar("guarda", self, 0)
	g.empunhar("")
	g.position = Vector3(17.6, 0, -40.7)
	g.rotation.y = -PI / 2
	g.gesto("anda")
	var l := luz(Vector3(12.0, 2.6, -38.6), Color("ffd9a0"), 2.2, 7.0, false)
	l.distance_fade_enabled = false
	var olho := Vector3(45.4, 11.7, -1.0)
	filmar([
		{"de": olho, "ate": olho, "pra": Vector3(15.8, 1.2, -40.4), "pra2": Vector3(12.0, 1.4, -40.4), "lente": [9.0, 7.0], "dur": 3.6, "faz": func() -> void:
			var t := create_tween().set_parallel()
			t.tween_property(cido, "position:x", 11.6, 3.7)
			t.tween_property(g, "position:x", 12.8, 3.7)},
		{"de": jogador.boneco.posicao("Head") + Vector3(-0.95, 0.05, 0.35), "ate": jogador.boneco.posicao("Head") + Vector3(-0.62, 0.05, 0.22), "pra": jogador.boneco, "lente": [34, 30], "dur": 2.4, "fala": "Se eu contar, ele entra gritando.", "folga": 1.2},
	], func() -> void:
		cido.queue_free()
		g.queue_free()
		l.queue_free()
		Som.tocar("pra_radio", -8.0)
		conversa([["GUTO: Tá vendo ele?", 0.4]])
		_tarefa("Responder no rádio")
		var u := {}
		u = usavel(jogador.global_position + Vector3.UP * 1.2, "Contar pra ele", func() -> void:
			Som.tocar("pra_radio", -8.0)
			conversa([["CELINE: Nada ainda.", 2.2], ["O resto eu só não tinha contado.\nIsto foi mentira.", 2.8]], _hora_de_descer), 40.0)
		u["pos"] = jogador.global_position + jogador._dir_mundo(Vector2(0, 1)) * 0.2 + Vector3.UP * 1.2)

func _hora_de_descer() -> void:
	if _etapa == "descida":
		return
	# A calçada também é cruzada na ida. Arma o ponto de volta só na descida.
	_preparar_travessia()
	gatilho(Vector3(43.0, 1, 4.0), Vector3(3.0, 3, 8.0), func() -> void:
		_tarefa("Chegar no gabinete")
		_travessia(), 7)
	_etapa = "descida"
	_tarefa("Descer e atravessar a praça")
	armas_da_turma = ["ak", "pistola", "metralha", "ak"]
	por_capanga(Vector3(55.0, 6.85, -4.0), 0.0, 11, false, "ak").acordar(1.0)
	por_capanga(Vector3(50.0, 3.45, 11.5), 0.0, 10, false, "metralha")
	por_capanga(Vector3(48.2, 0.05, 11.8), 1.6, 12, false, "spas")

# ------------------------------------------------------------------ gente

func _ronda(pontos: Array, tipo: int, arma := "pistola") -> Capanga:
	var c := por_capanga(pontos[0], randf() * TAU, tipo, false, arma)
	c.ronda = pontos
	c.vista = 24.0 if _chave["POSTES"] else 10.0
	c.ouvido = 3.4
	_rondas.append(c)
	_lanterna(c)
	return c

func _lanterna(c: Capanga) -> void:
	var l := SpotLight3D.new()
	l.light_color = Color("ffe9c0")
	l.light_energy = 4.0
	l.light_specular = 0.18
	l.spot_range = 13.0
	l.spot_angle = 21.0
	l.spot_attenuation = 0.7
	l.shadow_enabled = false
	l.set_meta("sem_sombra", true)
	l.light_volumetric_fog_energy = 1.35
	l.position = Vector3(-0.22, 1.12, 0.35)
	l.rotation_degrees = Vector3(-17, 180, 0)
	c.boneco.add_child(l)
	c.caiu.connect(func(_c: Capanga, _t: String) -> void:
		if is_instance_valid(l):
			l.light_energy = 1.2)

func _gente() -> void:
	var j := Travado.Jeito
	travado(Vector3(-13.6, 0, 63.2), 90, 1, j.SENTADO, "trava1")
	travado(Vector3(-12.6, 0, 48.6), 40, 2, j.EM_PE, "trava3")
	travado(Vector3(12.4, 0, 62.6), 250, 3, j.EM_PE, "trava4")
	travado(Vector3(-10.0, 0, 6.2), 120, 0, j.CAIDO, "trava2")
	travado(Vector3(28.4, 0, 15.8), 200, 4, j.EM_PE, "trava1")
	travado(Vector3(-15.6, 0.92, 17.4), 160, 2, j.SENTADO, "trava4")

func _quarto() -> void:
	var f: Array = _mapa["foto"]
	if ResourceLoader.exists("res://assets/quadrinhos/foto_guto.jpg"):
		var q := QuadMesh.new()
		q.size = Vector2(0.36, 0.45)
		var m := StandardMaterial3D.new()
		m.albedo_texture = load("res://assets/quadrinhos/foto_guto.jpg")
		m.roughness = 0.5
		q.material = m
		var mi := MeshInstance3D.new()
		mi.mesh = q
		mi.position = Vector3(f[0] - 0.006, f[1] + 0.012, f[2])
		mi.rotation_degrees.y = -90
		add_child(mi)
	usavel(Vector3(21.3, 1.6, 75.4), "Olhar a foto", func() -> void:
		conversa([["Sete meses olhando pra foto dele.\nPessoalmente ele é mais cansado.", 2.8], ["Ele não sabe o nome de nenhum dos três do bar.\nTambém não perguntou.", 2.8]]), 1.5)
	bilhete(Vector3(19.4, 0.51, 75.45), "CARTA", "Dona Celine,\nquinta, quatro da manhã, Estação, armazém 2.\nTrês amigos levam o meu irmão:\nLourival, Tião e Quirino.\nFoi ele quem fechou o seu caminhão.\nEle não sabe de nada. Deixa que eu conto.\n\n                                   F.", 20, func() -> void:
		conversa([["Lourival, Tião, Quirino. Iam me encontrar às quatro.\nO jornal diz que nenhum saiu do bar.", 3.4]]))
	bilhete(Vector3(18.95, 0.80, 72.72), "OFÍCIO 212", "Autorizo a entrada, à 0h, pelos fundos,\nde cinco servidores e um detido.\n\nAristeu Vilarinho\nSecretário Extraordinário do Frio", -8, func() -> void:
		conversa([["Aristeu Vilarinho. A mesma assinatura\nliberou a carga do navio em 1988.", 3.2]]))

# ------------------------------------------------------------------ roteiro

func _tarefa(t: String) -> void:
	tela.onda(t)

func nova_onda() -> void:
	pass

func onda_limpa() -> void:
	match _etapa:
		"praca":
			tela.narrar("A praça ficou quieta. Faltava a janela do gabinete.", 2.4)

func abertura() -> void:
	if marco < 2:
		_guardas_da_praca()
		for c in _rondas:
			c.aguarda_entrada = true
	match marco:
		0:
			_tarefa("Olhar o que tem na parede")
			tela.narrar("Aluguei este quarto em abril, em cima de um alfaiate.\nPaguei oito meses adiantados. Ele não perguntou nada.", 3.2)
		1: _tarefa("Chegar na praça sem barulho")
		2: _tarefa("Apagar os postes")
		3: _tarefa("Subir no Alencastro")
		4: _tarefa("Chegar no terraço")
		5: _no_terraco()
		6:
			_tarefa("Achar o atirador no telhado")
			if not jogador.armas.has("awm"):
				arma_no_chao("awm", Vector3(46.6, SOB + 0.5, 1.6), 90)
			depois(0.6, _o_da_brasa)
		7:
			_tarefa("Chegar no gabinete")
			_travessia()
		8: _tarefa("Achar a gaveta")

func _roteiro() -> void:
	if marco == 0:
		_por_perua()
	gatilho(Vector3(13.4, 1, 74.8), Vector3(3.2, 3, 5.0), func() -> void:
		_tarefa("Chegar na praça sem barulho")
		tela.narrar("Dezesseis postes, nove guardas. Dois dormindo.", 2.8), 1)
	gatilho(Vector3(0, 1, 63.5), Vector3(30, 3, 4), _cena_da_perua)
	gatilho(Vector3(0, 1, 46.0), Vector3(30, 3, 5), func() -> void:
		_tarefa("Achar o quadro de luz dos postes")
		_guardas_da_praca()
		for c in _rondas:
			if is_instance_valid(c):
				c.aguarda_entrada = false
		tela.narrar("Lanternas entre as árvores. Com os postes acesos não passo.\nO quadro de luz fica na casinha da fonte.", 3.0), 2)
	if marco == 2 or marco == 3:
		depois.call_deferred(0.05, _guardas_da_praca)
	gatilho(Vector3(47.2, 1, 4.0), Vector3(3.0, 3, 5.0), _entra_no_alencastro, 4)
	if marco == 4:
		depois.call_deferred(0.05, _entra_no_alencastro)
	gatilho(Vector3(55.0, 4.4, 5.0), Vector3(5.0, 2.6, 6.0), func() -> void:
		if marco < 5:
			por_capanga(Vector3(49.6, 3.45, 2.2), 0.4, 9, false, "revolver")
			por_capanga(Vector3(50.6, 3.45, -5.8), 1.4, 12, false, "metralha", 100.0))
	gatilho(Vector3(55.0, 7.8, 5.0), Vector3(5.0, 2.6, 6.0), func() -> void:
		if marco < 5:
			var a := por_capanga(Vector3(50.8, 6.85, 4.4), 1.2, 10, false, "ak")
			a.caiu.connect(func(_c: Capanga, _t: String) -> void: conversa([["Fuzil russo na mão de segurança de cervejaria.\nAnotado.", 2.4]]))
			por_capanga(Vector3(47.4, 6.85, -4.6), 0.4, 11, false, "pistola").gesto_fixo = "bebe"
			por_capanga(Vector3(50.4, 6.85, -3.4), 0.2, 9, false, "metralha"))
	gatilho(Vector3(58.4, SOB + 1, 7.4), Vector3(3.4, 2.6, 2.8), _no_terraco, 5)
	gatilho(Vector3(57.0, 8.8, 13.6), Vector3(6.0, 3, 2.6), func() -> void:
		if _etapa == "cido":
			conversa([["GUTO: Senhora?", 0.6], ["CELINE: Nada ainda.", 1.8]], _hora_de_descer))
	gatilho(Vector3(-15.4, 1.2, -39.6), Vector3(9.0, 3, 5.0), func() -> void:
		tela.narrar("O Guto entrava pelo porão, atrás do irmão.\nEu ia pro terceiro andar. Não avisei.", 3.2))
	gatilho(Vector3(-7.0, 8.4, -40.6), Vector3(4.6, 2.6, 2.4), func() -> void:
		_tarefa("Achar a gaveta")
		tela.narrar("O gabinete do secretário.\nO carpete ainda cheirava a cola.", 3.0), 8)
	usavel(Vector3(-1.8, 9.4, -49.6), "Olhar o retrato", func() -> void:
		tela.narrar("Em 88 ele carimbava papel num balcão do porto.\nAgora tem retrato a óleo.", 3.0), 2.4, true)
	usavel(Vector3(-1.0, 8.4, -47.9), "Bombom", func() -> void:
		tela.narrar("Bombom de licor de cereja.\nMeu pai trazia uma caixa igual, na volta de Hamburgo.", 2.6), 1.3)
	usavel(Vector3(-2.7, 8.1, -48.4), "Abrir a gaveta", _gaveta, 1.5)
	cafezinho(Vector3(49.0, 1.12, -1.0))
	cafezinho(Vector3(48.2, 7.6, -6.3))
	cafezinho(Vector3(-16.5, 0.93, 16.5))

func _por_perua() -> void:
	_perua = _peca("kombi", Vector3(-6.8, 0, 57.4), 90)
	_voz("pra_perua", Vector3(-6.8, 0.6, 58.8), -4.0, true, 5.0).play()
	var lista := [["tamandua2", Vector3(-5.4, 0, 60.4), 200.0, "anota"], ["tamandua3", Vector3(-7.5, 0, 60.8), 150.0, "espera2"], ["professor", Vector3(-6.4, 0, 60.7), 180.0, "ouve"]]
	for l: Array in lista:
		var b := Boneco.new()
		add_child(b)
		b.montar(l[0], self, 0)
		b.empunhar("")
		b.position = l[1]
		b.rotation_degrees.y = l[2]
		b.gesto(l[3])
		_carregadores.append(b)
	depois(7.0, _papo_da_perua)

var _perua_foi := false
func _papo_da_perua() -> void:
	if _perua_foi or marco > 1:
		return
	if jogador.global_position.distance_to(Vector3(-6.4, 0, 60)) > 17.0:
		depois(1.5, _papo_da_perua)
		return
	conversa([["BOLETO: Esse aqui me deu aula.", 0.7], ["GARAPA: Aula de quê?", 0.7], ["BOLETO: História. Passei de ano por causa dele.", 1.0], ["GARAPA: E pra onde é pra levar?", 0.7],
		["BOLETO: O papel fala \"local adequado\".", 0.9], ["GARAPA: Isso é onde?", 0.8], ["BOLETO: É um buraco, Garapa.", 1.6]], _vai_a_perua)

func _cena_da_perua() -> void:
	if marco > 1 or _perua == null:
		return
	depois(9.0, _vai_a_perua)

func _vai_a_perua() -> void:
	if _perua_foi or _perua == null:
		return
	_perua_foi = true
	for b: Boneco in _carregadores:
		b.queue_free()
	_carregadores.clear()
	Som.em("portao", _perua.position, 2.0, 1.4)
	conversa([["O velho da Estação. Ele me viu na caixa-d'água.\nFoi o único.", 2.8]])
	var p := _perua
	var t := create_tween().set_trans(Tween.TRANS_QUAD)
	t.tween_property(p, "position", Vector3(-6.8, 0, 44.0), 2.6).set_ease(Tween.EASE_IN)
	t.tween_property(p, "position", Vector3(-24.0, 0, 30.6), 1.6).set_trans(Tween.TRANS_LINEAR)
	t.parallel().tween_property(p, "rotation_degrees:y", 38.0, 0.8)
	t.tween_property(p, "position", Vector3(-39.0, 0, 4.0), 1.9).set_trans(Tween.TRANS_LINEAR)
	t.parallel().tween_property(p, "rotation_degrees:y", 62.0, 0.8)
	t.tween_property(p, "position", Vector3(-36.0, 0, -24.0), 1.8).set_trans(Tween.TRANS_LINEAR)
	t.parallel().tween_property(p, "rotation_degrees:y", 104.0, 0.8)
	t.tween_callback(p.queue_free)
	for s: Node in get_children():
		if s is AudioStreamPlayer3D and (s as AudioStreamPlayer3D).playing and s != _voz_da_agua:
			create_tween().tween_property(s, "volume_db", -50.0, 5.0)

func _guardas_da_praca() -> void:
	if not _rondas.is_empty():
		return
	_etapa = ""
	_ronda([Vector3(4.0, 0, 32.0), Vector3(20.0, 0, 25.6), Vector3(12.0, 0, 30.0)], 14)
	_ronda([Vector3(-4.0, 0, 31.6), Vector3(-1.0, 0, 14.0)], 15, "revolver")
	_ronda([Vector3(12.2, 0, 1.6), Vector3(6.0, 0, 11.0), Vector3(31.6, 0, 1.0)], 14)
	_ronda([Vector3(31.4, 0, 6.6), Vector3(26.4, 0, 18.4), Vector3(19.0, 0, 24.6)], 15, "metralha")
	_ronda([Vector3(-12.4, 0, 10.6), Vector3(-8.0, 0, 9.6), Vector3(-1.6, 0, 11.6)], 9, "pistola")
	for q: Array in [[Vector3(31.8, 0, -4.6), 0.4], [Vector3(-10.4, 0, 21.6), 2.0]]:
		var d := por_capanga(q[0], q[1], 14, false, "pistola")
		d.vista = 4.0
		d.ouvido = 2.0
		d.gesto_fixo = "espera1"
		_rondas.append(d)
	_plateia()

## Os do palanque. Quem ficar embaixo do bicho sai de la tonto
var _palanque: Array[Capanga] = []
func _plateia() -> void:
	for q: Array in [[Vector3(-3.4, 1.22, -27.0), 0.3, 14, "fala1"], [Vector3(-2.0, 1.22, -26.6), -1.4, 15, "ouve"], [Vector3(4.6, 1.22, -27.4), 0.0, 10, "espera2"], [Vector3(2.6, 0, -23.4), 0.2, 9, "olha"], [Vector3(-5.2, 0, -23.0), -0.3, 12, "espera1"]]:
		var c := por_capanga(q[0], q[1], q[2], true, "metralha" if q[2] == 10 else "")
		c.gesto_fixo = q[3]
		c.aguarda_entrada = true
		_palanque.append(c)

var _portaria: Array[Capanga] = []

func _preparar_portaria() -> void:
	if not _portaria.is_empty():
		return
	_portaria.append(por_capanga(Vector3(49.4, 0.05, 1.0), -1.2, 9, false, "pistola"))
	_portaria.append(por_capanga(Vector3(52.0, 0.05, 11.6), -2.4, 12, false, "revolver"))
	_portaria[0].gesto_fixo = "fala1"
	for c in _portaria:
		c.aguarda_entrada = true

func _entra_no_alencastro() -> void:
	_tarefa("Chegar no terraço")
	# quem ficou la fora nao interessa mais
	for c: Capanga in _rondas:
		if is_instance_valid(c) and c.estado == Capanga.Estado.FOLGADO:
			c.queue_free()
			_vivos -= 1
	_rondas.clear()
	if _palanque.is_empty():
		_plateia()
	_preparar_portaria()
	for c in _portaria:
		if is_instance_valid(c):
			c.aguarda_entrada = false
	tela.narrar("Edifício Alencastro. Só consultório, vazio de noite.\nDo terraço se vê a praça inteira.", 3.0)

func _no_terraco() -> void:
	_tarefa("Abrir a caixa-d'água")
	if _palanque.is_empty():
		_plateia()
	usavel(Vector3(57.2, SOB + 1.2, -5.2), "Puxar a boia", func() -> void:
		Som.em("fri_vapor", Vector3(57.8, SOB + 1.4, -6.0), -8.0, 0.6)
		var e := _peca("estojo", Vector3(55.9, SOB + 0.02, -4.2), 40)
		Cenario.por_peca(e, "estojo_p", Transform3D.IDENTITY, PECAS)
		arma_no_chao("awm", Vector3(55.9, SOB + 0.45, -4.2), 40)
		conversa([["Guardei aqui em maio.\nNinguém abre caixa-d'água.", 2.8]], _pediu_o_bicho), 2.6)

func _pediu_o_bicho() -> void:
	_tarefa("Soltar os cabos do tamanduá  0/4")
	Som.tocar("pra_radio", -8.0)
	conversa([["GUTO: Tem um tamanduá de oito metros na minha frente\ne um monte de homem embaixo.", 1.2], ["CELINE: Estou vendo. Fique onde está.", 1.6], ["Dez homens no palanque, quatro cabos no bicho.\nFico com os cabos.", 2.6]],
		func() -> void: tela.narrar("5 pega o rifle. C olha pela luneta.", 3.0))

var _da_travessia: Array[Capanga] = []

func _preparar_travessia() -> void:
	if not _da_travessia.is_empty():
		return
	for q: Array in [[Vector3(20.0, 0, -2.4), 1.5, 14, "ak"], [Vector3(24.0, 0, -9.6), 1.2, 9, "pistola"], [Vector3(6.4, 0, -11.0), 1.0, 12, "metralha"], [Vector3(-8.4, 0, -12.8), 1.2, 15, "revolver"], [Vector3(-16.4, 0.92, 15.6), 2.4, 10, "ak"], [Vector3(-14.6, 0, -22.4), 0.9, 13, "spas"]]:
		var c := por_capanga(q[0], q[1], q[2], false, q[3], 230.0 if q[2] == 13 else 100.0)
		c.vista = 13.0
		_lanterna(c)
		c.aguarda_entrada = true
		_da_travessia.append(c)

func _travessia() -> void:
	if _etapa == "praca":
		return
	_etapa = "praca"
	armas_da_turma = ["ak", "pistola", "metralha", "revolver"]
	for c: Capanga in _palanque:
		if is_instance_valid(c) and c.estado != Capanga.Estado.MORTO:
			c.aguarda_entrada = false
			c.de_paz = false
			c.vista = 7.0
	_preparar_travessia()
	for c in _da_travessia:
		if is_instance_valid(c):
			c.aguarda_entrada = false
	conversa([["Embaixo da lona as lanternas ainda se mexiam.\nEles iam achar a saída logo.", 3.0]])

func _gaveta() -> void:
	jogador.ativo = false
	Som.tocar("papel", -4.0)
	conversa([["A gaveta não estava trancada.\nEle nunca achou que viesse alguém.", 0.6], ["Harlan Bay, dezembro de 1988.", 0.4]], func() -> void: ir_para_fase("quadrinho:secretaria"))

## Quem esta no palanque tambem reage a quem chega pelo chao
func _acordar_palanque() -> void:
	if _palanque.is_empty() or not jogador.ativo or jogador.global_position.y > 4.0 or Vector2(jogador.global_position.x, jogador.global_position.z + 25.0).length() > 27.0:
		return
	for c: Variant in _palanque:
		if is_instance_valid(c) and (c as Capanga).aguarda_entrada and (c as Capanga).visible:
			(c as Capanga).aguarda_entrada = false
			(c as Capanga).de_paz = false
			(c as Capanga).vista = 30.0

func _process(delta: float) -> void:
	super(delta)
	if Engine.get_process_frames() % 15 == 0:
		_acordar_palanque()
	if _bicho and _bicho.visible and _soltos == 0:
		# respira: o ventilador empurra ar de tempo em tempo
		var s := sin(_relogio * 1.3)
		_bicho.scale = Vector3(1.0 + s * 0.008, 1.0 + s * 0.013, 1.0 + s * 0.008)
		_bicho.rotation_degrees.z = sin(_relogio * 0.55) * 1.1
