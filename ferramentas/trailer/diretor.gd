extends SceneTree
## Filma uma tomada do trailer com o jogo de verdade rodando. TOMADA=<nome>, sempre com --write-movie e --fixed-fps 60.
## O tempo de cada tomada e em segundos de filme. Quem mira e quem anda e este arquivo, pelas mesmas teclas do jogador.
# sem tipo do jogo aqui: este arquivo compila antes dos autoloads
var c
var j
var T: Dictionary
var nome := OS.get_environment("TOMADA")
var q := 0
var t := 0.0
var alvos: Array = []
var pressa := 0.16
var dura := 3.0
var livre := false                     ## camera de fora, mandada pela tomada
var atira_de := INF
var atira_ate := INF
var feito := {}
const FASE_DA := {"rua": "boteco", "doutor": "boteco", "rosto": "boteco", "retrato": "boteco", "rosto_c": "praca", "janela": "boteco", "balcao": "boteco", "estacao": "estacao", "plataforma": "estacao", "hotel": "hotel", "corredor": "hotel", "voo": "hotel", "sangue": "frigorifico",
	"frio": "frigorifico", "camara": "frigorifico", "praca": "praca", "celine": "praca", "secretaria": "secretaria", "mesas": "secretaria", "galeria": "galeria", "tunel": "galeria", "facao": "hotel"}
const CENARIOS := ["rua", "estacao", "hotel", "frio", "praca", "secretaria", "galeria"]

func _initialize() -> void:
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	root.content_scale_aspect = Window.CONTENT_SCALE_ASPECT_KEEP
	root.content_scale_size = Vector2i(1920, 1080)
	seed(int(OS.get_environment("SEMENTE")) if OS.has_environment("SEMENTE") else 7)
	var F = load("res://scripts/fase.gd")
	F.pular_menu = true
	F.marco = {"janela": 4}.get(nome, 0)
	change_scene_to_file("res://cenas/%s.tscn" % FASE_DA[nome])

func inimigo(p: Vector3, olha: Vector3, tipo: int, arma := "pistola", vida := 30.0, acorda := 0.4) -> Node3D:
	j.filmando = true
	var k = c.por_capanga(p, atan2(olha.x - p.x, olha.z - p.z), tipo, false, arma, vida)
	j.filmando = livre
	k.vida = vida
	k.teimoso = false
	if acorda >= 0.0:
		k.acordar(acorda)
	alvos.append(k)
	return k

func por(p: Vector3, olha: Vector3, arma: String, dupla := false) -> void:
	j.global_position = p
	j.reset_physics_interpolation()
	var d := (olha - p - Vector3.UP * 1.3).normalized()
	j.guinada = atan2(-d.x, -d.z)
	j.inclinacao = asin(d.y) * 0.5
	for a: String in [arma] + ([] if arma == "" else ["doze" if arma != "doze" else "ak"]):
		if a != "":
			j.armas[a] = {"balas": T[a]["pente"], "reserva": 300, "tem": 2}
	j.na_mao = arma
	j.dupla = dupla
	j.boneco.empunhar(arma, dupla)
	j.arrumar_costas()

func uma_vez(chave: String, quando: float, faz: Callable) -> void:
	if t >= quando and not feito.has(chave):
		feito[chave] = true
		faz.call()

func tecla(a: String, de: float, ate: float) -> void:
	if t >= de and t < ate:
		if not Input.is_action_pressed(a):
			Input.action_press(a)
	elif Input.is_action_pressed(a):
		Input.action_release(a)

func camera(de: Vector3, pra: Vector3, lente: float) -> void:
	livre = true
	j.filmando = true
	j.camera.global_transform = Transform3D(Basis.looking_at(pra - de), de)
	j.camera.fov = lente

func vivo():
	for k: Variant in alvos:
		if is_instance_valid(k) and k.estado != 4:
			return k
	return null

