extends Fase
## Fase 2: a Estacao Ferroviaria, na Praca do Trabalhador. Praca, saguao, chefia, trem, plataforma e armazem.

const VOLTA := [
	[Vector3(4.6, 0.05, 11.2), 0.42],         # comeco, na praca
	[Vector3(0.0, 0.05, 2.0), 0.0],           # porta do saguao
	[Vector3(-8.4, 0.05, -8.5), 1.2],         # chefia
	[Vector3(-12.2, 0.05, -13.0), 0.3],       # plataforma, antes do trem
	[Vector3(3.2, 0.05, -15.6), -1.57],       # saiu do trem
	[Vector3(21.7, 0.05, -12.6), 3.14],       # portao do armazem
]
const VERDE := "porta_verde"

var _portao: Node3D
var _corpo_portao: StaticBody3D
var _etapa := ""

func nascimento() -> Array:
	return VOLTA[mini(marco, VOLTA.size() - 1)]

func area_de_andar() -> AABB:
	return AABB(Vector3(-16, -0.5, -20.2), Vector3(47.5, 6.0, 33.5))

func aviso_de_espera() -> String:
	return "O próximo trem não vem..."

func montar() -> void:
	raio_de_andar = 0.3
	clima(3.2, 0.45, 0.22)
	carregar("estacao")
	_pisos()
	_portas()
	_gente()
	_roteiro()
	chuva(Vector3(-0.5, 0, 7.4), Vector3(15, 0, 6.6), 3000)
	chuva(Vector3(8, -1.0, -25.5), Vector3(24, 0, 4.6), 1500)
	sonda(Vector3(0, 2.4, -5.5), Vector3(14.2, 6.8, 11.2), true)
	sonda(Vector3(8.2, 1.8, -14.2), Vector3(45.4, 4.4, 6.2), true)
	sonda(Vector3(22.4, 2.4, -4), Vector3(17.2, 8.0, 14.2), true)
	sonda(Vector3(-10.6, 1.8, -5.5), Vector3(7, 4, 11.2), true)
	sonda(Vector3(0, 3.0, 8.6), Vector3(31, 9, 16), false)

func _pisos() -> void:
	var lad := Obra.chao("ladrilho", 1.15, Color(0.78, 0.76, 0.72), 0.0, 0.75)
	var taco := Obra.chao("taco", 1.7, Color(0.7, 0.66, 0.62), 0.0, 0.5)
	var cim := Obra.chao("concreto", 2.6, Color("8b8882"), 0.12, 0.55, 0.8)
	piso(-7.3, 7.3, -11.3, 0.4, lad)
	piso(-14.3, -7.3, -11.3, 0.4, taco)
	piso(7.3, 13.8, -8.3, 0.4, lad)
	piso(-14.6, 31.2, -17.02, -11.3, cim)
	piso(13.8, 31.2, -11.3, 3.4, cim)
	piso(-16, 14.8, 0.4, 10.3, Obra.chao("concreto", 1.9, Color("6f6e6d"), 0.8, 0.85, 1.0))
	piso(-16, 15, 10.3, 17.2, Obra.chao("asfalto_ruim", 4.2, Color(0.95, 0.96, 1.0), 1.0, 0.95, 1.0))
	# o carro de passageiro ja tem o assoalho desenhado
	solido(Vector3(19, 0.4, 3.0), Vector3(-4.8, -0.2, -18.5))
	solido(Vector3(11, 0.4, 3.0), Vector3(11, -0.2, -18.5))
	# ninguem desce pro asfalto alem do onibus
	solido(Vector3(31, 5, 0.3), Vector3(-0.5, 2.5, 12.55)).collision_layer = 1 << 7

func _portas() -> void:
	porta(Vector3(-7.15, 0, -7.94), 90, false)                       # saguao > chefia
	porta(Vector3(-10.16, 0, -5.15), 0, false, "porta_clara")         # chefia > bilheteria
	porta(Vector3(-12.86, 0, -11.15), 0, marco < 2, VERDE)           # chefia > plataforma
	_corpo_portao = StaticBody3D.new()
	_corpo_portao.position = Vector3(21.75, 0, -11.38)
	add_child(_corpo_portao)
	Obra.colisor(_corpo_portao, Vector3(3.3, 3.6, 0.1), Vector3(0, 1.8, 0))
	Cenario.por_peca(_corpo_portao, "portao", Transform3D.IDENTITY, "estacao_pecas")
	if marco >= 5:
		_corpo_portao.position.x = 25.1

