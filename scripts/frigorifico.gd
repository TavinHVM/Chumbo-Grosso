extends Fase
## Fase 4: Frigorifico Boi Sereno, saida pra Trindade. Patio, vestiario, desossa, trilho, maquinas, camara 3, escritorio e doca.
## Planta no comeco de ferramentas/fri_predio.py.

const VOLTA := [
	[Vector3(-0.9, 0.05, 33.2), 0.0],            # portao da estrada
	[Vector3(-19.1, 0.05, -1.4), 0.0],           # vestiario
	[Vector3(-9.9, 0.05, -9.2), 0.0],            # porta da desossa
	[Vector3(-8.0, 0.05, -14.5), -1.57],         # boca do galpao do trilho
	[Vector3(2.9, 0.05, -28.9), 0.0],            # antecamara
	[Vector3(4.2, 0.05, -29.9), -0.6],           # degelo feito, camara 3 aberta
	[Vector3(22.0, 4.05, -31.6), -1.2],          # patamar da gerencia
	[Vector3(24.2, 4.05, -10.3), 3.14],          # alto da doca
]
const PECAS := "frigorifico_pecas"
const FRIO := AABB(Vector3(-5, -1, -50), Vector3(25, 6, 17.6))

## vidro sem bala: porta-papel; metal: bala apita e solta faisca
class Metal extends StaticBody3D:
	func levar_bala(pos: Vector3, dir: Vector3) -> bool:
		Efeitos.faisca(pos, -dir)
		Som.em("parede", pos, -2.0, 1.9)
		return true

## Movel de madeira fina: a bala passa e leva lasca junto
class Tampo extends StaticBody3D:
	var fase: Fase
	func levar_bala(pos: Vector3, dir: Vector3) -> bool:
		Efeitos.cacos.espalhar(pos, dir, Color("6a4428"), 7, 0.03)
		Efeitos.parede(pos, -dir, true)
		Som.em("parede", pos, -2.0, 0.75)
		# a bala do jogador anda metros por quadro: confere aqui quem esta logo atras da madeira
		var q := PhysicsRayQueryParameters3D.create(pos + dir * 0.03, pos + dir * 4.6, 1 << 2)
		q.collide_with_areas = true
		var r := get_world_3d().direct_space_state.intersect_ray(q)
		if not r.is_empty() and r.collider.has_meta("dono") and fase.jogador.na_mao != "":
			Balas.tipo = fase.jogador.na_mao
			Balas.andou = fase.jogador.global_position.distance_to(r.position)
			r.collider.get_meta("dono").call("levar_tiro", float(Armas.T[fase.jogador.na_mao]["dano"]) * 0.8, r.collider.get_meta("parte"), r.collider.get_meta("osso"), r.position, dir)
			Efeitos.sangue(r.position, dir)
			return true
		return false

## Meia carcaca embrulhada: pesada, balanca, engole bala. Nao respinga: so poeira de pano
class Carcaca extends RigidBody3D:
	func levar_bala(pos: Vector3, dir: Vector3) -> bool:
		apply_impulse(dir * 26.0, pos - global_position)
		Efeitos.cacos.espalhar(pos, -dir, Color("b8ab92"), 3, 0.02)
		Som.em("carne", pos, -3.0, 0.72)
		return true

## Cortina de tiras de plastico: abre pra quem passa e volta balancando
class Cortina extends Node3D:
	var fase: Fase
	var _tiras: Array[Node3D] = []
	var _ang: Array[float] = []
	var _vel: Array[float] = []
	var _conta := 0
	func montar(larg: float, alto: float) -> void:
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(0.66, 0.72, 0.68, 0.36)
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.roughness = 0.16
		m.metallic_specular = 0.8
		var n := int(larg / 0.21)
		for i in n:
			var t := MeshInstance3D.new()
			var q := QuadMesh.new()
			q.size = Vector2(0.27, alto - randf_range(0.03, 0.09))
			q.center_offset = Vector3(0, -q.size.y * 0.5, 0)
			q.subdivide_depth = 1
			t.mesh = q
			t.material_override = m
			t.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			t.position = Vector3((i + 0.5) * larg / n - larg * 0.5, alto, 0.012 * (i % 2))
			t.rotation.y = randf_range(-0.1, 0.1)
			add_child(t)
			_tiras.append(t)
			_ang.append(randf_range(-0.02, 0.02))
			_vel.append(0.0)
	func _physics_process(d: float) -> void:
		if fase.jogador == null or fase.jogador.global_position.distance_to(global_position) > 22.0:
			return
		var perto: Array[Vector3] = []
		for n: Node3D in get_tree().get_nodes_in_group("abre_porta") + get_tree().get_nodes_in_group("capangas"):
			var p := global_transform.affine_inverse() * n.global_position
			if absf(p.z) < 0.95 and absf(p.y) < 1.5:
				perto.append(p)
		for i in _tiras.size():
			var alvo := 0.0
			for p in perto:
				var dx := absf(p.x - _tiras[i].position.x)
				if dx < 0.42:
					var s := 1.0 if p.z >= 0.0 else -1.0
					alvo = -s * (0.95 - absf(p.z)) * 1.05 * (1.0 - dx)
			_vel[i] += ((alvo - _ang[i]) * (120.0 if alvo != 0.0 else 26.0) - _vel[i] * (13.0 if alvo != 0.0 else 1.9)) * d
			_ang[i] += _vel[i] * d
			_tiras[i].rotation.x = _ang[i]

var _conta_de := {}                 ## quantos faltam em cada turma
var _extra := {}
var _trilho: PackedVector2Array
var _trilho_soma: PackedFloat32Array
var _ganchos: Array = []            ## [ancora, roldana, distancia andada]
var _vel_trilho := 0.0
var _trilho_ligado := false
var _som_trilho: AudioStreamPlayer3D
var _som_sirene: AudioStreamPlayer3D
var _porta_c: Porta
var _porta_dm: Porta
var _porta_escada: Porta
var _porta_ger: Porta
var _porta_doca: Porta
var _folha3: AnimatableBody3D
var _gelo: Node3D
var _doca2: AnimatableBody3D
var _painel_peso: Label3D
var _pesou := false
var _patio_solto := false
var _ponteiro_p: Node3D
var _pont_t: Array[Node3D] = []
var _rodas := {}
var _pressao := 10.0
var _liquido := true                ## registro azul aberto
var _gas := false
var _degelou := false
var _grau := -25.0
var _erros := 0
var _sirene_ate := 0.0
var _frio := 0.0
var _friorentos: Array[Capanga] = []
var _do_trilho: Array[Capanga] = []
var _da_maquina: Array[Capanga] = []
var _entrou_no_trilho := false
var _bafo := 0.0
var _valdivio: Capanga
var _vulto: Travado
var _tiro_dele := 2.4
var _celine: Travado
var _moacir: Travado

func nascimento() -> Array:
	return VOLTA[mini(marco, VOLTA.size() - 1)]

func area_de_andar() -> AABB:
	return AABB(Vector3(-29.8, -0.4, -50), Vector3(59.6, 5.6, 86.0))

func aviso_de_espera() -> String:
	return "Descongelando..."

func elenco() -> Dictionary: return super().merged({5: 2, 13: 1, 14: 3})

func camera_do_menu() -> Array:
	return [Vector3(-3.4, 1.0, 14.5), Vector3(2.0, 4.6, 0), 60.0]

func bagagem() -> Dictionary:
	var b := {"pistola": 1, "revolver": 1, "metralha": 1}
	if Armas.T.has("thompson"):
		b.erase("metralha")
		b["thompson"] = 1
	if Armas.T.has("machete"):
		b["machete"] = 1
	if marco >= 2:
		b[_espingarda()] = 1
	if marco >= 7:
		b[_canhao()] = 1
	return b