func mirar() -> void:
	var k = vivo()
	if k == null:
		tecla("atirar", 9, 9)
		return
	var p: Vector3 = k.boneco.posicao("Chest") + Vector3.UP * (0.30 if j.na_mao in ["doze", "spas"] else 0.05)
	var olho: Vector3 = j.global_position + Vector3.UP * 1.5
	var d: Vector3 = (p - (j.camera.global_position if not livre else olho)).normalized()
	var gx := atan2(-d.x, -d.z)
	j.guinada = lerp_angle(j.guinada, gx, pressa)
	j.inclinacao = lerpf(j.inclinacao, asin(d.y), pressa)
	var certo := absf(angle_difference(j.guinada, gx)) < 0.05
	var auto: bool = T.get(j.na_mao, {}).get("cadencia", 1.0) < 0.15
	if t >= atira_de and t < atira_ate and certo and (auto or q % 14 < 5):
		Input.action_press("atirar")
	else:
		Input.action_release("atirar")

func _process(_d: float) -> bool:
	if current_scene == null or current_scene.get("jogador") == null:
		return false
	c = current_scene
	j = c.jogador
	if T.is_empty():
		T = load("res://scripts/armas.gd").T
	if not j.ativo:
		return false
	q += 1
	j.vida = 100.0
	j._batida = 9.0
	if q == 1:
		var aj := root.get_node("Ajustes")
		aj.pacote(2)
		aj.escala_3d = 1.5
		aj.volume_trilha = 0.0
		aj.mostrar_fps = false
		aj.dificuldade = 0
		root.get_node("Grafico").aplicar()
		c._gatilhos.clear()
	for n: String in ["_painel", "_frase", "_fala", "_bonus", "_fps"]:
		if c.tela.get(n):
			c.tela.get(n).modulate.a = 0.0
	c.tela._fundo.hide()
	if q < 100:
		c._falando += 1
		return false
	if q == 100:
		if nome != "janela":
			for k: Node in get_nodes_in_group("capangas"):
				k.sumir()
		_montar()
		print("COMECA %d" % Engine.get_process_frames())
	t = (q - 100) / 60.0
	_tomada()
	if t >= dura:
		print("TERMINA %d" % Engine.get_process_frames())
		quit()
		return true
	return false

