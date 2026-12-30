extends Fase
## Fase 3: Hotel Beira-Mar, a novecentos quilometros do mar. Rua, portaria, copa, elevador de grade, quarto 34,
## escada de servico, segundo andar, piscina vazia e garagem. Os andares sao empilhados de verdade.

const Y1 := 4.5
const Y2 := 8.0
const Y3 := 11.5
const YS := -5.0
const VOLTA := [
	[Vector3(14.4, 0.05, 11.2), 0.78],         # comeco, na rua
	[Vector3(0.0, 0.05, -1.7), 0.0],           # portaria
	[Vector3(3.6, 11.55, -9.5), 1.57],         # terceiro andar
	[Vector3(-10.9, 11.55, -6.6), 0.0],        # depois do telefone
	[Vector3(17.4, 8.05, -9.5), 1.3],          # segundo andar
	[Vector3(-5.7, 0.05, -10.4), 3.6],          # portaria, na volta
	[Vector3(-5.75, -4.95, -10.4), 3.6],        # vestiario da piscina
	[Vector3(-9.4, -4.95, -21.4), 0.9],        # garagem
]
const POCO := Vector3(3.6, 0, -12.7)
const DESTINO := {"P": 0.0, "12": Y1, "27": Y2, "34": Y3}

var _mapa: Dictionary
var _etapa := ""
var _lotes := {}                  ## andar -> [malhas]
var _lampadas: Array = []         ## [luz, andar]
var _visto := ""
var _chave := ""
var _chaves := {}
var _ficha := {}                  ## coisas de usar que mudam no caminho
var _portas := {}
var _olimpio: Travado
var _cab: Node3D
var _grades := {}
var _grade_cab: Array
var _indo := false
var _alvo := 0.0
var _parado := false
var _historia := false            ## a viagem do 34, com tudo que passa na grade
var _passou := {}
var _motor: AudioStreamPlayer3D
var _dupla: Array[Node3D] = []
var _subida: Array
var _descida: Array
var _desceu := false              ## a passagem da piscina ja abriu
var _porta_rua: Node3D
var _portao: Node3D
var _vidraca: Node3D
var _arma_vitrine: Node3D
var _caminhao: Node3D
var _homem: Travado
var _fone: Node3D
var _gancho: Node3D
var _tocando := false
var _toque := 0.0
var _gota := 2.0
var _luz_cab: OmniLight3D
var _viu := {}

## Porta de quarto: a mesma dobradica, com a folha do hotel
class PortaHotel extends Porta:
	func _init() -> void:
		arquivo = "hotel_pecas"

func nascimento() -> Array:
	return VOLTA[mini(marco, VOLTA.size() - 1)]

func area_de_andar() -> AABB:
	return AABB(Vector3(-31, -8.4, -25.4), Vector3(65, 23, 40.4))

func aviso_de_espera() -> String:
	return "O elevador está descendo..."

func bagagem() -> Dictionary:
	return {"pistola": 2, "spas": 1}

func elenco() -> Dictionary: return super().merged({5: 2, 13: 1})

func camera_do_menu() -> Array:
	return [Vector3(10.6, 1.1, 11.9), Vector3(-3.6, 6.6, 0), 66.0]

func nova_onda() -> void:
	pass       # aqui ninguem chega em onda: cada andar tem os seus

# ------------------------------------------------------------------ montagem

func montar() -> void:
	raio_de_andar = 0.3
	armas_da_turma = ["pistola", "pistola", "revolver", "metralha"]
	_mapa = JSON.parse_string(FileAccess.get_file_as_string(Cenario.PASTA + "hotel_mapa.json"))
	clima(1.77, 5.7, 0.21, 0.62)
	_ambiente.tonemap_exposure = 2.01
	_ambiente.glow_intensity = 0.53
	_ambiente.fog_density = 0.015
	carregar("hotel")
	Bagagem.hotel(self)
	luz(Vector3(-7.36, 2.27, -7.01), Color("ffc083"), 1.04, 3.9, false)
	luz(Vector3(0.35, 2.3, -1.65), Color("80a7cb"), 2.6, 6.3, false)
	luz(Vector3(-8.04, 13.5, -9.46), Color("8caebb"), 0.96, 4.2, false)
	luz(Vector3(0.42, 12.86, -9.5), Color("c79b69"), 0.51, 4.1, false)
	_separar_andares()
	_pisos()
	_montar_portas()
	_montar_elevador()
	_montar_portaria()
	_montar_vitrine()
	_montar_34()
	_montar_rua()
	_gente()
	_roteiro()
	_sondas()

func _sondas() -> void:
	sonda(Vector3(-0.5, 2.0, -5.6), Vector3(17.2, 4.4, 11.4), true)
	sonda(Vector3(13.5, 2.0, -7.1), Vector3(10.8, 4.4, 14.4), true)
	sonda(Vector3(13.5, 1.8, -17.5), Vector3(10.8, 3.8, 6.4), true)
	sonda(Vector3(1.5, Y3 + 1.6, -9.5), Vector3(35, 3.3, 3.5), true)
	sonda(Vector3(2.95, Y3 + 1.6, -3.9), Vector3(6.6, 3.3, 7.6), true)
	sonda(Vector3(-12.7, Y3 + 1.6, -3.9), Vector3(6.4, 3.3, 7.6), true)
	sonda(Vector3(1.5, Y2 + 1.6, -9.5), Vector3(35, 3.3, 3.5), true)
	sonda(Vector3(9.4, Y2 + 1.6, -3.9), Vector3(19, 3.3, 7.6), true)
	sonda(Vector3(8.9, YS + 1.6, -13.6), Vector3(20, 7.6, 22.4), true)
	sonda(Vector3(1.5, 4.0, 8.0), Vector3(69, 16, 15.6), false)

## O glb vem em lotes por andar (hot_luz.py): R rua, S subsolo, T terreo, 1, 2, 3
func _separar_andares() -> void:
	for k in ["R", "S", "T", "1", "2", "3"]:
		_lotes[k] = []
	for mi: MeshInstance3D in find_children("fixo_*", "MeshInstance3D", true, false):      # inclui as malhas so de sombra
		_lotes[String(mi.name).trim_prefix("fixo_").trim_prefix("v_").split("_")[0]].append(mi)   # fixo_v = peca com luz no vertice
	for l: Light3D in find_children("*", "Light3D", true, false):
		if l is DirectionalLight3D:
			continue
		var p := l.global_position if l.is_inside_tree() else l.position
		_lampadas.append([l, "R" if p.z > 0.0 else "S" if p.y < -0.3 else "T" if p.y < 4.4 else "1" if p.y < 7.8 else "2" if p.y < 11.3 else "3"])

var _moveis := {}
func _separar_objetos() -> void:
	for k in ["S", "T", "1", "2", "3"]:
		_moveis[k] = []
	for o: Objeto in find_children("*", "Objeto", true, false):
		var p := o.global_position
		if p.z < -0.2:
			_moveis["S" if p.y < -0.6 else "T" if p.y < 4.2 else "1" if p.y < 7.7 else "2" if p.y < 11.1 else "3"].append(o)