func _espingarda() -> String:
	return "spas" if Armas.T.has("spas") else "spas"

func _canhao() -> String:
	return "aguia" if Armas.T.has("aguia") else "revolver"

# ------------------------------------------------------------------ montagem

func montar() -> void:
	raio_de_andar = 0.3
	armas_da_turma = ["pistola", "pistola", "revolver", "metralha", "spas"]
	clima(1.52, 4.9, 0.28, 0.62)
	_ambiente.glow_intensity = 0.44
	_ambiente.tonemap_exposure = 1.72
	_ambiente.volumetric_fog_albedo = Color("b1cbd2")
	_extra = JSON.parse_string(FileAccess.get_file_as_string(Cenario.PASTA + "frigorifico_extra.json"))
	carregar("frigorifico")
	DetalhesFrio.montar(self)
	luz(Vector3(3.82, 2.16, -30.18), Color("7cbaca"), 0.94, 3.95, false)
	luz(Vector3(-19.30, 2.42, -9.57), Color("b3c6ba"), 0.89, 4.25, false)
	luz(Vector3(-1.22, 3.73, -18.76), Color("bdd3d2"), 2.28, 7.1, false)
	for m: Array in _extra["metal"]:
		var s := Metal.new()
		s.position = Vector3(m[0], m[1], m[2])
		s.rotation_degrees.y = m[6]
		s.add_to_group("chao_nav")
		add_child(s)
		Obra.colisor(s, Vector3(m[3], m[4], m[5]), Vector3.ZERO)
	_pisos()
	_portas()
	_cortinas()
	_montar_trilho()
	_montar_registros()
	_moveis_do_escritorio()
	_gente()
	_roteiro()
	chuva(Vector3(-14, 0, 18.4), Vector3(15.5, 0, 17.6), 2600)
	chuva(Vector3(15.5, 0, 18.4), Vector3(14, 0, 17.6), 2400)
	sonda(Vector3(-16, 2.0, -19.6), Vector3(20.4, 4.8, 17.2), true)
	sonda(Vector3(3.6, 3.0, -19.6), Vector3(19, 7.7, 17.2), true)
	sonda(Vector3(-19, 1.8, -5.6), Vector3(14.2, 3.5, 11.2), true)
	sonda(Vector3(7.5, 2.0, -41.2), Vector3(25.2, 4.3, 17.8), true)
	sonda(Vector3(-16, 2.4, -37.2), Vector3(20.2, 5.3, 17.8), true)
	sonda(Vector3(1.6, 1.8, -5.6), Vector3(19, 4.1, 11.2), true)
	sonda(Vector3(0, 3.0, 17), Vector3(60, 9, 36), false)

func _pisos() -> void:
	var branco := Obra.chao("fri_piso", 1.4, Color(0.86, 0.87, 0.84), 0.0, 0.8, 0.8)
	var molhado := Obra.chao("fri_piso", 1.4, Color(0.95, 0.95, 0.92), 0.3, 0.95, 0.7)
	var cim := Obra.chao("concreto", 2.6, Color("8b8882"), 0.12, 0.55, 0.8)
	var neve := Obra.chao("concreto", 2.2, Color("c2ccd2"), 0.05, 0.6, 1.0)
	piso(-26.2, -11.85, -11.15, 0.15, branco)
	piso(-11.85, -7.85, -11.15, 0.15, molhado)
	piso(-7.85, 11.4, -11.15, 0.15, cim)
	piso(-26.2, -5.85, -28.15, -11.15, molhado)
	piso(-5.85, 13.15, -28.15, -11.15, molhado)
	piso(13.15, 26.3, -19.2, -11.15, neve)
	piso(-5.85, 20.45, -32.25, -28.15, cim)
	piso(-26.2, -5.4, -46.2, -28.15, Obra.chao("concreto", 2.6, Color("6f6a60"), 0.18, 0.6, 1.0))
	piso(-5.4, 20.3, -50.2, -32.25, neve)
	piso(20.3, 26.4, -50.2, -28.15, cim)
	piso(-16, 30.2, 0.15, 36.3, Obra.chao("asfalto_ruim", 4.6, Color(0.93, 0.94, 0.98), 1.0, 0.95, 1.0))
	piso(-30.2, -16, 0.15, 36.3, Obra.chao("brita", 1.7, Color(0.62, 0.57, 0.5), 0.75, 0.7, 1.2))
	_rampa(24.5, 2.2, Vector2(-41.2, 0.0), Vector2(-33.4, 4.0))
	_rampa(25.05, 1.9, Vector2(-3.4, 1.1), Vector2(-9.2, 4.0))

## Chao inclinado da escada: de (z, y) em baixo ate (z, y) em cima
func _rampa(x: float, larg: float, a: Vector2, b: Vector2) -> void:
	var s := StaticBody3D.new()
	s.add_to_group("chao_nav")
	var d := Vector3(0, b.y - a.y, b.x - a.x)
	var eixo := d.normalized()
	var cima := Vector3.RIGHT.cross(eixo)
	if cima.y < 0.0:
		cima = -cima
	s.basis = Basis(cima.cross(eixo).normalized(), cima, eixo)
	s.position = Vector3(x, (a.y + b.y) * 0.5, (a.x + b.x) * 0.5) - cima * 0.15
	add_child(s)
	Obra.colisor(s, Vector3(larg, 0.3, d.length()), Vector3.ZERO)

func _portas() -> void:
	porta(Vector3(-19.69, 0, 0.15), 0, false, "porta_clara")                       # patio > vestiario
	porta(Vector3(-11.85, 0, -2.41), 90, false, "porta_clara")                      # vestiario > higiene
	_porta_c = porta(Vector3(-7.85, 0, -5.45), 90, marco < 3)                       # higiene > embalagem
	_porta_dm = porta(Vector3(-20.54, 0, -28.15), 0, marco < 5)                     # desossa > maquinas
	porta(Vector3(-5.85, 0, -29.72), 90, false)                                     # antecamara > maquinas
	_porta_escada = porta(Vector3(20.3, 0, -44.35), 90, marco < 6)                  # camara 3 > escada
	_porta_ger = porta(Vector3(23.62, 4.0, -28.15), 0, false)                       # patamar > gerencia
	_porta_doca = porta(Vector3(23.62, 4.0, -11.15), 0, marco < 7)                  # gerencia > doca
	for p: Node in get_children():
		if p is Porta and p != _porta_ger and p != _porta_doca:
			_de_aco(p)
	# folha de correr da camara 3, e a da camara 1 largada aberta
	_folha3 = _peca_solida("folha_camara", Vector3(6.2, 0.02, -31.86), 0, Vector3(2.16, 2.76, 0.16), Vector3(0, 1.38, 0))
	_gelo = Node3D.new()
	_gelo.position = Vector3(5.32, 1.25, -31.76)
	add_child(_gelo)
	Cenario.por_peca(_gelo, "gelo_trava", Transform3D.IDENTITY, PECAS)
	if marco >= 5:
		_folha3.position.x = 8.45
		_gelo.hide()
	_peca_solida("folha_cam1", Vector3(12.93, 0.02, -17.45), -90, Vector3(1.86, 2.56, 0.14), Vector3(0, 1.28, 0))
	_doca2 = _peca_solida("porta_doca", Vector3(20.0, 1.1, -0.06), 0, Vector3(3.24, 3.25, 0.12), Vector3(0, 1.62, 0))

## Troca a folha de madeira pela de chapa, que so existe nesta fase
func _de_aco(p: Porta) -> void:
	for mi: Node in p.get_children():
		if mi is MeshInstance3D:
			mi.free()
	Cenario.por_peca(p, "porta_aco", Transform3D.IDENTITY, PECAS)

