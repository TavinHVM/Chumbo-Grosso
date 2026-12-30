extends SceneTree
## Folha de quadros do jogador fazendo cada coisa: QUAIS="lado_d,rola_dir" (vazio = todas). Sai em SAIDA/acoes_<n>.png, uma linha por acao.
## Cada acao: [nome, camera (graus em volta; 180 = a do jogo), arma, dupla, lento, [[acao do teclado, de, ate], ...], comeca a fotografar, termina, altura do olhar pra mira]
const L := [
	["lado_d", 200, "pistola", false, false, [["direita", 0.0, 9.0]], 0.5, 1.05, 0.0],
	["lado_e", 160, "", false, false, [["esquerda", 0.0, 9.0]], 0.5, 1.05, 0.0],
	["lado_d_ak", 20, "ak", false, false, [["direita", 0.0, 9.0]], 0.5, 1.05, 0.0],
	["diag", 200, "pistola", false, false, [["direita", 0.0, 9.0], ["frente", 0.0, 9.0]], 0.5, 1.2, 0.0],
	["rola_frente", 100, "pistola", false, false, [["frente", 0.0, 9.0], ["rolar", 0.4, 0.45]], 0.4, 1.4, 0.0],
	["rola_dir", 180, "pistola", false, false, [["direita", 0.0, 9.0], ["rolar", 0.4, 0.45]], 0.4, 1.4, 0.0],
	["rola_esq", 180, "pistola", false, false, [["esquerda", 0.0, 9.0], ["rolar", 0.4, 0.45]], 0.4, 1.4, 0.0],
	["rola_tras", 100, "pistola", false, false, [["tras", 0.0, 9.0], ["rolar", 0.4, 0.45]], 0.4, 1.4, 0.0],
	["pulo", 110, "pistola", false, false, [["rolar", 0.2, 0.25]], 0.2, 1.7, 0.0],
	["mergulho_frente", 100, "pistola", false, false, [["frente", 0.0, 0.5], ["mergulhar", 0.3, 0.35]], 0.3, 1.3, 0.0],
	["levanta_frente", 100, "pistola", false, false, [["frente", 0.0, 0.5], ["mergulhar", 0.3, 0.35]], 1.5, 3.6, 0.0],
	["mergulho_dir", 200, "pistola", false, false, [["direita", 0.0, 0.5], ["mergulhar", 0.3, 0.35]], 0.3, 1.3, 0.0],
	["levanta_dir", 200, "pistola", false, false, [["direita", 0.0, 0.5], ["mergulhar", 0.3, 0.35]], 1.5, 3.6, 0.0],
	["levanta_costas", 100, "pistola", false, false, [["tras", 0.0, 0.5], ["mergulhar", 0.3, 0.35]], 1.2, 3.4, 0.0],
	["guarda_ak", 200, "ak", false, false, [["troca:pistola", 0.3, 0.35]], 0.3, 1.2, 0.0],
	["guarda_ak_lado", 100, "ak", false, false, [["troca:pistola", 0.3, 0.35]], 0.3, 1.2, 0.0],
	["saca_spas", 30, "pistola", false, false, [["troca:spas", 0.3, 0.35]], 0.3, 1.2, 0.0],
	["recarga_dupla", 25, "pistola", true, false, [["recarregar", 0.3, 0.35]], 0.3, 2.3, 0.0],
	["recarga_dupla_tras", 200, "pistola", true, false, [["recarregar", 0.3, 0.35]], 0.3, 2.3, 0.0],
	["giro", 100, "pistola", false, true, [["recarregar", 0.6, 0.65]], 0.6, 3.6, 0.0],
	["parafuso", 120, "pistola", false, true, [["frente", 0.0, 0.8], ["mergulhar", 0.5, 0.55], ["recarregar", 0.65, 0.7]], 0.6, 2.8, 0.0],
	["mira_baixo", 60, "pistola", false, false, [], 0.6, 0.7, -0.9],
	["mira_cima", 60, "pistola", false, false, [], 0.6, 0.7, 0.8],
	["ak_baixo", 60, "ak", false, false, [], 0.6, 0.7, -0.9],
	["ak_cima", 60, "ak", false, false, [], 0.6, 0.7, 0.8],
	["metra_baixo", -40, "metralha", false, false, [], 0.6, 0.7, -0.9],
	["lado_d_solto", 0, "", false, false, [["direita", 0.0, 9.0]], 0.5, 1.4, 0.0],
	["lado_e_solto", 180, "", false, false, [["esquerda", 0.0, 9.0]], 0.5, 1.4, 0.0],
	["corre_solto", 90, "", false, false, [["frente", 0.0, 9.0]], 0.5, 1.2, 0.0],
	["pulo_solto", 20, "", false, false, [["rolar", 0.2, 0.25]], 0.2, 1.7, 0.0],
	["pulo_lado", 90, "", false, false, [["rolar", 0.2, 0.25]], 0.2, 1.7, 0.0],
	["guarda_ak_frente", 20, "ak", false, false, [["troca:pistola", 0.3, 0.35]], 0.3, 1.5, 0.0],
	["guarda_ak_costas", 180, "ak", false, false, [["troca:pistola", 0.3, 0.35]], 0.3, 1.5, 0.0],
	["guarda_doze_costas", 180, "doze", false, false, [["troca:pistola", 0.3, 0.35]], 0.3, 1.5, 0.0],
	["guarda_doze_lado", 100, "doze", false, false, [["troca:pistola", 0.3, 0.35]], 0.3, 1.5, 0.0],
	["doze_por_ak", 180, "doze", false, false, [["troca:ak", 0.3, 0.35]], 0.3, 1.9, 0.0],
	["doze_por_ak_lado", 100, "doze", false, false, [["troca:ak", 0.3, 0.35]], 0.3, 1.9, 0.0],
	["doze_por_ak_frente", 20, "doze", false, false, [["troca:ak", 0.3, 0.35]], 0.3, 1.9, 0.0],
	["murro_anda", 60, "", false, false, [["bater", 0.3, 0.35], ["direita", 0.5, 9.0]], 0.3, 1.2, 0.0],
	["saca_ak_costas", 180, "pistola", false, false, [["troca:ak", 0.3, 0.35]], 0.3, 1.5, 0.0],
	["murro", 60, "", false, false, [["bater", 0.3, 0.35], ["bater", 0.8, 0.85], ["bater", 1.3, 1.35]], 0.3, 2.0, 0.0],
	["corte", 60, "machete", false, false, [["golpe:corte", 0.3, 0.35]], 0.3, 1.7, 0.0],
	["corte_b", 60, "machete", false, false, [["golpe:corte_b", 0.3, 0.35]], 0.3, 1.7, 0.0],
	["corte_c", 60, "machete", false, false, [["golpe:corte_c", 0.3, 0.35]], 0.3, 1.9, 0.0],
	["coronhada", 60, "ak", false, false, [["golpe:coronhada", 0.3, 0.35]], 0.3, 1.5, 0.0],
	["dupla_baixo", 40, "pistola", true, false, [["direita", 0.0, 9.0]], 0.6, 0.9, -0.7],
]
const LARG := 210
const ALT := 250
const N := 10
var fila: Array = []
var j
var cam: Camera3D
var folha: Image
var q := 0
var n := 0
var t := 0.0
var k := 0
var tirou := -1
var folhas := 0