## So desenha os andares que da pra ver de onde se esta, e so acende as lampadas de perto: sao umas noventa no predio
func _ver_andares() -> void:
	if jogador == null:
		return
	var p := jogador.global_position
	var escada := p.x < -1.0 and p.x > -8.0 and p.z < -9.8
	var servico := p.x > 15.0 and p.z < -11.2
	var v := ""       # malha
	var c := ""       # lampada
	if p.y < -0.3:
		v = "S"
		c = "S"
		if p.x < -8.0 and p.y > -2.2:
			v += "T"
		if escada and p.y > -4.2 or p.x < -7.9:
			v += "TR"
			c += "T" if escada else "R"
	else:
		v = "R" + ("T" if p.y < 7.6 else "") + ("1" if p.y < 9.4 else "") + ("2" if p.y < 12.4 else "") + "3"
		# do meio da portaria, do salao e da copa nao se ve andar nenhum de cima: so da escada, do elevador e da rua
		if p.y < 3.2 and p.z < -1.5 and p.z > -9.0 and not _na_cabine():
			v = "RT"
		# a escada que desce pra piscina aparece da portaria inteira, e a garagem existe inteira pra quem esta na rampa dela
		if p.y < 4.0 and p.z < 0.6 and p.x < 8.3:
			v += "S"
			if p.z < -5.2 or p.x < -8.0:
				c += "S"
		if p.y < 4.0:
			c += "TR" + ("j" if p.z > 0.5 else "") + ("1" if p.z < -10.8 else "")
		elif p.y < 7.2:
			c += "1" + ("T" if p.y < 4.6 or escada else "") + ("2" if p.y > 6.0 else "")
		elif p.y < 10.9:
			c += "2" + ("1" if escada else "") + ("3" if servico else "")
		else:
			c += "3" + ("2" if servico else "") + ("R" if p.z > -7.7 else "")
	var aqui := "R" if p.z > 0.5 else "S" if p.y < -0.6 else "T" if p.y < 3.6 else "1" if p.y < 7.2 else "2" if p.y < 10.7 else "3"
	var vao := escada or servico or _na_cabine()
	var k0 := v + "|" + c + "|" + aqui + str(vao)
	if k0 == _visto:
		return
	if _visto == "":
		_separar_objetos()
	_visto = k0
	for k: String in _lotes:
		for mi: MeshInstance3D in _lotes[k]:
			mi.visible = v.contains(k)
	# movel de andar em que ninguem esta: so aparece se da pra estar olhando pra ele de perto
	for k: String in _moveis:
		var ve := v.contains(k) and (k == "S" or k == "T" or k == aqui or vao)
		for o: Variant in _moveis[k]:
			if is_instance_valid(o):
				(o as Node3D).visible = ve
	for l: Array in _lampadas:
		if is_instance_valid(l[0]):
			(l[0] as Light3D).visible = c.contains(l[1]) or c.contains("j") and l[1] == "3" and (l[0] as Light3D).position.x < -9.6

func _pisos() -> void:
	var lad := Obra.chao("ladrilho", 1.3, Color(0.74, 0.76, 0.74), 0.0, 0.85)
	var taco := Obra.chao("taco", 1.7, Color(0.62, 0.56, 0.5), 0.0, 0.55)
	var coz := Obra.chao("ladrilho", 0.9, Color(0.66, 0.66, 0.62), 0.08, 0.6)
	piso(-9.1, 8.1, -11.3, 0.15, lad)
	piso(-7.1, -1.3, -11.6, -11.3, lad)
	piso(2.5, 4.7, -11.44, -11.3, lad)
	piso(8.1, 19.0, -14.3, 0.15, taco)
	piso(8.1, 19.0, -20.8, -14.3, coz)
	piso(5.1, 8.1, -17.3, -11.3, coz)
	piso(-33.5, 36.5, 0.15, 3.3, Obra.chao("concreto", 1.9, Color("6f6e6d"), 0.8, 0.85, 1.0))
	piso(-33.5, 36.5, 3.3, 12.4, Obra.chao("asfalto_ruim", 4.2, Color(0.95, 0.96, 1.0), 1.0, 0.95, 1.0))
	piso(-33.5, 36.5, 12.4, 14.9, Obra.chao("concreto", 1.9, Color("67665f"), 0.8, 0.85, 1.0))
	for r: Array in _mapa["rampas"]:
		_rampa(r)
	# sacada do 34: a grade agora segura gente, mesmo pulando
	for q: Array in [[Vector3(2.7, 2.6, 0.1), Vector3(-14.1, Y3 + 1.3, 1.38)], [Vector3(0.1, 2.6, 1.2), Vector3(-15.42, Y3 + 1.3, 0.8)], [Vector3(0.1, 2.6, 1.2), Vector3(-12.78, Y3 + 1.3, 0.8)]]:
		solido(q[0], q[1]).collision_layer = 1 << 7
	# escada de marinheiro do fundo da piscina
	for x: float in [5.2, 11.8]:
		escada_de_mao(Vector3(x, -7.8, -20.02), YS, Vector3(0, 0, 1))
	for x: float in [-31.6, 34.6]:
		solido(Vector3(0.3, 5, 15), Vector3(x, 2.5, 7.4)).collision_layer = 1 << 7

## Piso inclinado debaixo dos degraus: [x0, x1, z0, y0, z1, y1]
func _rampa(r: Array) -> void:
	var a := Vector3((r[0] + r[1]) * 0.5, r[3] + 0.04, r[2])
	var b := Vector3(a.x, r[5] + 0.04, r[4])
	var s := StaticBody3D.new()
	s.add_to_group("chao_nav")
	add_child(s)
	s.look_at_from_position((a + b) * 0.5, b, Vector3.UP)
	Obra.colisor(s, Vector3(r[1] - r[0], 0.24, a.distance_to(b) + 0.06), Vector3(0, -0.12, 0))

func _por_porta(nome: String, pos: Vector3, giro := 0.0, trancada := false, peca := "porta_quarto") -> void:
	var p := PortaHotel.new()
	p.peca = peca
	p.alto = 2.13
	p.trancada = trancada
	p.position = pos
	p.rotation_degrees.y = giro
	add_child(p)
	_portas[nome] = p