func _peca_solida(nome: String, pos: Vector3, giro: float, tam: Vector3, meio: Vector3) -> AnimatableBody3D:
	var c := AnimatableBody3D.new()
	c.sync_to_physics = false
	c.position = pos
	c.rotation_degrees.y = giro
	add_child(c)
	Obra.colisor(c, tam, meio)
	Cenario.por_peca(c, nome, Transform3D.IDENTITY, PECAS)
	return c

func _cortinas() -> void:
	for v: Array in [[Vector3(-5.85, 0, -14.5), 90, 2.6, 2.9], [Vector3(-5.85, 0, -24.8), 90, 2.4, 2.9], [Vector3(1.0, 0, -11.15), 0, 1.6, 2.4], [Vector3(-9.9, 0, -11.15), 0, 1.4, 2.4],
			[Vector3(2.9, 0, -28.15), 0, 2.6, 2.9], [Vector3(10.1, 0, -28.15), 0, 1.4, 2.5], [Vector3(13.15, 0, -15.6), 90, 1.8, 2.5], [Vector3(6.2, 0, -32.35), 0, 2.0, 2.7]]:
		var c := Cortina.new()
		c.fase = self
		c.position = v[0]
		c.rotation_degrees.y = v[1]
		add_child(c)
		c.montar(v[2], v[3])

func _voz(nome: String, pos: Vector3, db: float, laco := false) -> AudioStreamPlayer3D:
	var p := AudioStreamPlayer3D.new()
	var s := (load("res://assets/sons/%s.wav" % nome) as AudioStreamWAV).duplicate() as AudioStreamWAV
	if laco:
		s.loop_mode = AudioStreamWAV.LOOP_FORWARD
		s.loop_end = int(s.get_length() * s.mix_rate)
	p.stream = s
	p.volume_db = db
	p.unit_size = 8.0
	p.bus = "Lugar"
	p.position = pos
	add_child(p)
	return p

# ------------------------------------------------------------------ gente parada e papel

func _gente() -> void:
	var j := Travado.Jeito
	travado(Vector3(-28.3, 0, -5.4), 140, 4, j.NORMAL, _corpo_de("tamandua1")).boneco.gesto("fala1")
	travado(Vector3(-27.3, 0, -6.7), -40, 1, j.NORMAL, _corpo_de("tamandua2")).boneco.gesto("fala2")
	travado(Vector3(-19.4, 0, 27.6), 120, 5, j.CAIDO)
	# o Moacir, em pe no patio da doca. a toalha chega no fim
	_moacir = travado(Vector3(20.6, 0, 3.2), 200, 2, j.EM_PE, "trava1")
	if marco < 6:
		_vulto = travado(Vector3(15.2, 4.0, -19.0), -90, 4, j.NORMAL, "quintela")
	usavel(Vector3(-16.0, 1.4, -10.7), "Ler o quadro de avisos", func() -> void: tela.ler("QUADRO DE AVISOS",
		"ESTAMOS HÁ 4 DIAS SEM ACIDENTE.\n(o 4 foi escrito por cima de um 11)\n\nAMIGO SECRETO, O QUE CADA UM QUER\nMoacir: qualquer coisa.\nGarapa: um par de meia.\nBoleto: ferramenta."), 2.0, true)
	bilhete(Vector3(-6.85, 0.8, -7.6), "ROMANEIO  CÂMARA 3", "15 de dezembro, turno da noite.\n\n44 volumes, saindo 4 por noite.\nLacre próprio. Não conferir.\nNão comentar.\n\nDestino: a Secretaria avisa.\n\nVisto: W. (colega)", 80)
	usavel(Vector3(-6.4, 1.5, -38.2), "Ler a placa", func() -> void: tela.ler("DEGELO  CÂMARA 3",
		"1. FECHAR LÍQUIDO (registro azul).\n\n2. ESPERAR O PONTEIRO ZERAR.\n    O verde fica aberto. Não mexer.\n\n3. ABRIR GÁS QUENTE (registro vermelho).\n\nFora de ordem toca a sirene\ne o Valdívio desce."), 1.9, true)
	bilhete(Vector3(-17.0, 0.9, -45.45), "RECADO DO MAQUINISTA", "Compadre,\n\nno registro verde não precisa mexer.\nO vermelho só depois do ponteiro no zero.\nO Ademir teve pressa e perdeu a mão.\n\nVolto segunda.", 14)
	usavel(Vector3(12.4, 1.4, -24.3), "Forçar a porta", func() -> void: conversa([["Câmara 2. Soldaram a porta pelo lado de fora.", 2.4]]), 1.6)
	var r := usavel(Vector3(5.7, 1.2, 27.4), "Mexer no rádio", func() -> void:
		Som.tocar("vazio", -6.0, 1.3)
		conversa([["RÁDIO: Chuva em Goiânia até domingo. Amanhã, às nove,\no governo entrega a Merenda Gelada na Praça Cívica.", 3.4]]), 1.7)
	r["repete"] = true
	cafezinho(Vector3(6.0, 0.98, 28.9))
	cafezinho(Vector3(-6.95, 0.79, -8.35))
	cafezinho(Vector3(-18.4, 0.9, -45.4))
	cafezinho(Vector3(16.1, 0.13, -28.5) if false else Vector3(24.6, 0.02, -17.8))
	cafezinho(Vector3(16.6, 4.04, -25.9))

## Usa o modelo novo se ele existe; senao cai num dos comuns
func _corpo_de(nome: String) -> String:
	return nome if ResourceLoader.exists("res://assets/gente/%s.glb" % nome) else ""

# ------------------------------------------------------------------ turmas

func _turma(nome: String, lista: Array) -> Array:
	var l: Array = []
	for c: Array in lista:
		var novo := _mais_um(nome, c[0], c[1], c[2], c[3] if c.size() > 3 else "")
		if c.size() > 4 and c[4] is Array:
			novo.ronda = c[4]
		elif c.size() > 4:
			novo.gesto_fixo = c[4]
		l.append(novo)
	return l

func _mais_um(nome: String, pos: Vector3, giro: float, tipo: int, arma := "", de_paz := false, saude := 100.0) -> Capanga:
	var c := por_capanga(pos, deg_to_rad(giro), tipo, de_paz, arma if Capanga.JEITOS.has(arma) else "", saude)
	_conta_de[nome] = int(_conta_de.get(nome, 0)) + 1
	c.caiu.connect(func(_c: Capanga, _t: String) -> void:
		_conta_de[nome] -= 1
		if _conta_de[nome] <= 0:
			depois(1.5, _limpou.bind(nome)))
	return c

## Chegam ja sabendo onde o Guto esta
func _reforco(nome: String, lugares: Array, n: int, espera := 0.0) -> void:
	_conta_de[nome] = int(_conta_de.get(nome, 0)) + n
	for i in n:
		_trazer_reforco(nome, lugares, i, espera + 0.2 + i * 0.75)

func _trazer_reforco(nome: String, lugares: Array, i: int, espera: float) -> void:
	await get_tree().create_timer(espera, false).timeout
	var lugar := await _esperar_abrigo(lugares, i, 0.30)
	if not is_inside_tree() or lugar == Vector3.INF:
		return
	_conta_de[nome] -= 1
	_mais_um(nome, lugar, 0.0, [3, 5, 9, 10, 11, 12, 14].pick_random()).acordar()

func nova_onda() -> void:
	pass

func onda_limpa() -> void:
	pass          # aqui cada turma tem a sua conta: ver _limpou

func _tarefa(t: String) -> void:
	tela.onda(t)