func _abrir_portao() -> void:
	Som.em("portao", _corpo_portao.position + Vector3.UP * 1.5, 2.0)
	var t := create_tween()
	t.tween_property(_corpo_portao, "position:x", 25.1, 1.3).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)

## Os travados e o Professor
func _gente() -> void:
	var j := Travado.Jeito
	travado(Vector3(1.9, 0, 6.6), 200, 1, j.EM_PE, "trava1")
	travado(Vector3(-6.3, 0, 7.6), 60, 2, j.EM_PE, "trava2")
	travado(Vector3(9.4, 0, 1.0), 0, 0, j.SENTADO)
	travado(Vector3(-9.7, 0, 2.2), 130, 5, j.CAIDO)
	travado(Vector3(-6.62, 0, -9.5), 90, 3, j.SENTADO, "trava1")
	travado(Vector3(4.6, 0, -2.6), 215, 0, j.EM_PE, "trava2")
	travado(Vector3(-4.6, 0.12, -1.0), 88, 1, j.CAIDO, "trava1")
	travado(Vector3(9.0, 0, -7.6), 0, 4, j.SENTADO, "trava2")
	travado(Vector3(12.1, 0, -1.9), 250, 2, j.EM_PE, "trava1")
	travado(Vector3(9.4, 0, -3.8), 90, 5, j.SENTADO, "professor",
		"O Professor tinha a resposta na ponta da língua.\nA lição acabou antes.")
	travado(Vector3(-13.9, 0, -14.6), 90, 1, j.SENTADO, "trava2")
	travado(Vector3(10.0, 0, -11.75), 180, 2, j.SENTADO)

func abertura() -> void:
	if marco == 0:
		_tarefa("Entrar na Estação")
		tela.narrar("A Estação Ferroviária de Goiânia é de 1950.\nO trem parou de vir faz tempo. Esqueceram de avisar os passageiros.", 4.0)
	else:
		_tarefa(["", "Achar um jeito de chegar no armazém", "Sair pela plataforma", "Atravessar o vagão", "Chegar no armazém 2", "Armazém 2"][marco])

func _tarefa(t: String) -> void:
	tela.onda(t)

func nova_onda() -> void:
	pass       # aqui ninguem chega em onda: cada comodo tem os seus

func camera_do_menu() -> Array:
	return [Vector3(3.4, 0.9, 10.6), Vector3(-0.6, 5.4, 0), 58.0]

# ------------------------------------------------------------------ o que acontece, em ordem de caminho

func _turma(nome: String, lista: Array) -> void:
	_etapa = nome
	for c: Array in lista:
		por_capanga(c[0], deg_to_rad(c[1]), c[2])