func _montar_portas() -> void:
	var cedo := marco < 3
	_por_porta("12", Vector3(0.1, Y1, -11.3), 0, true)
	_por_porta("27", Vector3(0.1, Y2, -11.3), 0, true)
	_por_porta("34", Vector3(-11.5, Y3, -7.7), 0, cedo)
	_por_porta("servico3", Vector3(16.2, Y3, -11.3), 0, cedo, "porta_servico")
	_por_porta("servico2", Vector3(16.2, Y2, -11.3), 0, cedo, "porta_servico")
	_por_porta("21", Vector3(16.5, Y2, -7.7), 0, cedo)
	_por_porta("21-22", Vector3(12.7, Y2, -5.4), -90)
	_por_porta("22-23", Vector3(6.3, Y2, -3.2), -90)
	_por_porta("23", Vector3(0.9, Y2, -7.7), 0, cedo)
	_por_porta("28a", Vector3(7.2, Y2, -11.3), 0, cedo)
	_por_porta("28b", Vector3(12.8, Y2, -11.3), 0, cedo)
	_por_porta("copa", Vector3(8.1, 0, -16.6), -90, false, "porta_servico")
	_por_porta("maquinas", Vector3(-1.1, YS, -23.6), -90, marco < 7, "porta_servico")
	_por_porta("garagem", Vector3(-8.1, YS, -22.8), -90, false, "porta_servico")
	# grades da escada social: a de subir abre quando eles sobem, a da piscina quando o porteiro deixa
	_subida = _grade_escada(Vector3(-5.75, 0, -11.2), not cedo)
	_descida = _grade_escada(Vector3(-2.65, 0, -11.2), marco >= 6)
	_desceu = marco >= 6
	# porta de aco da rua e portao da garagem
	_porta_rua = _chapa_de_correr(Vector3(0, 0 if not cedo else 3.4, 0.24), not cedo)
	_portao = _chapa_de_correr(Vector3(-13.2, 0, 0.12), true)

## Grade sanfonada da escada social: recolhe pro canto do vao, sem folha aberta atravessada na portaria
func _grade_escada(pos: Vector3, aberta: bool) -> Array:
	var no := Node3D.new()
	no.position = pos + Vector3(-1.24, 0, 0)
	add_child(no)
	Cenario.por_peca(no, "grade", Transform3D(Basis.from_scale(Vector3(1.24, 1.05, 1.0)), Vector3.ZERO), "hotel_pecas")
	var b := StaticBody3D.new()
	b.collision_layer = 1 << 7
	b.position = pos
	add_child(b)
	Obra.colisor(b, Vector3(2.5, 2.5, 0.08), Vector3(0, 1.25, 0))
	var g := [no, b]
	if aberta:
		_abrir_grade(g, true, 0.0)
	return g

func _chapa_de_correr(pos: Vector3, fechada: bool) -> Node3D:
	var b := AnimatableBody3D.new()
	b.sync_to_physics = false
	b.position = pos
	add_child(b)
	Cenario.por_peca(b, "portao_garagem", Transform3D.IDENTITY if pos.x < -5.0 else Transform3D(Basis.from_scale(Vector3(0.74, 0.94, 1)), Vector3.ZERO), "hotel_pecas")
	Obra.colisor(b, Vector3(4.3 if pos.x < -5.0 else 3.2, 3.2, 0.1), Vector3(0, 1.6, 0))
	b.visible = fechada
	return b

# ------------------------------------------------------------------ portaria, copa e vitrine

func _montar_portaria() -> void:
	for n: String in ["12", "27", "34"]:
		var q: Array = _mapa["chaves"][n]
		var no := Node3D.new()
		no.position = Vector3(q[0] + 0.02, q[1], q[2])
		add_child(no)
		Cenario.por_peca(no, "chave", Transform3D.IDENTITY, "hotel_pecas")
		_chaves[n] = no
		if marco < 2:
			_ficha["chave" + n] = usavel(no.position, "Pegar a chave do " + n, _pegar_chave.bind(n), 1.25, true)
	_radio()
	if marco < 3:
		_olimpio = travado(Vector3(-7.95, 0.0, -2.35), 96, 8, Travado.Jeito.NORMAL, "olimpio", "O Olímpio só tomava conta das chaves.\nNão tinha nada com isso.")
		_gesticular(_olimpio, "espera2")
		usavel(Vector3(-6.9, 1.1, -2.6), "Falar com o porteiro", _falar_com_olimpio, 1.7)
		usavel(Vector3(-7.0, 1.15, -4.0), "Ver o livro de hóspedes", _ler_livro, 1.6, true)
	usavel(Vector3(12.8, 1.5, -14.7), "Ver a comanda de domingo", func() -> void:
		tela.ler("COMANDA. DOMINGO", "2 cafés\n8 açúcares\n\n3º andar\nBater duas vezes.", func() -> void:
			if not _viu.has("comanda"):
				_viu["comanda"] = true
				tela.narrar("Dois cafés, oito açúcares.\nO Cido tomava com quatro.", 3.4)
				_tarefa("Terceiro andar. Achar a chave certa")), 1.5, true)
	if marco < 6:
		var m := arma_no_chao("machete" if Armas.T.has("machete") else "revolver", Vector3(13.35, 0.95, -17.15), 20)
		m.tree_exited.connect(func() -> void:
			if is_inside_tree() and jogador != null and jogador.ativo:
				tela.narrar("Facão de abrir coco.\nMais afiado do que precisava.", 3.2))
	cafezinho(Vector3(18.3, 0.93, -12.4))
	cafezinho(Vector3(-14.8, Y2 + 0.01, -10.7))
	cafezinho(Vector3(7.2, Y3 + 0.01, -2.4))
	cafezinho(Vector3(-2.2, YS + 0.01, -8.0))

func _radio() -> void:
	if marco < 3:
		_laco("hot_radio", Vector3(-7.0, 1.3, -2.35), -9.0, 3.0)
	_laco("hot_neon", Vector3(-2.0, 5.0, 2.6), -17.0, 3.0)
	_laco("hot_neon", Vector3(-9.6, 11.6, 1.0), -19.0, 2.5)

func _laco(nome: String, pos: Vector3, db: float, perto: float) -> AudioStreamPlayer3D:
	var s := (load("res://assets/sons/%s.wav" % nome) as AudioStreamWAV).duplicate() as AudioStreamWAV
	s.loop_mode = AudioStreamWAV.LOOP_FORWARD
	s.loop_end = int(s.get_length() * s.mix_rate)
	var a := AudioStreamPlayer3D.new()
	a.stream = s
	a.unit_size = perto
	a.volume_db = db
	a.max_distance = 30.0
	a.bus = "Lugar"
	a.position = pos
	a.autoplay = nome != "hot_elevador"
	add_child(a)
	return a

func _som(nome: String, pos: Vector3, db := 0.0) -> void:
	var a := AudioStreamPlayer3D.new()
	a.stream = load("res://assets/sons/%s.wav" % nome)
	a.unit_size = 7.0
	a.volume_db = db
	a.bus = "Lugar"
	a.position = pos
	add_child(a)
	a.play()
	a.finished.connect(a.queue_free)