func abertura() -> void:
	var nomes := ["Passar pela balança", "Chegar na câmara 3", "Chegar na câmara 3", "Chegar na câmara 3", "Fazer o degelo", "Entrar na câmara 3", "Falar com a gerência", "Sair pela doca"]
	_tarefa(nomes[mini(marco, 7)])
	if marco == 0:
		conversa([["Frigorífico Boi Sereno, saída pra Trindade.\nO Cido entrou ali de madrugada e não saiu.", 3.4]])
		var dois := _turma("patio", [[Vector3(-16.4, 0, 4.4), 140, 14, "pistola"], [Vector3(-15.2, 0, 3.4), -50, 9, "revolver"], [Vector3(10.6, 0, 8.6), 20, 14, "pistola", [Vector3(10.6, 0, 8.6), Vector3(12.0, 0, 17.0), Vector3(17.6, 0, 19.0)]], [Vector3(-9.8, 0, 13.6), 60, 10, "pistola"]])
		papo([dois[0], dois[1]], [
			["CAPANGA: Cê viu o homem que tá lá na doca?", 1.8], ["CAPANGA: Vi. Pediu café.", 1.4], ["CAPANGA: E cê deu?", 1.2],
			["CAPANGA: Dei. Ele perguntou da minha mãe, que operou.\nFalou o nome dela.", 2.6]], 12.0)
	if marco == 2:
		_encher_desossa()
	elif marco == 3:
		_entrar_no_trilho()
	if marco == 4:
		_ocupar_maquinas()
	elif marco == 5:
		_ocupar_camara()
	elif marco == 6:
		_preparar_gerente()
	if marco >= 4 and not _trilho_ligado:
		_ligar_trilho(false)

# ------------------------------------------------------------------ roteiro

func _roteiro() -> void:
	_painel_peso = Obra.texto(self, "000", 0.62, Color(4.0, 0.75, 0.25), Vector3(-3.3, 4.08, 12.75), Vector3.ZERO, "bebas", true)
	# a balanca
	gatilho(Vector3(0, 0.6, 18.0), Vector3(3.2, 1.6, 10.6), _pesar)
	gatilho(Vector3(-19.1, 1, -1.3), Vector3(2.6, 2.4, 1.8), func() -> void:
		_tarefa("Chegar na câmara 3"), 1)
	gatilho(Vector3(-21.4, 1, -6.0), Vector3(7.0, 2.4, 7.0), func() -> void:
		if marco > 1:
			return
		conversa([["GARAPA: Cê tirou quem no amigo secreto?", 1.6], ["BOLETO: O Moacir.", 1.2],
			["GARAPA: O Moacir travou, Boleto.\nTá em pé lá na doca desde sexta.", 2.6], ["BOLETO: Comprei uma toalha.", 1.6],
			["GARAPA: Agora ele não precisa mais.", 1.4], ["BOLETO: Precisa. Tá chovendo em cima dele.", 1.6]]))
	_armario_do_chefe()
	# desossa
	gatilho(Vector3(-9.9, 1, -7.6), Vector3(3.6, 2.4, 1.6), func() -> void:
		if marco > 2:
			return
		conversa([["CELINE: Quantos na sua frente?", 1.4], ["GUTO: Seis.", 1.0], ["CELINE: São nove. Continue.", 1.8]])
		_encher_desossa())
	gatilho(Vector3(-9.9, 1, -11.9), Vector3(3.0, 2.4, 1.2), func() -> void:
		if marco <= 2:
			conversa([["Tinham acabado de lavar.\nO ralo ainda estava puxando.", 2.6]]), 2)
	# galpao do trilho: tres bocas, um acontecimento so
	if marco <= 3:
		gatilho(Vector3(-4.6, 1, -19.6), Vector3(1.9, 2.4, 15.0), _entrar_no_trilho, 3)
		gatilho(Vector3(1.0, 1, -12.2), Vector3(2.4, 2.4, 1.6), _entrar_no_trilho, 3)
	gatilho(Vector3(2.9, 1, -29.4), Vector3(3.4, 2.4, 1.6), _antecamara, 4)
	gatilho(Vector3(10.1, 1, -29.4), Vector3(2.4, 2.4, 1.6), _antecamara, 4)
	if marco < 5:
		gatilho(Vector3(-8.2, 1, -31.4), Vector3(4.2, 2.4, 5.6), _nas_maquinas)
	gatilho(Vector3(6.2, 1, -33.3), Vector3(3.0, 2.4, 2.0), _camara_tres)
	gatilho(Vector3(22.4, 1, -42.5), Vector3(3.4, 2.4, 4.0), func() -> void:
		if marco < 6:
			_preparar_gerente())
	gatilho(Vector3(23.4, 5, -30.8), Vector3(5.4, 2.0, 4.6), func() -> void:
		_tarefa("Falar com a gerência"), 6)
	gatilho(Vector3(23.6, 5, -26.0), Vector3(4.6, 2.0, 3.0), _gerencia)
	gatilho(Vector3(24.3, 5, -10.2), Vector3(3.6, 2.0, 1.8), _doca, 7)
	if marco >= 7:
		depois.call_deferred(0.2, _doca)

func _pesar() -> void:
	_pesou = true
	Som.em("queda", Vector3(0, 0, 18), -2.0, 0.6)
	var t := create_tween()
	t.tween_method(func(v: float) -> void: _painel_peso.text = "%03d" % int(v), 0.0, 104.0, 0.7)
	t.tween_property(_painel_peso, "scale", Vector3.ONE * 1.12, 0.1)
	t.tween_property(_painel_peso, "scale", Vector3.ONE, 0.2)
	conversa([["Cento e quatro quilos, em número vermelho.\nDava pra ler da estrada.", 2.6]])
	if marco == 0:
		depois(1.1, func() -> void:
			_sirene(3.4, Vector3(-3.3, 5, 12.6))
			get_tree().call_group("capangas", "acordar", 0.3)
			_reforco("patio", [Vector3(-18.6, 0, -1.8), Vector3(-19.55, 0, -3.3), Vector3(-20.8, 0, -1.3)], 3, 1.4))

func _sirene(segundos: float, onde: Vector3) -> void:
	if _som_sirene == null:
		_som_sirene = _voz("fri_sirene", onde, 2.0, true)
	_som_sirene.position = onde
	_som_sirene.play()
	get_tree().create_timer(segundos).timeout.connect(_som_sirene.stop)