func _initialize() -> void:
	var quais := OS.get_environment("QUAIS").split(",", false)
	for a: Array in L:
		if quais.is_empty() or a[0] in quais:
			fila.append(a)
	load("res://scripts/fase.gd").pular_menu = true
	change_scene_to_file("res://cenas/boteco.tscn")

func _comecar(a: Array) -> void:
	for x: String in ["frente", "tras", "esquerda", "direita", "rolar", "mergulhar", "recarregar", "atirar", "bater"]:
		Input.action_release(x)
	j.position = Vector3(0, 60.02, 0)
	j.guinada = PI * 0.5
	j.inclinacao = a[8]
	j.velocity = Vector3.ZERO
	j.estado = 0
	j._tombo = 0.0
	j._afunda = 0.0
	j._lento_livre = a[4]
	j._lento_ate = 0.0
	j.folego = 100.0
	j._espera_mergulho = 0.0
	j.boneco.parar_rolar()
	j.boneco.saque.largar()
	j._recarregando = 0.0
	j.armas = {}
	for w: String in ["pistola", "ak", "spas", "doze", "metralha", "machete"]:
		j.armas[w] = {"balas": 3, "reserva": 90, "tem": 2}
	j.na_mao = a[2]
	j.dupla = a[3]
	j.boneco.empunhar(a[2], a[3])
	j._calmo = 0.0
	j.arrumar_costas()
	t = 0.0
	tirou = -1