func _falar_com_olimpio() -> void:
	_viu["olimpio"] = true
	conversa([["OLÍMPIO: Dezoito a diária, adiantado.\nO senhor não tá com calor, não?", 1.6], ["GUTO: Vai esfriar.", 1.6], ["GUTO: Procuro um hóspede. Assina com F.", 1.6], ["OLÍMPIO: De hóspede eu não falo, moço.", 1.6],
		["GUTO: E se eu olhar o livro?", 1.4], ["OLÍMPIO: O livro fica aberto aí.\nEu tô ouvindo o rádio.", 2.4]], func() -> void:
			_tarefa("Olhar o livro de hóspedes"))

func _ler_livro() -> void:
	tela.ler("LIVRO DE HÓSPEDES", "11  Adalgisa Moura, rendeira\n12\n13  casal Brito\n15  Sr. Nogueira\n17  Irmã Consolação\n\n20  Trio Araguaia\n25  Zulmira e mãe\n26  Dr. Peixoto, dentista\n27\n\n33  fechado, goteira\n34\n36  fechado, goteira", func() -> void:
		if not _viu.has("livro"):
			_viu["livro"] = true
			tela.narrar("Três quartos sem nome: 12, 27 e 34.\nUm deles era o do Finado.", 3.2)
			_tarefa("Descobrir o quarto do Finado"))

func _pegar_chave(n: String) -> void:
	for k: String in _chaves:
		(_chaves[k] as Node3D).visible = k != n
		_ficha["chave" + k]["ligado"] = k != n
	_chave = n
	Som.em("cartucho", (_chaves[n] as Node3D).position, -4.0, 1.5)
	tela.recado("CHAVE DO " + n)
	(_portas[n] as Porta).trancada = false
	_tarefa("Subir de elevador")
	if n == "34" and not _viu.has("dica34"):
		_viu["dica34"] = true
		tela.narrar("Trinta e quatro. A chave estava quente.\nAlguém tinha acabado de pendurar.", 2.8)

func _montar_vitrine() -> void:
	var t := "thompson" if Armas.T.has("thompson") else "metralha"
	var no := Node3D.new()
	no.position = Vector3(18.3, 1.32, -8.72)
	no.rotation_degrees = Vector3(0, 90, 0)
	add_child(no)
	var a := Arma.nova(t)
	a.rotation_degrees = Vector3(-14, 0, 4)
	a.scale = Vector3.ONE * 1.15
	no.add_child(a)
	_arma_vitrine = no
	for z: float in [-0.3, 0.22]:
		Obra.tubo(no, 0.012, 0.42, Obra.liso(Color("a9803c"), 0.35, 0.9), Vector3(z, -0.24, -0.02))
	var v := StaticBody3D.new()
	v.position = Vector3(18.0, 1.6, -8.8)
	add_child(v)
	Obra.colisor(v, Vector3(0.04, 1.5, 1.9), Vector3.ZERO)
	Obra.caixa(v, Vector3(0.008, 1.5, 1.88), Obra.vidro(Color(0.75, 0.82, 0.82, 0.13)), Vector3.ZERO, Vector3.ZERO, false)
	for s: float in [-0.95, 0.95]:
		Obra.caixa(v, Vector3(0.68, 1.5, 0.008), Obra.vidro(Color(0.75, 0.82, 0.82, 0.13)), Vector3(0.36, 0, s), Vector3.ZERO, false)
	_vidraca = v
	gatilho(Vector3(16.5, 1, -8.8), Vector3(3.2, 3, 3.4), func() -> void:
		if marco < 5:
			tela.narrar("O dono do hotel foi pracinha.\nA medalha e a Thompson vieram da Itália com ele.", 3.4))
	if marco >= 6:
		_quebrar_vitrine(false)

func _quebrar_vitrine(barulho := true) -> void:
	if not is_instance_valid(_vidraca):
		return
	if barulho:
		for i in 5:
			Efeitos.vidro(_vidraca.position + Vector3(0, randf_range(-0.6, 0.6), randf_range(-0.8, 0.8)), Vector3(-1, 0, 0), Color(0.75, 0.85, 0.85), i > 1)
	_vidraca.queue_free()
	_arma_vitrine.queue_free()
	var t := "thompson" if Armas.T.has("thompson") else "metralha"
	arma_no_chao(t, Vector3(18.06, 0.9, -8.8), 90)
	usavel(Vector3(18.1, 1.0, -9.5), "Abrir a caixa de charuto", func() -> void:
		tela.ler("CAIXA DE CHARUTO", "Munição do Comendador.\n\nSó pra festa de 8 de maio.", func() -> void:
			if not jogador.armas.has(t):
				tela.recado(jogador.pegar_arma(t, 0))
			jogador.armas[t]["reserva"] += int(Armas.T[t]["pente"]) * 2
			Som.tocar("pegar_arma", -4.0)
			tela.recado("MUNIÇÃO DO COMENDADOR")), 1.5)

# ------------------------------------------------------------------ elevador

func _montar_elevador() -> void:
	_cab = Node3D.new()
	_cab.position = POCO + Vector3.UP * (0.0 if marco < 2 else Y3 if marco == 2 else 0.0)
	add_child(_cab)
	Cenario.por_peca(_cab, "cabine", Transform3D.IDENTITY, "hotel_pecas")
	var chao := AnimatableBody3D.new()
	chao.sync_to_physics = false
	chao.add_to_group("chao_nav")
	_cab.add_child(chao)
	Obra.colisor(chao, Vector3(2.5, 0.3, 2.6), Vector3(0, -0.15, 0.02))
	var lados := AnimatableBody3D.new()       # bala e olhar passam pela grade; gente nao
	lados.sync_to_physics = false
	lados.collision_layer = 1 << 7
	lados.add_to_group("chao_nav")
	_cab.add_child(lados)
	for q: Array in [[Vector3(0.08, 2.5, 2.5), Vector3(1.22, 1.25, 0)], [Vector3(0.08, 2.5, 2.5), Vector3(-1.22, 1.25, 0)], [Vector3(2.5, 2.5, 0.08), Vector3(0, 1.25, -1.22)]]:
		Obra.colisor(lados, q[0], q[1])
	_luz_cab = OmniLight3D.new()
	_luz_cab.light_color = Color("ffd9a0")
	_luz_cab.light_energy = 2.4
	_luz_cab.omni_range = 5.0
	_luz_cab.shadow_enabled = true
	_luz_cab.shadow_normal_bias = 3.0
	_luz_cab.position = Vector3(0, 2.28, 0)
	_cab.add_child(_luz_cab)
	_grade_cab = _grade(_cab, Vector3(-0.98, 0, 1.2))
	for k: String in ["P", "12", "27", "34"]:
		_grades[k] = _grade(self, Vector3(2.62, DESTINO[k], -11.22))
		usavel(Vector3(4.95, DESTINO[k] + 1.2, -11.0), "Chamar o elevador", _chamar.bind(k), 1.3, true)
	_motor = _laco("hot_elevador", Vector3.ZERO, -9.0, 5.0)
	_motor.reparent(_cab, false)
	if marco < 3:
		_ficha["painel"] = usavel(_cab.position + Vector3(-0.3, 1.2, 0), "Subir", _apertar, 1.6, true)
	_abrir_grade(_grade_cab, true, 0.0)
	_abrir_grade(_grades["P" if _cab.position.y < 1.0 else "34"], true, 0.0)