func _armario_do_chefe() -> void:
	var folha := Node3D.new()
	folha.position = Vector3(-25.7, 0, -10.46)
	add_child(folha)
	Cenario.por_peca(folha, "porta_armario", Transform3D.IDENTITY, PECAS)
	if marco >= 2:
		folha.rotation.y = -1.9
		return
	var cad := Node3D.new()
	cad.position = Vector3(0.54, 0.96, 0.05)
	folha.add_child(cad)
	Cenario.por_peca(cad, "cadeado", Transform3D.IDENTITY, PECAS)
	var como := "Estourar o cadeado com o machete" if Armas.T.has("machete") else "Estourar o cadeado"
	usavel(Vector3(-25.2, 1.1, -10.3), como, func() -> void:
		Som.em("soco", Vector3(-25.2, 1.1, -10.3), 2.0, 1.4)
		Efeitos.faisca(Vector3(-25.16, 1.0, -10.4), Vector3.BACK)
		cad.queue_free()
		Som.em("porta", Vector3(-25.4, 1, -10.4), 0.0, 1.3)
		create_tween().tween_property(folha, "rotation:y", -1.9, 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		depois(0.5, func() -> void: arma_no_chao(_espingarda(), Vector3(-25.4, 1.0, -10.55), 90))
		depois(1.4, func() -> void: conversa([["A escopeta do chefe da segurança.\nLimpa e carregada.", 3.2]])), 1.7)

func _limpou(nome: String) -> void:
	match nome:
		"desossa":
			_porta_c.trancada = false
			_tarefa("Atravessar o galpão do trilho")
		"trilho":
			conversa([["CELINE: O senhor está vivo? Preciso anotar.", 1.8], ["GUTO: Onde cê tá, moça?", 1.4], ["CELINE: Longe do senhor. Já terminei o meu lado.", 1.8]])
			_tarefa("Chegar na câmara 3")
		"frio":
			_friorentos.clear()
			_tarefa("Achar o Cido")
			conversa([["O nevoeiro baixou. Nenhum deles era o Cido.\nNo fundo tinha uma luz amarela.", 2.8]])
		"valdivio":
			_acabou_o_doutor()

## Os nove da desossa. Quem morreu la dentro volta na porta e encontra todos de novo
func _encher_desossa() -> void:
	if _conta_de.has("desossa"):
		return
	_ocupar_trilho()
	_turma("desossa", [
		[Vector3(-11.4, 0, -14.4), 180, 11, "machete", "trabalha"], [Vector3(-18.4, 0, -17.5), 60, 5, "metralha"], [Vector3(-13.0, 0, -21.0), 0, 12, "revolver", "trabalha"],
		[Vector3(-22.4, 0, -20.6), -90, 9, "spas", "trabalha"], [Vector3(-9.2, 0, -24.6), 10, 14, "pistola"], [Vector3(-20.8, 0, -13.2), 80, 10, "pistola", "anota"]])
	_reforco("desossa", [Vector3(-7.4, 0, -24.8), Vector3(-7.2, 0, -14.6), Vector3(-7.6, 0, -25.4)], 3, 9.0)

# ------------------------------------------------------------------ o trilho

func _montar_trilho() -> void:
	for p: Array in _extra["volta"]:
		_trilho.append(Vector2(p[0], p[1]))
	_trilho.append(_trilho[0])
	_trilho_soma.append(0.0)
	for i in range(1, _trilho.size()):
		_trilho_soma.append(_trilho_soma[i - 1] + _trilho[i].distance_to(_trilho[i - 1]))
	var y: float = _extra["trilho_y"]
	var total := _trilho_soma[_trilho_soma.size() - 1]
	for i in 12:
		var a := AnimatableBody3D.new()
		a.sync_to_physics = false
		a.collision_layer = 0
		a.collision_mask = 0
		var f := CollisionShape3D.new()
		var e := SphereShape3D.new()
		e.radius = 0.02
		f.shape = e
		a.add_child(f)
		var s := i * total / 12.0 + randf_range(-0.5, 0.5)
		_por_no_trilho(a, s, y)
		add_child(a)
		var visual := Node3D.new()
		a.add_child(visual)
		Cenario.por_peca(visual, "roldana", Transform3D(Basis.IDENTITY, Vector3(0, -0.38, 0)), PECAS)
		var c := Carcaca.new()
		c.mass = 85.0
		c.collision_layer = 1 << 7
		c.collision_mask = 0
		c.angular_damp = 1.5
		c.linear_damp = 0.12
		c.can_sleep = false
		c.position = a.position + Vector3.DOWN * 0.38
		c.rotation.y = randf() * TAU
		add_child(c)
		_ganchos.append([a, c, s])
		Obra.colisor(c, Vector3(0.44, 1.5, 0.28), Vector3(0.02, -1.15, 0))
		Cenario.por_peca(c, "carcaca", Transform3D.IDENTITY, PECAS)
		var j := PinJoint3D.new()
		j.position = a.position
		add_child(j)
		j.node_a = j.get_path_to(a)
		j.node_b = j.get_path_to(c)
	_som_trilho = _voz("fri_motor", Vector3(3, 4, -20), -7.0, true)

func _por_no_trilho(a: Node3D, s: float, y: float) -> void:
	var total := _trilho_soma[_trilho_soma.size() - 1]
	s = fposmod(s, total)
	var i := _trilho_soma.bsearch(s)
	i = clampi(i, 1, _trilho.size() - 1)
	var t := (s - _trilho_soma[i - 1]) / maxf(_trilho_soma[i] - _trilho_soma[i - 1], 0.001)
	var p := _trilho[i - 1].lerp(_trilho[i], t)
	var d := _trilho[i] - _trilho[i - 1]
	a.position = Vector3(p.x, y, p.y)
	a.rotation.y = -atan2(d.y, d.x)

func _ligar_trilho(fala := true) -> void:
	if _trilho_ligado:
		return
	_trilho_ligado = true
	_som_trilho.play()
	Som.em("portao", Vector3(3, 3.4, -20), 2.0, 0.7)
	if fala:
		conversa([["O trilho começou a andar.\nDava pra ir escondido atrás da carne.", 2.4]] + ([["Tinha um homem de terno atrás do vidro.\nOlhava a carne passar e sorria.", 3.0]] if is_instance_valid(_vulto) else []))

func _ocupar_trilho() -> void:
	if _conta_de.has("trilho"):
		return
	var l := _turma("trilho", [
		[Vector3(6.6, 0, -14.6), -80, 10, "metralha"], [Vector3(9.8, 0, -18.4), -90, 5, "pistola"], [Vector3(0.6, 0, -26.2), -60, 13, "spas"],
		[Vector3(10.6, 0, -23.4), -80, 12, "machete"], [Vector3(5.6, 0, -22.6), -90, 9, "metralha"],
		[Vector3(1.6, 3.36, -12.1), -70, 14, "pistola"], [Vector3(10.6, 3.36, -12.1), -80, 14, "metralha"]])
	_do_trilho.assign(l)
	for c in _do_trilho:
		c.aguarda_entrada = true

func _entrar_no_trilho() -> void:
	if _entrou_no_trilho:
		return
	_entrou_no_trilho = true
	_ocupar_trilho()
	for c in _do_trilho:
		if is_instance_valid(c):
			c.aguarda_entrada = false
	# Quem cai na botoeira liga a corrente. Se demorar, alguém esbarra.
	if is_instance_valid(_do_trilho[0]) and _do_trilho[0].estado != Capanga.Estado.MORTO:
		_do_trilho[0].caiu.connect(func(_c: Capanga, _t: String) -> void: _ligar_trilho())
	else:
		_ligar_trilho()
	depois(9.0, _ligar_trilho)

# ------------------------------------------------------------------ degelo

func _antecamara() -> void:
	if marco < 5 and not _conta_de.has("maquinas"):
		_ocupar_maquinas()
		_tarefa("Fazer o degelo")
		conversa([["A trava da câmara 3 era um bloco de gelo.\nDo lado, uma placa apontava a casa de máquinas.", 3.0]])

func _montar_registros() -> void:
	var z := {"azul": -34.0, "verde": -35.2, "vermelho": -36.4}
	for cor: String in z:
		var n := Node3D.new()
		n.position = Vector3(-6.9, 1.25, z[cor])
		n.rotation_degrees.y = 90
		add_child(n)
		var roda := Node3D.new()
		n.add_child(roda)
		Cenario.por_peca(roda, "registro_" + cor, Transform3D.IDENTITY, PECAS)
		_rodas[cor] = roda
	_ponteiro_p = _ponteiro(Vector3(-6.79, 2.85, -34.6), -90, 0.8)
	_pont_t.append(_ponteiro(Vector3(-6.17, 3.3, -36.4), -90, 1.7))
	_pont_t.append(_ponteiro(Vector3(8.6, 2.1, -31.88), 0, 0.78))
	if marco >= 5:
		_grau = 2.0
		_degelou = true
		_liquido = false
		_pressao = 0.0
		return
	usavel(Vector3(-6.9, 1.25, -34.0), "Girar o registro azul", _girar.bind("azul"), 1.35, true)
	usavel(Vector3(-6.9, 1.25, -35.2), "Girar o registro verde", _girar.bind("verde"), 1.35, true)
	usavel(Vector3(-6.9, 1.25, -36.4), "Girar o registro vermelho", _girar.bind("vermelho"), 1.35, true)
	usavel(Vector3(5.4, 1.2, -31.5), "Forçar a trava", func() -> void:
		if not _degelou:
			Som.em("soco", Vector3(5.4, 1.2, -31.7), -2.0, 1.5)
			conversa([["Congelada. No braço não ia.", 2.0]]), 1.6, true)

func _ponteiro(pos: Vector3, giro: float, tam: float) -> Node3D:
	var base := Node3D.new()
	base.position = pos
	base.rotation_degrees.y = giro
	add_child(base)
	var p := Node3D.new()
	p.scale = Vector3.ONE * tam
	base.add_child(p)
	Cenario.por_peca(p, "ponteiro", Transform3D.IDENTITY, PECAS)
	return p

func _nas_maquinas() -> void:
	conversa([["Fechar o azul, esperar o ponteiro, abrir o vermelho.\nEstava escrito na parede.", 3.0]])
	_ocupar_maquinas()
	for c in _da_maquina:
		if is_instance_valid(c):
			c.aguarda_entrada = false

func _ocupar_maquinas() -> void:
	if _conta_de.has("maquinas"):
		return
	_da_maquina.assign(_turma("maquinas", [[Vector3(-16.4, 0, -36.8), 40, 11, "pistola", "bebe"], [Vector3(-12.2, 0, -39.6), 20, 9, "revolver"]]))
	for c in _da_maquina:
		c.aguarda_entrada = true

func _girar(cor: String) -> void:
	if _gas or _degelou:
		return
	var r: Node3D = _rodas[cor]
	Som.em("tambor", r.global_position, 0.0, 0.6)
	create_tween().tween_property(r, "rotation:z", r.rotation.z + TAU * 1.25, 1.1).set_trans(Tween.TRANS_SINE)
	if cor == "azul" and _liquido:
		_liquido = false
		tela.recado("LÍQUIDO FECHADO")
		conversa([["O ponteiro começou a cair.", 1.8]])
	elif cor == "vermelho" and not _liquido and _pressao <= 0.35:
		_gas = true
		_voz("fri_vapor", r.global_position, 3.0).play()
		_vapor(Vector3(-6.7, 2.4, -36.4))
		tela.recado("GÁS QUENTE")
		_tarefa("Segurar a sala até passar do zero")
		_porta_dm.trancada = false
		_reforco("maquinas", [Vector3(-20.0, 0, -27.0), Vector3(-19.4, 0, -26.4)], 4, 2.0)
		_reforco("maquinas", [Vector3(-3.6, 0, -30.2), Vector3(-2.4, 0, -30.0)], 3, 17.0)
	elif cor == "azul":
		conversa([["Já estava fechado.", 1.2]])
	else:
		_errou()

func _errou() -> void:
	_erros += 1
	_liquido = true
	_sirene(5.0, Vector3(-8, 4, -36))
	tela.recado("FORA DE ORDEM")
	if _erros <= 3:
		_reforco("maquinas", [Vector3(-3.2, 0, -30.2)], 2, 1.0)
	conversa([[["Ordem errada. A placa explicava.", "Primeiro o azul. Esperar o ponteiro zerar.\nSó depois o vermelho.", "O verde era pra deixar quieto."][mini(_erros - 1, 2)], 2.4]])

func _vapor(pos: Vector3) -> void:
	var p := _fumaca(pos, Vector3(0.1, 0.2, 0.1), 26, Vector2(0.3, 0.8), 0.16, 1.6)
	(p.process_material as ParticleProcessMaterial).initial_velocity_max = 1.6
	(p.process_material as ParticleProcessMaterial).gravity = Vector3(0, 0.9, 0)

func _abrir_camara() -> void:
	if _degelou:
		return
	_degelou = true
	marco = maxi(marco, 5)
	_ocupar_camara()
	_tarefa("Entrar na câmara 3")
	_voz("fri_gelo", _gelo.position, 6.0).play()
	Efeitos.vidro(_gelo.position, Vector3.BACK, Color(0.8, 0.9, 1.0))
	_gelo.hide()
	Som.em("portao", _folha3.position + Vector3.UP, 3.0, 0.8)
	create_tween().tween_property(_folha3, "position:x", 8.45, 1.9).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	conversa([["O ponteiro passou do zero.\nLá na frente, o gelo largou a porta.", 2.6]])

# ------------------------------------------------------------------ camara 3

func _camara_tres() -> void:
	if marco >= 6 or not _degelou:
		return
	conversa([["Vinte e cinco abaixo de zero.\nFalaram que ia esfriar.", 3.4], ["CAPANGA: Tá frio pra caralho, sô!", 1.4], ["CAPANGA: Por isso que o desgraçado veio de casaco!", 2.0]])
	_ocupar_camara()
	for c in _friorentos:
		if is_instance_valid(c):
			c.aguarda_entrada = false

# Já estão atrás da porta quando o gelo solta. A conversa espera o Guto entrar.
func _ocupar_camara() -> void:
	if _conta_de.has("frio"):
		return
	_friorentos.assign(_turma("frio", [
		[Vector3(5.0, 0, -45.6), 160, 9, "pistola"], [Vector3(-1.4, 0, -42.0), 120, 12, "metralha"], [Vector3(11.0, 0, -44.8), -150, 10, "pistola"],
		[Vector3(12.8, 0, -38.2), -110, 11, "revolver"], [Vector3(17.0, 0, -42.4), -120, 5, "spas"], [Vector3(7.4, 0, -38.6), 170, 9, "pistola"]]))
	for c in _friorentos:
		c.aguarda_entrada = true

func _montar_mesa_do_caroco() -> void:
	var a := Node3D.new()
	a.position = Vector3(16.2, 0.9, -36.75)
	a.rotation_degrees.y = 118
	a.scale = Vector3.ONE * 1.15
	add_child(a)
	Cenario.por_peca(a, "alicate", Transform3D.IDENTITY, PECAS)
	gatilho(Vector3(15.6, 1, -37.0), Vector3(4.2, 2.4, 5.4), func() -> void:
		conversa([["Balança, saco, lacre.\nNa mesma ordem em que eu fazia no posto.", 3.2]]))
	usavel(Vector3(16.2, 0.95, -36.75), "Pegar o alicate", func() -> void:
		a.queue_free()
		Som.em("pegar_arma", Vector3(16, 1, -36.8), 0.0, 1.2)
		tela.recado("ALICATE 44")
		_tarefa("Sair da câmara 3")
		_lacre["texto"] = "Cortar o lacre com o alicate"
		conversa([["O meu alicate.\nAinda tinha a fita que eu enrolei no cabo em 79.", 3.4]])
		_tem_alicate = true, 2.1)

var _tem_alicate := false
var _lacre := {}

func _porta_lacrada() -> void:
	if marco >= 6:
		return
	_lacre = usavel(Vector3(19.9, 1.1, -44.9), "Abrir a porta", func() -> void:
		if not _tem_alicate:
			Som.em("vazio", Vector3(19.9, 1.1, -44.9), 0.0, 0.8)
			conversa([["Fechada com lacre de chumbo. Número 4478.\nSem alicate não abria.", 2.8]])
			return
		_lacre["ligado"] = false
		Som.em("recarga", Vector3(19.9, 1.1, -44.9), 0.0, 1.5)
		_turma("escada", [[Vector3(22.2, 4.0, -30.4), 180, 14, "metralha"], [Vector3(24.6, 0, -47.0), 0, 14, "pistola"]])
		_porta_escada.trancada = false
		_tarefa("Subir pra gerência")
		conversa([["Dezessete anos fechando.\nFoi o primeiro que eu cortei.", 3.0]]), 1.9, true)

## Bolas de fumaca mole: nevoa rente ao chao, vapor de cano
func _fumaca(pos: Vector3, meio: Vector3, n: int, tam: Vector2, alfa: float, vida: float) -> GPUParticles3D:
	var q := QuadMesh.new()
	var m := StandardMaterial3D.new()
	m.albedo_texture = load("res://assets/texturas/fumaca.png")
	m.albedo_color = Color(0.72, 0.82, 0.92, alfa)
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.vertex_color_use_as_albedo = true
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.billboard_keep_scale = true
	m.proximity_fade_enabled = Grafico.forte
	m.proximity_fade_distance = 0.7
	m.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_ALPHA
	m.distance_fade_min_distance = 0.6
	m.distance_fade_max_distance = 2.6
	q.material = m
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = meio
	pm.direction = Vector3(1, 0.05, 0.3)
	pm.spread = 60.0
	pm.initial_velocity_min = 0.05
	pm.initial_velocity_max = 0.22
	pm.gravity = Vector3.ZERO
	pm.angle_min = -180.0
	pm.angle_max = 180.0
	pm.angular_velocity_min = -6.0
	pm.angular_velocity_max = 6.0
	pm.scale_min = tam.x
	pm.scale_max = tam.y
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.25, 0.7, 1.0])
	g.colors = PackedColorArray([Color(1, 1, 1, 0), Color.WHITE, Color.WHITE, Color(1, 1, 1, 0)])
	var gt := GradientTexture1D.new()
	gt.gradient = g
	pm.color_ramp = gt
	var p := GPUParticles3D.new()
	p.draw_pass_1 = q
	p.process_material = pm
	p.amount = n
	p.lifetime = vida
	p.preprocess = vida
	p.fixed_fps = 20
	p.position = pos
	p.visibility_aabb = AABB(-meio - Vector3.ONE * 2.5, meio * 2.0 + Vector3.ONE * 5.0)
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(p)
	return p