func _process(_d: float) -> bool:
	q += 1
	if q == 1:
		root.get_node("Ajustes").pacote(1)
		root.get_node("Efeitos").quente = true
	if q < 30:
		return false
	if q == 30:
		j = current_scene.jogador
		current_scene.tela.hide()
		for c in get_nodes_in_group("capangas"):
			c.sumir()
		# um piso so pra isto, no alto, longe de poste e carro
		var piso := StaticBody3D.new()
		var cx := CollisionShape3D.new()
		var bx := BoxShape3D.new()
		bx.size = Vector3(80, 1, 80)
		cx.shape = bx
		piso.add_child(cx)
		var ms := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = bx.size
		var mt := StandardMaterial3D.new()
		mt.albedo_texture = load("res://assets/texturas/grao.jpg")
		mt.albedo_color = Color(0.55, 0.52, 0.48)
		mt.uv1_scale = Vector3(30, 30, 30)
		mt.uv1_triplanar = true
		bm.material = mt
		ms.mesh = bm
		piso.add_child(ms)
		piso.position = Vector3(0, 59.5, 0)
		current_scene.add_child(piso)
		cam = Camera3D.new()
		cam.fov = 36
		current_scene.add_child(cam)
		for p: Array in [[Vector3(1.6, 1.4, 0), 2.6], [Vector3(-2.2, 0.6, 0.5), 0.9]]:
			var o := OmniLight3D.new()
			o.omni_range = 14
			o.light_energy = p[1]
			o.position = p[0]
			cam.add_child(o)
		folha = Image.create(LARG * N, ALT * mini(fila.size(), 7), false, Image.FORMAT_RGB8)
		_comecar(fila[0])
	var a: Array = fila[n]
	j._calmo = 0.0
	t += 1.0 / 60.0
	for c: Array in a[5]:
		if (c[0] as String).begins_with("troca:"):
			if t >= c[1] and t - 1.0 / 60.0 < c[1]:
				j.trocar_arma((c[0] as String).trim_prefix("troca:"))
		elif (c[0] as String).begins_with("golpe:"):
			if t >= c[1] and t - 1.0 / 60.0 < c[1]:
				j.bater_com((c[0] as String).trim_prefix("golpe:"))
		elif t >= c[1] and t < c[2]:
			if not Input.is_action_pressed(c[0]):
				Input.action_press(c[0])
		elif Input.is_action_pressed(c[0]):
			Input.action_release(c[0])
	var ang := deg_to_rad(a[1])
	var frente := Vector3(-sin(j.guinada), 0, -cos(j.guinada))
	var pp: Vector3 = j.global_position
	cam.make_current()
	cam.global_position = pp + frente.rotated(Vector3.UP, ang) * 4.0 + Vector3.UP * 1.45
	cam.look_at(pp + Vector3.UP * 0.92)
	var i := int((t - float(a[6])) / (float(a[7]) - float(a[6])) * (N - 1) + 0.0001)
	if t >= a[6] and i > tirou and i < N:
		tirou = i
		var im := root.get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		var w := im.get_height() * LARG / ALT
		im = im.get_region(Rect2i((im.get_width() - w) / 2, 0, w, im.get_height()))
		im.resize(LARG, ALT, Image.INTERPOLATE_LANCZOS)
		folha.blit_rect(im, Rect2i(0, 0, LARG, ALT), Vector2i(i * LARG, (n % 7) * ALT))
	if t > float(a[7]) + 0.12:
		print("fez ", a[0])
		n += 1
		if n % 7 == 0 or n >= fila.size():
			folha.save_jpg(OS.get_environment("SAIDA").path_join("acoes_%d.jpg" % folhas), 0.9)
			folhas += 1
			folha.fill(Color.BLACK)
		if n >= fila.size():
			OS.kill(OS.get_process_id())
			return true
		_comecar(fila[n])
	return false