func _grade(pai: Node3D, pos: Vector3) -> Array:
	var no := Node3D.new()
	no.position = pos
	pai.add_child(no)
	var b := StaticBody3D.new()
	b.collision_layer = 1 << 7
	b.position = pos + Vector3(0.98, 1.2, 0)
	pai.add_child(b)
	Obra.colisor(b, Vector3(2.0, 2.4, 0.08), Vector3.ZERO)
	Cenario.por_peca(no, "grade", Transform3D.IDENTITY, "hotel_pecas")
	return [no, b]

func _abrir_grade(g: Array, abre: bool, tempo := 0.7) -> void:
	(g[1] as StaticBody3D).collision_layer = 0 if abre else 1 << 7
	var x := 0.13 if abre else 1.0
	if tempo <= 0.0:
		(g[0] as Node3D).scale.x = x
		return
	_som("hot_grade", (g[0] as Node3D).global_position + Vector3.UP, -5.0)
	create_tween().tween_property(g[0], "scale:x", x, tempo).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)

func _andar_da_cabine() -> String:
	for k: String in DESTINO:
		if absf(_cab.position.y - DESTINO[k]) < 0.05:
			return k
	return ""

func _na_cabine() -> bool:
	var d := jogador.global_position - _cab.position
	return absf(d.x) < 1.3 and absf(d.z) < 1.3 and d.y > -0.6 and d.y < 2.4

func _apertar() -> void:
	if _indo:
		return
	var aqui := _andar_da_cabine()
	if aqui != "P":
		_viajar("P")
	elif _chave == "":
		if _viu.has("olimpio"):
			tela.narrar("OLÍMPIO: Sem chave de quarto ele não sobe, moço.", 2.6)
		else:
			tela.narrar("O botão não acendia sem a chave de um quarto.", 2.4)
	else:
		_viajar(_chave)

func _chamar(k: String) -> void:
	if not _indo and _andar_da_cabine() != k and marco < 3 and not _historia:
		_viajar(k)
	else:
		Som.tocar("vazio", -8.0, 0.8)

func _viajar(k: String) -> void:
	var de := _andar_da_cabine()
	_indo = true
	_parado = true
	_historia = k == "34"
	_alvo = DESTINO[k]
	_abrir_grade(_grade_cab, false)
	if de != "":
		_abrir_grade(_grades[de], false)
	if _historia:
		_por_dupla()
	await get_tree().create_timer(0.9, false).timeout
	_som("hot_parada", _cab.position, -8.0)
	_motor.play()
	_parado = false

## Garapa e Boleto, no segundo andar, com o panetone
func _por_dupla() -> void:
	for q: Array in [[Vector3(2.95, Y2, -10.1), 172, 1, "tamandua1"], [Vector3(4.15, Y2, -10.15), 190, 5, "tamandua3"]]:
		var t := travado(q[0], q[1], q[2], Travado.Jeito.NORMAL, q[3])
		t.vida = 1e9
		_gesticular(t, "espera1" if _dupla.is_empty() else "olha")
		_dupla.append(t)
	var p := Node3D.new()
	p.position = Vector3(3.62, Y2, -10.5)
	add_child(p)
	Obra.caixa(p, Vector3(0.44, 0.44, 0.44), Obra.liso(Color("6b4a2c"), 0.8), Vector3(0, 0.22, 0))
	Cenario.por_peca(p, "panetone", Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * 1.25), Vector3(0, 0.44, 0)), "hotel_pecas")
	_dupla.append(p)

## Quem so esta ali tambem se mexe
func _gesticular(t: Travado, qual: String) -> void:
	t.boneco.gesto(qual)

func _uma_vez(k: String) -> bool:
	if _passou.has(k):
		return false
	_passou[k] = true
	return true

func _mexer_elevador(delta: float) -> void:
	if not _indo or _parado:
		return
	var y := _cab.position.y
	var vel := 1.25
	if _historia:
		# elevador velho sobe devagar, mas sempre no mesmo passo. Quem se ajeita ao tempo e a conversa, nao ele
		vel = 0.75
	var falta := absf(_alvo - y)
	vel *= clampf(falta * 2.2, 0.12, 1.0)
	var ny := move_toward(y, _alvo, vel * delta)
	if jogador and _na_cabine():
		jogador.global_position.y += ny - y
	_cab.position.y = ny
	if not _historia and _alvo > y and y > 3.2 and _uma_vez("travados"):
		tela.narrar("Um deles travou com a chave na mão,\na um palmo da fechadura.", 2.6)
	if _historia:
		_contar_viagem(ny)
	if is_equal_approx(ny, _alvo):
		_chegou_elevador()

func _contar_viagem(y: float) -> void:
	if y > 1.6 and _uma_vez("engasgo"):
		_som("hot_parada", _cab.position + Vector3.UP * 2, -9.0)
		var t := create_tween()
		for i in 5:
			t.tween_property(_luz_cab, "light_energy", 0.25, 0.05)
			t.tween_property(_luz_cab, "light_energy", 2.0, 0.09 + 0.1 * (i % 2))
		t.tween_property(_luz_cab, "light_energy", 1.5, 0.3)
		conversa([["BOLETO: O Finado pede dois cafés todo domingo.", 1.2], ["GARAPA: E quem vem?", 0.7], ["BOLETO: Ninguém. Esfria.", 0.9]], func() -> void:
			if _dupla.size() > 1:
				_gesticular(_dupla[1] as Travado, "fala1")
			conversa([["BOLETO: Bom dia.", 1.6], ["Dois da Tamanduá, com um panetone.\nUm deles me deu bom dia.", 2.0]]))
	if y > 9.6 and _uma_vez("tres"):
		for n in _dupla:
			n.queue_free()
		_dupla.clear()
		_turma("elevador", [[Vector3(-1.4, Y3, -8.7), 122, 9, "revolver"], [Vector3(8.4, Y3, -9.0), 238, 10, "pistola"], [Vector3(4.4, Y3, -5.6), 184, 11, "metralha"]])

func _chegou_elevador() -> void:
	_indo = false
	_motor.stop()
	_som("hot_parada", _cab.position + Vector3.UP * 2, -2.0)
	var k := _andar_da_cabine()
	if _historia:
		jogador._tremer(0.3)
		await get_tree().create_timer(1.3, false).timeout
	_abrir_grade(_grade_cab, true)
	_abrir_grade(_grades[k], true)
	_historia = false
	if k == "34":
		_ficha["painel"]["ligado"] = false
		marco = maxi(marco, 2)

# ------------------------------------------------------------------ quarto 34 e o telefone