# ------------------------------------------------------------------ gerencia

func _movel(nome: String, pos: Vector3, giro: float, tam: Vector3, meio: Vector3, fura := true) -> void:
	var s: StaticBody3D
	if fura:
		s = Tampo.new()
		(s as Tampo).fase = self
	else:
		s = StaticBody3D.new()
	s.position = pos
	s.rotation_degrees.y = giro
	s.add_to_group("chao_nav")
	add_child(s)
	Obra.colisor(s, tam, meio)
	Cenario.por_peca(s, nome, Transform3D.IDENTITY, PECAS)

func _moveis_do_escritorio() -> void:
	_movel("mesa_valdivio", Vector3(21.6, 4.02, -19.4), -90, Vector3(2.8, 0.82, 1.2), Vector3(0, 0.42, 0))
	_movel("vitrine_sala", Vector3(20.2, 4.0, -23.6), 0, Vector3(2.0, 1.05, 0.46), Vector3(0, 0.52, 0))
	_movel("vitrine_sala", Vector3(20.6, 4.0, -15.0), 180, Vector3(2.0, 1.05, 0.46), Vector3(0, 0.52, 0))
	var cad := Node3D.new()
	cad.position = Vector3(23.0, 4.0, -19.9)
	cad.rotation_degrees.y = -118
	add_child(cad)
	Cenario.por_peca(cad, "cadeira_valdivio", Transform3D.IDENTITY, PECAS)
	# vidro de cima a baixo, em cinco folhas
	for i in 5:
		var q := Quebravel.new()
		q.collision_layer = 1 << 7
		q.cor = Color(0.75, 0.85, 0.85)
		q.cacos = 7
		q.area = Vector3(0.05, 2.6, 2.6)
		q.position = Vector3(13.15, 5.55, -25.2 + i * 2.8)
		add_child(q)
		Obra.colisor(q, Vector3(0.05, 2.9, 2.74), Vector3.ZERO)
		var m := QuadMesh.new()
		m.size = Vector2(2.74, 2.88)
		var mat := Obra.vidro(Color(0.62, 0.72, 0.74, 0.16)).duplicate() as StandardMaterial3D
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		Obra.malha(q, m, mat, Vector3.ZERO, Vector3(0, 90, 0), false)
		q.quebrou.connect(func() -> void:
			if is_instance_valid(_vulto):
				_vulto.queue_free())
	_montar_mesa_do_caroco()
	_porta_lacrada()
	_fumaca(Vector3(7.5, 0.34, -41.2), Vector3(12.2, 0.2, 8.4), 150, Vector2(1.6, 3.4), 0.085, 9.0)
	_geada_no_chao()
	_fumaca(Vector3(6.2, 0.25, -31.2), Vector3(1.6, 0.12, 0.7), 16, Vector2(0.7, 1.5), 0.08, 5.0)
	_fumaca(Vector3(19.4, 0.3, -15.2), Vector3(5.6, 0.18, 3.4), 36, Vector2(1.2, 2.4), 0.07, 8.0)