func _roteiro() -> void:
	gatilho(Vector3(1.9, 1, 6.4), Vector3(4.4, 3, 4.4), func() -> void:
		if marco == 0:
			tela.narrar("Caroço. Pedra amarela, preço de pingado.\nO sujeito trava onde estiver, e o corpo fica esperando ele voltar.", 3.6))
	gatilho(Vector3(0, 1, 1.4), Vector3(6, 3, 1.8), func() -> void:
		_tarefa("Achar um jeito de chegar no armazém")
		tela.narrar("O canhoto dizia armazém 2. Do outro lado da plataforma.\nPor dentro, a Estação ainda era bonita.", 3.0)
		_turma("saguao", [
			[Vector3(-1.2, 0, -7.4), 150, 3], [Vector3(1.6, 0, -8.8), -120, 5], [Vector3(5.4, 0, -4.4), -60, 6],
			[Vector3(-4.0, 3.6, -9.6), 10, 7], [Vector3(4.2, 3.6, -9.9), -15, 8]]), 1)
	gatilho(Vector3(-9.0, 1, -8.6), Vector3(2.6, 3, 4.0), func() -> void:
		_tarefa("Sair pela plataforma")
		_turma("chefia", [[Vector3(-12.6, 0, -7.6), 80, 3], [Vector3(-11.4, 0, -2.9), 20, 8], [Vector3(-9.4, 0, -1.2), 160, 4]]), 2)
	gatilho(Vector3(-12.3, 1, -12.6), Vector3(3.4, 3, 2.2), func() -> void:
		_tarefa("Atravessar o vagão")
		tela.narrar("Fecharam a plataforma com caixote. Restava o trem.\nSegunda classe. Passei a vida nela, só nunca entrei atirando.", 3.4)
		_turma("trem", [[Vector3(-8.0, 0, -18.5), -90, 7], [Vector3(-3.0, 0, -18.4), -90, 5], [Vector3(1.4, 0, -18.6), -90, 3]]), 3)
	gatilho(Vector3(2.8, 1, -16.0), Vector3(2.6, 3, 1.8), func() -> void:
		_tarefa("Chegar no armazém 2")
		_turma("plataforma", [
			[Vector3(9.8, 0, -13.2), -90, 3], [Vector3(14.2, 0, -15.8), -80, 5], [Vector3(16.4, 0, -12.4), -100, 8],
			[Vector3(21.8, 0, -14.4), -90, 4], [Vector3(25.6, 0, -13.0), -90, 3]]), 4)
	gatilho(Vector3(21.75, 1, -13.0), Vector3(4.6, 3, 2.4), _chegar_no_armazem, 5)
	if marco >= 5:
		depois.call_deferred(0.1, _dentro_do_armazem)
	# conversa opcional com o Professor
	var falas := [
		["PROFESSOR: Moço. O das sete e quinze já passou?", 2.6],
		["GUTO: Já.", 1.4],
		["PROFESSOR: Eu dava aula de História no Liceu.\nAgora eu espero ela passar.", 3.6],
		["PROFESSOR: As geladeiras saem do armazém 2, de madrugada.\nTudo lacrado, direitinho. Gente séria.", 4.0],
		["GUTO: Lacre de quê?", 1.6],
		["PROFESSOR: De chumbo, uai.", 3.0]]
	gatilho(Vector3(9.9, 1, -3.6), Vector3(3.4, 3, 3.2), func() -> void:
		for f: Array in falas:
			if not is_inside_tree() or jogador.estado == Jogador.Estado.MORTO:
				return
			tela.narrar(f[0], f[1])
			await get_tree().create_timer(f[1] + (f[0] as String).length() * 0.035 + 0.5, false, false, true).timeout)
	cafezinho(Vector3(-9.75, 0.8, -7.35))
	cafezinho(Vector3(12.3, 0.02, -7.4))
	cafezinho(Vector3(-13.2, 0.47, -7.1))

func onda_limpa() -> void:
	match _etapa:
		"saguao":
			tela.narrar("As portas da plataforma estavam na corrente.\nSobrava a sala do chefe, à esquerda.", 3.0)
		"chefia":
			tela.narrar("O caderno do chefe parou em 88. O do Caroço estava em dia.\nMesma letra redonda. Quem assinava embaixo era um tal de Finado.", 4.2)
			for p: Node in get_children():
				if p is Porta:
					(p as Porta).trancada = false
		"trem":
			tela.narrar("O trem não andou um metro.\nMesmo assim, teve gente que desceu.", 3.0)
		"plataforma":
			tela.narrar("Armazém 2. Portão azul.", 2.2)
		"armazem":
			_segunda_leva()
		"final":
			_fim_da_fase()

func _chegar_no_armazem() -> void:
	_abrir_portao()
	_dentro_do_armazem()

func _dentro_do_armazem() -> void:
	_tarefa("Armazém 2")
	_turma("armazem", [
		[Vector3(23.6, 0, -2.4), 180, 6], [Vector3(18.6, 0, -2.6), 170, 5], [Vector3(27.6, 0, -5.6), 190, 3],
		[Vector3(20.8, 0, 0.6), 180, 4]])

func _segunda_leva() -> void:
	tela.narrar("Um caminhão parou lá fora.\nNinguém desliga o motor quando a visita é curta.", 2.6)
	_etapa = "final"
	depois(3.2, func() -> void:
		_etapa = "final"
		chegando([Vector3(21.75, 0, -13.6), Vector3(24.6, 0, -14.8), Vector3(18.8, 0, -14.6)], 6, [3, 5, 4, 6, 7, 8]))

func _fim_da_fase() -> void:
	_tarefa("Abrir o freezer")
	gatilho(Vector3(22.7, 1, 1.2), Vector3(2.8, 3, 1.8), func() -> void:
		jogador.ativo = false
		tela.narrar("Debaixo do gelo tinha Caroço pra travar o Centro inteiro.\nCada saco com um lacre de chumbo. Dos meus.", 5.0)
		await get_tree().create_timer(8.6, false, false, true).timeout
		ir_para_fase("quadrinho:finado"))