func _montar_34() -> void:
	_gancho = Node3D.new()
	var q: Array = _mapa["telefone"]
	_gancho.position = Vector3(q[0], q[1], q[2])
	add_child(_gancho)
	Cenario.por_peca(_gancho, "gancho", Transform3D.IDENTITY, "hotel_pecas")
	bilhete(Vector3(-15.42, Y3 + 0.63, -3.7), "LEMBRAR", "O do 15 me segue.\nNão escuta do lado esquerdo.\nO Olímpio é bom. Gosta de pudim.\n\nPagar o Tonho.", 20)
	bilhete(Vector3(-15.42, Y3 + 0.63, -4.3), "RASCUNHO", "Guto, senta antes de ler.\n\n\n\n\n", 70, func() -> void:
		if not _viu.has("rascunho"):
			_viu["rascunho"] = true
			tela.narrar("O resto da folha estava em branco.\nNo lixo tinha mais quatro iguais.", 3.0))
	if marco >= 3:
		return
	_ficha["fotos"] = usavel(Vector3(-9.75, Y3 + 1.5, -4.2), "Olhar as fotos", func() -> void:
		tela.narrar("Era eu em todas. No silo, no bar, no cemitério.\nA mais antiga era do dia do enterro.", 3.8)
		_adiantar(5.5), 1.9)
	_ficha["folhinhas"] = usavel(Vector3(-15.6, Y3 + 1.4, -2.3), "Ver as folhinhas", func() -> void:
		tela.narrar("Todo 15 de dezembro marcado de caneta.\nAchei que era o dia de me matar.", 3.6)
		_adiantar(5.5), 1.9)
	_ficha["fone"] = usavel(_gancho.position, "Atender o telefone", _atender, 1.6)
	_ficha["fone"]["ligado"] = false

var _espera_toque := -1.0

func _adiantar(s: float) -> void:
	if _espera_toque > s:
		_espera_toque = s

func _entrou_no_34() -> void:
	_tarefa("Quarto 34")
	tela.narrar("Cama feita, lençol esticado.\nTinha saído com pressa e deixado a luz acesa.", 3.6)
	_espera_toque = 15.0

func _comecar_a_tocar() -> void:
	_tocando = true
	_toque = 0.0
	_ficha["fone"]["ligado"] = true
	_tarefa("Atender o telefone")
	# la embaixo, no orelhao em frente, tem alguem
	_homem = travado(Vector3(_mapa["orelhao"][0] + 0.05, 0.0, _mapa["orelhao"][1] - 0.72), 0, 0, Travado.Jeito.NORMAL, "cido")
	_homem.vida = 1e9
	_gesticular(_homem, "telefone")

func _atender() -> void:
	_tocando = false
	_gancho.visible = false
	Som.em("pegar_arma", _gancho.position, -10.0, 1.6)
	await conversa([["VOZ: Quem tá no meu quarto?", 1.6], ["GUTO: Quem tá no telefone?", 1.8]])
	await get_tree().create_timer(2.6, false).timeout
	if jogador.estado == Jogador.Estado.MORTO:
		return
	await conversa([["VOZ: Cê veio de casaco.", 1.9], ["GUTO: Cido?", 1.8]])
	_chega_caminhao()
	await conversa([["VOZ: Desce pela escada de serviço. Eles entraram agora.", 1.5], ["GUTO: Cido.", 1.0], ["VOZ: Vai, Guto! Depois eu te...", 0.5]])
	Som.tocar("porta", -4.0, 0.6)
	await get_tree().create_timer(1.6, false).timeout
	if jogador.estado == Jogador.Estado.MORTO:
		return
	marco = 3
	_roteiro_da_volta()
	_fugir()
	conversa([["A voz tinha ficado mais rouca.\nO resto era dele.", 3.2]])

## O caminhao encosta entre a janela e o orelhao. Quando sai, so tem o fone balancando
func _chega_caminhao() -> void:
	_caminhao.visible = true
	_caminhao.position.x = -30.0
	Som.tocar("trovao", -16.0, 0.6)
	var t := create_tween()
	t.tween_property(_caminhao, "position:x", -12.4, 3.0).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	t.tween_interval(1.8)
	t.tween_callback(func() -> void:
		if is_instance_valid(_homem):
			_homem.queue_free()
		_fone.visible = true)
	t.tween_property(_caminhao, "position:x", 40.0, 6.0).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	t.tween_callback(func() -> void: _caminhao.visible = false)

func _fugir() -> void:
	_tarefa("Sair vivo")
	for k in ["servico3", "servico2", "21", "23", "28a", "28b"]:
		(_portas[k] as Porta).trancada = false
	_abrir_grade(_subida, true)
	_porta_rua.position.y = 0.0
	_porta_rua.visible = true
	if is_instance_valid(_olimpio):
		_olimpio.queue_free()
	# o elevador desce vazio e volta cheio
	var g: Array = _grades["34"]
	_abrir_grade(g, false)
	_cab.position.y = Y3 - 4.0
	depois(5.0, func() -> void:
		_motor.play()
		var t := create_tween()
		t.tween_property(_cab, "position:y", Y3, 3.4)
		t.tween_callback(func() -> void:
			_motor.stop()
			_som("hot_parada", _cab.position + Vector3.UP * 2, 0.0)
			_abrir_grade(g, true)
			_etapa = "fuga"
			for i in 3:
				por_capanga(Vector3(3.0 + i * 0.6, Y3, -12.4 - 0.4 * (i % 2)), 0.0, [9, 12, 10][i], false, ["pistola", "metralha", "spas"][i]).acordar(0.4 + i * 0.5)))

# ------------------------------------------------------------------ rua

func _montar_rua() -> void:
	chuva(Vector3(1.5, 0, 7.6), Vector3(26, 0, 7.2), 3900)
	chuva(Vector3(-11, 7.4, 6.0), Vector3(12, 0, 5.4), 1100)
	_chuva_no_32()
	var o: Array = _mapa["orelhao"]
	_fone = Node3D.new()
	_fone.position = Vector3(o[0] - 0.16, 1.36, o[1] + 0.05)
	add_child(_fone)
	Cenario.por_peca(_fone, "fone", Transform3D.IDENTITY, "hotel_pecas")
	_fone.visible = marco >= 3
	_caminhao = Node3D.new()
	_caminhao.position = Vector3(-30, 0, 10.6)
	_caminhao.rotation.y = PI
	add_child(_caminhao)
	Cenario.por_peca(_caminhao, "caminhao", Transform3D.IDENTITY, "hotel_pecas")
	_caminhao.visible = false

## Goteira de verdade: a chuva entra pelo buraco do forro do 32
func _chuva_no_32() -> void:
	chuva(Vector3(9.9, Y3 - 4.5, -3.6), Vector3(0.9, 0, 0.7), 260)
	var gotas := get_child(get_child_count() - 2) as GPUParticles3D
	var pingo := get_child(get_child_count() - 1) as GPUParticles3D
	gotas.lifetime = 0.25
	pingo.position.y = Y3 + 0.12