## Mancha macia de gelo no piso da camara 3 e na boca da porta: um desenho so pra tudo
func _geada_no_chao() -> void:
	var q := PlaneMesh.new()
	q.size = Vector2.ONE
	var m := StandardMaterial3D.new()
	m.albedo_texture = load("res://assets/texturas/fumaca.png")
	m.albedo_color = Color(0.86, 0.93, 1.0, 0.5)
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.roughness = 0.55
	q.material = m
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = q
	mm.instance_count = 110
	var r := RandomNumberGenerator.new()
	r.seed = 25
	for i in mm.instance_count:
		var p := Vector3(r.randf_range(-4.6, 19.6), 0.012 + i * 0.00012, r.randf_range(-49.6, -32.8))
		if i % 3 == 0:
			p.x = [-4.5, 19.5][i % 2] + r.randf_range(-0.5, 0.5)
		elif i % 3 == 1:
			p.z = [-49.4, -33.0][i % 2] + r.randf_range(-0.6, 0.6)
		if i < 9:
			p = Vector3(r.randf_range(4.9, 7.6), 0.012 + i * 0.00012, r.randf_range(-31.9, -30.4))
		var t := r.randf_range(1.0, 4.2)
		mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, r.randf() * TAU).scaled(Vector3(t, 1, t * r.randf_range(0.6, 1.0))), p))
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)

func _preparar_gerente() -> void:
	if marco >= 7 or _conta_de.has("valdivio"):
		return
	if is_instance_valid(_vulto):
		_vulto.queue_free()
	_valdivio = _mais_um("valdivio", Vector3(23.4, 4.02, -18.6), -60, 4, _canhao() if Capanga.JEITOS.has(_canhao()) else "revolver", true, 330.0)
	_valdivio.boneco.empunhar(_canhao())
	_valdivio.aguarda_entrada = true
	_valdivio.set_meta("cena", true)
	_valdivio.teimoso = true

func _gerencia() -> void:
	if marco >= 7:
		return
	_preparar_gerente()
	if not is_instance_valid(_valdivio) or _valdivio.estado == Capanga.Estado.MORTO:
		return
	_valdivio.aguarda_entrada = false
	conversa([["VALDÍVIO: Doutor Valdívio, prazer.\nLimpa o pé, que eu mandei lavar.", 2.2], ["VALDÍVIO: Seu irmão passou o dia aqui embaixo.\nEducado. Não contou onde guardou a pasta.", 2.2],
		["GUTO: Pra onde levaram ele?", 1.3], ["VALDÍVIO: Isso é da Secretaria.\nEu só guardo o que me mandam guardar.", 1.4]], _doutor_perde_a_paciencia)
	# outra fala por cima corta a conversa no meio: sem isto ele ficava de pe na sala sem brigar
	depois(16.0, _doutor_perde_a_paciencia)