var gente: Array = []
func _montar() -> void:
	match nome:
		"rua": dura = 5.0
		"doutor":
			dura = 4.5
			gente = c.doutor(Vector3(-30.4, 0.0, 11.4), 78.0, true)
			c.luz(Vector3(-28.9, 1.9, 12.6), Color("d8dfe8"), 1.1, 3.2, false).light_cull_mask = c.SO_GENTE
		"retrato":
			dura = 3.5
			por(Vector3(9.0, 0.05, 15.0), Vector3(9, 1.4, 30), "")
			gente = c.doutor(Vector3(2.9, 0.05, 11.6), -72.0)
			gente[1].queue_free()
			var x: Node3D = load("res://scripts/boneco.gd").new()
			c.add_child(x)
			x.montar("cido", c, 0)
			x.empunhar("")
			x.position = Vector3(3.3, 0.05, 12.5)
			x.rotation_degrees.y = -72.0
			x.gesto("espera1", 0.02)
			gente[1] = x
			c.luz(Vector3(1.9, 1.95, 12.9), Color("ffd9a8"), 0.9, 2.8, false).light_cull_mask = c.SO_GENTE
		"rosto_c":
			dura = 3.5
			por(Vector3(10.0, 0.05, 60.0), Vector3(6, 1.4, 46), "")
			c.luz(Vector3(9.0, 2.0, 58.8), Color("ffd9a8"), 0.9, 2.6, false).light_cull_mask = c.SO_GENTE
		"rosto":
			dura = 3.5
			por(Vector3(2.9, 0.05, 11.6), Vector3(-9, 1.4, 15), "")
			c.luz(Vector3(1.9, 1.95, 12.9), Color("ffd9a8"), 0.9, 2.6, false).light_cull_mask = c.SO_GENTE
		"janela":
			dura = 4.2
			por(Vector3(-9.75, 3.45, 4.7), Vector3(-9.75, 3.6, 12.0), "pistola", true)
			inimigo(Vector3(-11.2, 0.05, 13.4), j.global_position, 9)
			inimigo(Vector3(-8.2, 0.05, 14.2), j.global_position, 10, "revolver")
			inimigo(Vector3(-13.6, 0.05, 11.6), j.global_position, 11)
			atira_de = 1.0
			pressa = 0.22
		"balcao":
			dura = 3.4
			por(Vector3(-2.8, 0.05, 0.4), Vector3(3.0, 1.3, -0.8), "doze")
			inimigo(Vector3(1.6, 0.05, -0.4), j.global_position, 9, "pistola", 40, 0.1)
			inimigo(Vector3(3.2, 0.05, -1.8), j.global_position, 12, "revolver", 40, 0.2)
			atira_de = 0.35
		"plataforma":
			dura = 4.0
			por(Vector3(-2.0, 0.05, -19.4), Vector3(8, 1.3, -19), "ak")
			inimigo(Vector3(7.0, 0.05, -18.6), j.global_position, 9)
			inimigo(Vector3(9.0, 0.05, -20.2), j.global_position, 12, "revolver")
			inimigo(Vector3(10.6, 0.05, -18.9), j.global_position, 11)
			atira_de = 0.7
		"corredor":
			dura = 4.2
			por(Vector3(-7.6, 11.55, -9.5), Vector3(4, 12.8, -9.5), "pistola", true)
			inimigo(Vector3(1.6, 11.55, -10.1), j.global_position, 9)
			inimigo(Vector3(3.4, 11.55, -8.9), j.global_position, 11, "revolver")
			atira_de = 0.75
		"voo":
			dura = 3.2
			por(Vector3(-7.6, 11.55, -9.4), Vector3(4, 12.8, -9.4), "pistola", true)
			inimigo(Vector3(2.4, 11.55, -10.2), j.global_position, 9)
			inimigo(Vector3(3.4, 11.55, -8.8), j.global_position, 11, "revolver")
			c.luz(Vector3(-2.6, 13.2, -9.4), Color("ffd9a8"), 1.3, 5.0, false)
			atira_de = 0.45
			pressa = 0.3
		"sangue":
			dura = 8.0
			por(Vector3(-2.0, 0.05, -17.0), Vector3(-2.0, 1.3, -21.0), "spas")
			inimigo(Vector3(-2.2, 0.05, -20.2), j.global_position, 9, "pistola", 30, 0.1)
			inimigo(Vector3(-1.0, 0.05, -21.0), j.global_position, 10, "pistola", 30, 0.1)
			atira_de = 0.2
		"camara":
			dura = 4.0
			por(Vector3(2.0, 0.05, -17.0), Vector3(2.9, 1.3, -29.4), "spas")
			inimigo(Vector3(2.6, 0.05, -23.4), j.global_position, 14, "pistola", 70)
			inimigo(Vector3(0.9, 0.05, -25.4), j.global_position, 9, "metralha", 70)
			inimigo(Vector3(4.6, 0.05, -26.2), j.global_position, 10, "pistola", 70)
			atira_de = 0.5
		"celine":
			dura = 4.4
			por(Vector3(10.0, 0.05, 60.0), Vector3(6, 1.3, 46), "m4")
			inimigo(Vector3(7.4, 0.05, 50.4), j.global_position, 14)
			inimigo(Vector3(4.4, 0.05, 48.2), j.global_position, 14)
			atira_de = 0.8
		"mesas":
			dura = 4.0
			por(Vector3(12.4, 0.05, -5.0), Vector3(12.8, 1.3, -16.0), "thompson")
			inimigo(Vector3(11.6, 0.05, -12.4), j.global_position, 9, "metralha")
			inimigo(Vector3(14.4, 0.05, -14.6), j.global_position, 12)
			inimigo(Vector3(12.4, 0.05, -16.4), j.global_position, 11)
			atira_de = 0.6
		"tunel":
			dura = 4.6
			por(Vector3(0.0, 0.05, -95.0), Vector3(0, 1.3, -110), "ak")
			for i in 4:
				inimigo(Vector3([-1.2, 1.1, 0.1, -0.5][i], 0.05, -104.0 - i * 1.9), j.global_position, 9 + i, ["pistola", "metralha", "ak", "pistola"][i], 45)
			atira_de = 0.7
		"facao":
			dura = 2.6
			por(Vector3(-5.4, 11.55, -9.5), Vector3(4, 12.8, -9.5), "machete")
			inimigo(Vector3(-2.8, 11.55, -9.6), j.global_position, 12, "pistola", 20, -1.0).teimoso = true
			c.luz(Vector3(-3.4, 13.4, -9.2), Color("ffd9a8"), 1.3, 5.0, false)
		_: dura = 3.0