# ------------------------------------------------------------------ gente parada

func _gente() -> void:
	var j := Travado.Jeito
	travado(Vector3(-20.6, 0, 1.0), 20, 1, j.EM_PE, "trava1")
	travado(Vector3(0.4, 0, 13.55), 180, 2, j.SENTADO, "trava2")
	travado(Vector3(-4.6, 0, 1.0), 0, 3, j.SENTADO, "trava1")
	travado(Vector3(1.5, Y1, -8.36), 0, 2, j.EM_PE, "trava2")
	travado(Vector3(4.9, Y1, -8.7), 205, 1, j.EM_PE, "trava1")
	travado(Vector3(7.7, Y1, -10.92), 0, 5, j.SENTADO)
	travado(Vector3(-0.6, Y1, -10.4), 80, 0, j.EM_PE)
	travado(Vector3(-0.85, Y1, -13.82), 72, 4, j.SENTADO, "trava1")
	travado(Vector3(-0.15, Y1, -13.9), 70, 0, j.SENTADO, "trava2")
	# o vendedor do 27
	if marco < 3:
		var v := travado(Vector3(0.75, Y2, -12.9), 0, 3, j.NORMAL, "capanga8")
		v.vida = 1e9
		gatilho(Vector3(0.66, Y2 + 1, -11.4), Vector3(1.4, 2.4, 1.2), func() -> void:
			conversa([["VENDEDOR: Eu falei pro seu Olímpio. Sexta eu acerto.", 2.0], ["GUTO: Errei a porta, moço.", 1.4], ["VENDEDOR: Se perguntarem, eu tô viajando.", 2.0]]))
	travado(Vector3(-13.6, Y2, -8.3), 150, 0, j.EM_PE, "trava2")
	travado(Vector3(-3.2, YS, -10.7), 0, 1, j.SENTADO, "trava1")
	travado(Vector3(18.0, YS, -13.5), -80, 2, j.CAIDO, "trava2")

# ------------------------------------------------------------------ o que acontece, em ordem de caminho

func _tarefa(t: String) -> void:
	tela.onda(t)

func _turma(nome: String, lista: Array) -> void:
	_etapa = nome
	for c: Array in lista:
		por_capanga(c[0], deg_to_rad(c[1]), c[2], false, c[3] if c.size() > 3 else "")

func abertura() -> void:
	_tarefa(["Descobrir o quarto do Finado", "Descobrir o quarto do Finado", "Achar o quarto 34", "Sair vivo", "Atravessar o segundo andar", "Sair vivo", "Atravessar a piscina", "Sair pela garagem"][mini(marco, 7)])
	if marco == 0:
		tela.narrar("Hotel Beira-Mar, a novecentos quilômetros do mar.\nO dono era de Santos.", 4.2)
	elif marco == 3:
		_fugir()
	elif marco == 5:
		_na_portaria()
	elif marco == 6:
		_preparar_piscina()

func _roteiro() -> void:
	gatilho(Vector3(4.5, 1, 7.0), Vector3(17.0, 3, 6.0), func() -> void:
		if marco == 0:
			tela.narrar("Uma janela acesa só, no terceiro andar.\nIa dar cinco da manhã.", 3.4))
	gatilho(Vector3(0, 1, -1.2), Vector3(3.4, 3, 1.6), func() -> void: _tarefa("Falar com o porteiro"), 1)
	gatilho(Vector3(13.5, 1, -16.4), Vector3(8, 3, 3.0), func() -> void:
		if marco < 3:
			tela.narrar("A cozinha cheirava a gás.\nAs comandas de domingo ainda estavam pregadas.", 2.8))
	# terceiro andar
	gatilho(Vector3(-10.9, Y3 + 1, -6.6), Vector3(2.4, 2.6, 1.6), func() -> void:
		if marco < 3:
			_entrou_no_34())
	_ficha["portao"] = usavel(Vector3(-13.2, 0.4, -0.1), "Levantar o portão", _levantar_portao, 3.0)
	gatilho(Vector3(-13.4, 1, 11.9), Vector3(7.0, 3, 4.2), func() -> void:
		if marco >= 3:
			_fim_da_fase())
	if marco >= 3:
		_roteiro_da_volta()
	usavel(Vector3(3.2, YS + 1.2, -4.9), "Ler a placa", func() -> void: tela.ler("AVISO", "Piscina em manutenção.\nProibido o uso.\n\nA Gerência, março de 1979"), 1.4, true)

## Tudo que so existe depois do telefone
func _roteiro_da_volta() -> void:
	gatilho(Vector3(16.8, 10.4, -15.7), Vector3(4, 4.4, 4.4), func() -> void:
		tela.narrar("Seis anos pondo flor\npra um homem que pedia café pra dois.", 3.4))
	# segundo andar: descer contra quem sobe
	gatilho(Vector3(16.9, Y2 + 1, -9.8), Vector3(3.6, 2.6, 3.0), _no_segundo, 4)
	if marco == 4:
		depois.call_deferred(0.2, _no_segundo)
	gatilho(Vector3(10.2, Y2 + 1, -5.0), Vector3(4.6, 2.6, 4.0), func() -> void:
		conversa([["HÓSPEDE: Tem gente querendo dormir, porra!", 2.0], ["HÓSPEDE: Sai de perto da porta, Neusa. Deita no chão!", 2.0]]))
	gatilho(Vector3(-2.4, Y2 + 1, -9.5), Vector3(4.4, 2.6, 3.4), func() -> void:
		_etapa = "escada"
		_preparar_portaria()
		chegando([Vector3(-5.7, Y1, -9.5), Vector3(-2.6, Y1, -9.3), Vector3(-7.4, Y1, -9.6)], 4, [9, 10, 11, 5]))
	# portaria na volta
	gatilho(Vector3(-5.75, 1, -10.2), Vector3(3.0, 2.6, 2.6), func() -> void:
		_na_portaria()
		marco = 5)
	# subsolo
	gatilho(Vector3(-5.75, YS + 1, -10.6), Vector3(3.2, 2.6, 2.4), func() -> void: _tarefa("Atravessar a piscina"), 6)
	gatilho(Vector3(0.0, YS + 1, -5.6), Vector3(2.0, 2.6, 6.6), _na_piscina)
	gatilho(Vector3(8.5, YS - 1.6, -13.7), Vector3(9.6, 3.0, 12.6), func() -> void:
		tela.narrar("Uma piscina no subsolo, vazia.\nQuem estava na borda me via inteiro.", 3.0))
	gatilho(Vector3(-9.3, YS + 1, -22.2), Vector3(2.4, 2.6, 2.6), func() -> void: _tarefa("Sair pela garagem"), 7)