func _doutor_perde_a_paciencia() -> void:
	if is_instance_valid(_valdivio) and _valdivio.estado == Capanga.Estado.FOLGADO:
		_valdivio.de_paz = false
		_valdivio.acordar()

## Quando o Guto se esconde atras de movel, o Valdivio atira no movel
func _furar_movel(d: float) -> void:
	if not is_instance_valid(_valdivio) or _valdivio.estado in [Capanga.Estado.MORTO, Capanga.Estado.FOLGADO]:
		return
	_tiro_dele -= d
	if _tiro_dele > 0.0 or jogador.global_position.distance_to(_valdivio.global_position) > 14.0 or jogador.global_position.y < 3.0 or _valdivio._enxerga():
		return
	_tiro_dele = randf_range(1.5, 2.3)
	var boca := _valdivio.boneco.boca_da_arma()
	var dir := (jogador.boneco.posicao("Torso") - boca).normalized()
	dir = (dir + Vector3(randf_range(-0.035, 0.035), randf_range(-0.02, 0.02), randf_range(-0.035, 0.035))).normalized()
	Balas.disparar(_valdivio.boneco.posicao("Chest"), boca, dir, 60.0, 24.0, false)
	Efeitos.clarao(boca, dir, 1.7)
	Som.em(Armas.T[_canhao()]["som"], boca, 2.0, 0.85)
	_valdivio.boneco.mira.recuo = 1.4

func _acabou_o_doutor() -> void:
	# a cromada fica do lado do corpo, no lugar do revolver que o comum larga
	if is_instance_valid(_valdivio) and _valdivio.arma != _canhao():
		for a: Node3D in get_tree().get_nodes_in_group("armas_soltas"):
			if a is ArmaSolta and (a as ArmaSolta).tipo == _valdivio.arma and a.global_position.distance_to(_valdivio.global_position) < 5.0:
				a.queue_free()
		arma_no_chao(_canhao(), Vector3(_valdivio.global_position.x, 4.12, _valdivio.global_position.z) + Vector3(0, 0, 0.5), 30)
	_porta_doca.trancada = false
	_tarefa("Sair pela doca")
	conversa([["A pistola custava mais que o meu carro.", 3.4]])
	usavel(Vector3(21.5, 4.9, -20.15), "Ler o ofício", func() -> void: tela.ler("OFÍCIO 214/94",
		"Autorizo a entrada, à 0h do dia 16, no Arquivo desta Secretaria, de cinco servidores e um detido, para localização de documento.\n\nEm três vias.\n\nAristeu Vilarinho\nSecretário Extraordinário do Frio"), 1.7, true)
	usavel(Vector3(25.6, 5.6, -17.4), "Olhar o diploma", func() -> void:
		conversa([["Diploma de doutor.\nO nome da faculdade estava em branco.", 3.0]]), 1.5, true)

# ------------------------------------------------------------------ doca

func _doca() -> void:
	if _celine:
		return
	Som.eco(true)
	_celine = travado(Vector3(20.35, 1.1, -7.7), 145, 1, Travado.Jeito.NORMAL, _corpo_de("celine") if _corpo_de("celine") != "" else "trava2", "Ela tinha vindo de longe procurar uma pessoa.\nNão era pra acabar numa doca.")
	# a toalha do Boleto chegou antes
	var t := Node3D.new()
	_moacir.add_child(t)
	t.position = Vector3(-0.17, 1.42, 0.06)
	t.rotation_degrees = Vector3(0, 90, 8)
	Cenario.por_peca(t, "toalha", Transform3D.IDENTITY, PECAS)
	gatilho(Vector3(17.0, 2.0, -5.0), Vector3(3.4, 2.4, 3.4), func() -> void:
		conversa([["Quatro sachês.\nEle adoçou o café amarrado.", 3.4]]))
	gatilho(Vector3(20.2, 2.0, -7.0), Vector3(3.6, 2.4, 3.2), func() -> void:
		conversa([["CELINE: Pare aí. Mostre as mãos.", 1.2], ["GUTO: Sou eu, moça.", 0.9], ["CELINE: Eu sei quem é. As mãos.", 1.8], ["GUTO: Cê esqueceu uma caixa de fósforo no meu carro.", 1.8], ["CELINE: Não esqueci.", 1.8]], _abrir_doca))
	depois(28.0, _abrir_doca)

func _abrir_doca() -> void:
	if _doca2.position.y > 1.2:
		return
	Som.em("portao", _doca2.position + Vector3.UP * 2.0, 3.0, 0.85)
	create_tween().tween_property(_doca2, "position:y", 4.25, 2.6).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	gatilho(Vector3(20.0, 2.0, -0.9), Vector3(3.3, 2.4, 1.6), func() -> void:
		jogador.ativo = false
		ir_para_fase("quadrinho:praca"))

# ------------------------------------------------------------------ a cada passo

func _physics_process(d: float) -> void:
	super(d)
	var y: float = _extra["trilho_y"]
	_vel_trilho = move_toward(_vel_trilho, 0.85 if _trilho_ligado else 0.0, d * 0.5)
	if _vel_trilho > 0.0 and jogador and jogador.global_position.distance_to(Vector3(3, 0, -20)) < 40.0:
		for g: Array in _ganchos:
			g[2] += _vel_trilho * d
			_por_no_trilho(g[0], g[2], y)
	# maquinas
	_pressao = move_toward(_pressao, 10.0 if _liquido else 0.0, d * (2.5 if _liquido else 0.85))
	if _gas and not _degelou:
		_grau = move_toward(_grau, 3.0, d * 0.72)
		if _grau >= 0.6:
			_abrir_camara()
	if _ponteiro_p:
		_ponteiro_p.rotation_degrees.z = -(135.0 + 270.0 * (_pressao + 0.12 * sin(_relogio * 9.0) * minf(_pressao, 1.0)) / 16.0) - 90.0
		for p in _pont_t:
			p.rotation_degrees.z = -(135.0 + 270.0 * (_grau + 40.0) / 50.0) - 90.0
	_furar_movel(d)
	_esfriar(d)

func _esfriar(d: float) -> void:
	if jogador == null:
		return
	var la := FRIO.has_point(jogador.global_position + Vector3.UP * 0.5)
	_frio = move_toward(_frio, 1.0 if la else 0.0, d * 0.8)
	_ambiente.fog_density = lerpf(0.012, 0.031, _frio)
	_ambiente.fog_light_color = Color("141c2c").lerp(Color("394f5a"), _frio)
	_ambiente.volumetric_fog_density = lerpf(0.0027, 0.018, _frio)
	if _frio <= 0.0:
		return
	# quem treme nao acerta
	for c in _friorentos:
		if is_instance_valid(c) and c.estado != Capanga.Estado.MORTO:
			c._mira += Vector3(randf_range(-1, 1), randf_range(-0.7, 0.7), randf_range(-1, 1)) * 0.17
	_bafo -= d
	if _bafo <= 0.0:
		_bafo = 1.5
		_soltar_bafo(jogador.boneco)
		for c in _friorentos:
			if is_instance_valid(c) and c.estado != Capanga.Estado.MORTO:
				get_tree().create_timer(randf() * 1.2).timeout.connect(func() -> void:
					if is_instance_valid(c) and c.estado != Capanga.Estado.MORTO:
						_soltar_bafo(c.boneco))

func _soltar_bafo(b: Boneco) -> void:
	var frente := b.global_basis.z.normalized()
	Efeitos._jato(b.posicao("Head") + frente * 0.14 + Vector3.DOWN * 0.02, (frente + Vector3.UP * 0.25).normalized(), 5, 1.5, Vector2(0.35, 0.8), Vector2(0.22, 0.42), Efeitos._mat("fumaca", Color(0.95, 0.98, 1.0, 0.3)), 14.0, 0.12, true, 0.7)