func _tomada() -> void:
	if nome in CENARIOS:
		var m: Array = c.camera_do_menu()
		var de: Vector3 = m[0]
		var pra: Vector3 = m[1]
		var k := t / dura
		var lado := (pra - de).cross(Vector3.UP).normalized()
		camera(de + (pra - de).normalized() * (0.9 * k) + lado * (0.5 * k - 0.25), pra, float(m[2]) - 5.0 * k)
		return
	match nome:
		"doutor":
			var h = gente[0]
			var k := t / dura
			camera(Vector3(-25.4, 1.1, 12.8).lerp(Vector3(-27.9, 1.45, 12.1), smoothstep(0.0, 1.0, k)), h.posicao("Head") + Vector3.UP * 0.05, lerpf(38.0, 23.0, k))
			uma_vez("ri", 2.0, func() -> void: c.sorrir(h, 1.1))
		"retrato":
			var h: Vector3 = (gente[0].posicao("Head") + gente[1].posicao("Head")) * 0.5
			camera(h + gente[0].global_basis.z * 1.9 + Vector3.DOWN * 0.05, h, 34.0)
			uma_vez("ri", 1.7, func() -> void: c.sorrir(gente[0], 0.5))
		"rosto", "rosto_c":
			var h: Vector3 = j.boneco.posicao("Head") + Vector3.UP * 0.06
			var f: Vector3 = j.boneco.global_basis.z
			var k := t / dura
			camera(h + f.rotated(Vector3.UP, lerpf(0.75, 0.42, k)) * lerpf(1.7, 1.35, k) + Vector3.DOWN * 0.06, h, 30.0)
			j._calmo = 9.0
		"janela":
			mirar()
			uma_vez("pula", 0.35, func() -> void: c._pular())
			# de fora, debaixo da janela, subindo com ele
			if t > 0.5:
				var h: Vector3 = j.global_position
				camera(Vector3(-7.2, 1.7 + minf(t, 2.0) * 0.4, 12.6), h + Vector3.UP * 0.3, 50.0)
		"balcao":
			mirar()
			tecla("frente", 0.0, 0.5)
		"plataforma":
			mirar()
			tecla("esquerda", 0.1, 0.9)
			tecla("mergulhar", 0.85, 0.95)
			tecla("direita", 0.95, 2.0)
		"corredor":
			mirar()
			tecla("frente", 0.0, 0.7)
			tecla("mergulhar", 0.6, 0.7)
		"voo":
			mirar()
			tecla("frente", 0.0, 0.5)
			tecla("mergulhar", 0.35, 0.45)
			camera(Vector3(-1.5 + t * 0.12, 11.95, -9.1), j.boneco.posicao("Chest") + Vector3.UP * 0.1, 44.0)
		"sangue":
			mirar()
			if t > 3.0:
				var h: Vector3 = alvos[0 if t < 5.5 else 1].boneco.posicao("Chest")
				camera(h + Vector3(0.9, 1.7, 1.5), h, 62.0)
		"camara":
			mirar()
			tecla("frente", 0.0, 1.0)
			tecla("esquerda", 1.2, 2.2)
		"celine":
			mirar()
			tecla("frente", 0.0, 1.0)
			tecla("direita", 0.7, 2.0)
			tecla("mergulhar", 0.95, 1.05)
		"mesas":
			mirar()
			tecla("direita", 0.1, 1.2)
			tecla("esquerda", 1.6, 2.8)
		"tunel":
			mirar()
			tecla("frente", 0.0, 1.0)
			tecla("mergulhar", 1.0, 1.1)
		"facao":
			tecla("frente", 0.0, 0.45)
			uma_vez("corta", 0.45, func() -> void: j.bater_com("corte"))
			uma_vez("corta2", 1.0, func() -> void: j.bater_com("corte_c"))
			camera(Vector3(-0.9 - t * 0.2, 12.75, -8.95), Vector3(-4.2, 12.7, -9.5), 48.0)