func _no_segundo() -> void:
	_tarefa("Atravessar o segundo andar")
	_turma("segundo", [
		[Vector3(14.4, Y2, -3.0), 60, 9, "pistola"], [Vector3(11.4, Y2, -2.4), 90, 6, "revolver"], [Vector3(7.4, Y2, -5.6), 80, 3, "pistola"],
		[Vector3(11.8, Y2, -14.6), 40, 11, "machete"], [Vector3(7.4, Y2, -10.2), 90, 5, "pistola"], [Vector3(2.8, Y2, -4.0), 60, 12, "metralha"], [Vector3(-1.2, Y2, -8.8), 90, 3, "pistola"]])

## Quem ficou perdido nos andares de cima nao conta mais: a turma daqui tem que poder acabar
func _largar_atrasados(altura: float) -> void:
	for c: Capanga in get_tree().get_nodes_in_group("capangas"):
		if c.global_position.y > altura:
			c.remove_from_group("capangas")
			_vivos -= 1
			c.queue_free()

# As escadas dão vista para o próximo andar antes de chegar ao patamar.
var _esperando: Dictionary = {}

func _esperar_em(sala: String, lista: Array) -> void:
	if _esperando.has(sala):
		return
	var turma: Array[Capanga] = []
	for c: Array in lista:
		var guarda := por_capanga(c[0], deg_to_rad(c[1]), c[2], false, c[3])
		guarda.aguarda_entrada = true
		turma.append(guarda)
	_esperando[sala] = turma

func _entrar_em(sala: String) -> void:
	_etapa = sala
	for guarda: Capanga in _esperando[sala]:
		if is_instance_valid(guarda):
			guarda.aguarda_entrada = false
	_esperando.erase(sala)

func _preparar_portaria() -> void:
	_esperar_em("portaria", [
		[Vector3(1.6, 0, -3.6), 250, 10, "metralha"], [Vector3(6.6, 0, -6.6), 260, 3, "pistola"], [Vector3(-2.6, 0, -1.9), 200, 8, "revolver"],
		[Vector3(11.6, 0, -4.0), 270, 6, "pistola"], [Vector3(15.6, 0, -11.8), 280, 12, "spas"]])

func _preparar_piscina() -> void:
	_esperar_em("piscina", [
		[Vector3(2.4, YS, -16.2), 20, 3, "pistola"], [Vector3(16.6, YS, -12.8), -50, 5, "metralha"], [Vector3(8.4, YS, -22.1), 0, 6, "metralha"],
		[Vector3(10.4, YD, -17.8), 330, 4, "pistola"], [Vector3(17.6, YS, -5.4), -90, 8, "revolver"]])

const YD := -7.8

func _na_portaria() -> void:
	if not _uma_vez("portaria"):
		return
	_largar_atrasados(2.8)
	_tarefa("Sair vivo")
	_porta_rua.position.y = 0.0
	_porta_rua.visible = true
	tela.narrar("Tinham baixado a porta de aço.\nEu ia ter que achar outra saída.", 2.6)
	_preparar_portaria()
	_entrar_em("portaria")
	get_tree().call_group("capangas", "acordar", 0.3)
	depois(2.4, _quebrar_vitrine)

func _na_piscina() -> void:
	if marco >= 7:
		return
	_largar_atrasados(-3.0)
	_preparar_piscina()
	_entrar_em("piscina")

func onda_limpa() -> void:
	match _etapa:
		"elevador":
			_tarefa("Achar o quarto 34")
		"portaria":
			conversa([["OLÍMPIO: Acabou, moço?", 1.3], ["GUTO: Por onde sai?", 1.2], ["OLÍMPIO: Essa da frente não levanta mais hoje.\nPela piscina o senhor cai na garagem.", 2.6]], func() -> void:
				_tarefa("Descer pela piscina"))
			depois(3.0, func() -> void:
				_abrir_grade(_descida, true)
				_desceu = true
				_preparar_piscina()
				_som("hot_grade", Vector3(-2.65, 1, -11.2), 0.0))
		"piscina":
			_etapa = "piscina2"
			tela.narrar("Vinha mais gente pela escada.", 2.2)
			depois(2.2, func() -> void:
				_etapa = "piscina2"
				(_portas["maquinas"] as Porta).trancada = false
				chegando([Vector3(-3.2, YS, -22.6), Vector3(-4.6, YS, -5.6), Vector3(-3.8, YS, -23.4)], 4, [9, 10, 11, 12])
				por_capanga(Vector3(-3.4, YS, -6.4), PI * 0.5, 13, false, "spas").acordar(1.6))
		"piscina2":
			tela.narrar("Parou.\nDava pra ouvir a chuva lá na garagem.", 3.4)
			_tarefa("Sair pela garagem")

func _levantar_portao() -> void:
	Som.em("portao", _portao.position + Vector3.UP * 1.5, 2.0)
	_tarefa("O orelhão")
	var t := create_tween()
	t.tween_property(_portao, "position:y", 3.15, 2.2).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)

func _fim_da_fase() -> void:
	jogador.ativo = false
	tela.onda("")
	await get_tree().create_timer(2.8, false, false, true).timeout
	ir_para_fase("quadrinho:frigorifico")

# ------------------------------------------------------------------ relogio da fase

func _physics_process(d: float) -> void:
	if _cab:
		_mexer_elevador(d)
		if _ficha.has("painel"):
			# la dentro vale de qualquer canto e olhando pra qualquer lado
			_ficha["painel"]["pos"] = jogador.global_position + Vector3.UP * 1.2 if jogador and _na_cabine() else _cab.position + Vector3(-0.3, 1.2, 0)
			_ficha["painel"]["texto"] = "Descer pra portaria" if _andar_da_cabine() != "P" else "Subir pro " + _chave if _chave != "" else "Apertar o botão"
			if _indo:
				_ficha["painel"]["ligado"] = false
			elif marco < 2:
				_ficha["painel"]["ligado"] = true
	super(d)
	if _espera_toque > 0.0 and jogador.ativo:
		_espera_toque -= d
		if _espera_toque <= 0.0:
			_comecar_a_tocar()
	if _tocando:
		_toque -= d
		if _toque <= 0.0:
			_toque = 3.1
			_som("hot_telefone", _gancho.position, 1.0)

func _process(delta: float) -> void:
	super(delta)
	_ver_andares()
	if _fone and _fone.visible:
		_fone.rotation = Vector3(sin(_relogio * 2.1) * 0.22, 0, cos(_relogio * 1.6) * 0.13)
	_gota -= delta
	if _gota <= 0.0 and jogador:
		_gota = randf_range(0.5, 1.6)
		if jogador.global_position.y > 10.5:
			_som("hot_gota", [Vector3(-6.4, Y3, -8.4), Vector3(0.9, Y3, -10.7), Vector3(12.9, Y3, -8.4), Vector3(-2.6, Y3, -10.5), Vector3(7.4, Y3, -4.6)].pick_random(), -8.0)
		elif jogador.global_position.y < -3.0:
			_som("hot_gota", Vector3(randf_range(3, 16), YS, randf_range(-21, -5)), -6.0)
