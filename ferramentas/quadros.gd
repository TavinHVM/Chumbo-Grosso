extends SceneTree
## Fotografa os quadros do quadrinho dentro do proprio jogo. Uso: QUAIS=a1,l3 SAIDA=/pasta godot --path . -s ferramentas/quadros.gd
## [cena, camera, alvo, lente, atores, luzes, extras]; ator = [modelo, lugar, giro, jeito, casaco]
const B := "res://cenas/boteco.tscn"
const E := "res://cenas/estacao.tscn"
var QUADROS := {
	"a1": [E, Vector3(-8.52, 1.06, -7.98), Vector3(-8.80, 0.87, -7.10), 34.0, [], [[Vector3(-8.2, 1.9, -6.4), "ffcf96", 0.22, 3.0]], ""],
	"a2": [B, Vector3(-4.35, 1.69, 0.28), Vector3(-4.6, 1.655, -0.6), 17.0, [["heroi", Vector3(-4.6, 0, -0.7), 12.0, 3, true]], [[Vector3(-3.5, 1.9, -0.3), "ffc98a", 0.30, 2.4], [Vector3(-5.6, 1.9, -1.3), "9fc0ff", 0.5, 2.4]], ""],
	"a3": [B, Vector3(-4.6, 1.5, 15.3), Vector3(0.2, 3.35, 6.2), 62.0, [], [], ""],
	"a4": [B, Vector3(0.35, 1.25, 14.7), Vector3(0.62, 1.95, 8.0), 42.0, [["heroi", Vector3(0.6, 0, 11.9), 172.0, 3, true]], [], ""],
	"l1": [B, Vector3(-1.12, 1.2, -3.5), Vector3(-1.195, 1.082, -3.62), 34.0, [], [[Vector3(-0.95, 1.32, -3.75), "ffd9a8", 0.9, 1.0]], "lacre"],
	"l2": [B, Vector3(3.95, 0.42, 3.05), Vector3(2.15, 1.02, 0.5), 50.0, [["capanga1", Vector3(2.75, 0, 1.75), 60.0, 2, false], ["heroi", Vector3(1.85, 0, 0.2), 32.0, 0, true]], [[Vector3(3.4, 2.4, 1.2), "ffd9a8", 1.2, 4.0]], ""],
	"l3": [E, Vector3(21.4, 1.35, -13.5), Vector3(24.1, 1.45, -17.0), 48.0, [["heroi", Vector3(24.5, 0, -16.25), 178.0, 3, false]], [[Vector3(22.8, 2.4, -14.9), "ffc27a", 1.6, 4.5]], ""],
	"l4": [B, Vector3(-1.1, 1.29, -3.42), Vector3(-1.2, 1.082, -3.62), 38.0, [], [[Vector3(-0.6, 1.6, -4.0), "ffd9a8", 0.12, 1.8]], "canhoto"],
	"f1": [E, Vector3(22.95, 1.3, 1.25), Vector3(22.7, 0.6, 1.98), 46.0, [], [[Vector3(22.2, 1.7, 1.4), "dfeaf2", 1.3, 2.6]], "sacos"],
	"f2": [E, Vector3(23.0, 1.42, 1.78), Vector3(22.68, 1.65, 0.9), 26.0, [["heroi", Vector3(22.66, 0, 0.85), 14.0, 3, true]], [[Vector3(22.7, 0.9, 1.7), "dfeaf2", 1.6, 2.4], [Vector3(21.9, 2.0, 0.3), "ff9a50", 1.4, 2.2]], ""],
	"f3": [E, Vector3(-9.02, 1.13, -7.62), Vector3(-9.1, 0.825, -7.34), 34.0, [], [[Vector3(-8.7, 1.2, -7.1), "ffcf96", 0.07, 1.6]], "nome"],
	"f4": [E, Vector3(3.9, 1.15, -15.3), Vector3(12.0, 1.75, -14.2), 46.0, [["heroi", Vector3(7.2, 0, -14.9), 82.0, 3, true]], [], ""],
}
var lista: Array = []
var i := 0
var q := 0
var cena_de := ""
var postos: Array = []

func _initialize() -> void:
	for n in OS.get_environment("QUAIS").split(",", false):
		lista.append(n)
	lista.sort_custom(func(a: String, b: String) -> bool: return QUADROS[a][0] < QUADROS[b][0])
	_abre()

func _abre() -> void:
	cena_de = QUADROS[lista[i]][0]
	change_scene_to_file(cena_de)
	q = 0

func _process(_d: float) -> bool:
	q += 1
	if q == 2:
		root.get_node("Ajustes").desfoque = false
		root.get_node("Efeitos").quente = true
	if q == 16:
		current_scene.tela.visible = false
		for c in current_scene.tela.get_children():
			if c is CanvasLayer:
				c.visible = false
		current_scene.jogador.set_process(false)
		current_scene.jogador.set_physics_process(false)
		current_scene.jogador.position = Vector3(0, -30, 0)
	if q < 18:
		RenderingServer.render_loop_enabled = q > 14
		return false
	var k := (q - 18) % 26
	# desenhar aqui custa caro: so os ultimos quadros de cada foto (precisa de --fixed-fps)
	RenderingServer.render_loop_enabled = k >= 21 and k <= 24
	if k == 0:
		_arma(QUADROS[lista[i]])
	elif k == 24:
		_foto(lista[i])
	elif k == 25:
		for p: Node in postos:
			p.queue_free()
		postos.clear()
		i += 1
		if i >= lista.size():
			OS.kill(OS.get_process_id())
			return true
		if QUADROS[lista[i]][0] != cena_de:
			_abre()
	return false

func _arma(f: Array) -> void:
	var cam: Camera3D = current_scene.jogador.camera
	cam.near = 0.02
	var we: WorldEnvironment = current_scene.find_children("*", "WorldEnvironment", true, false)[0]
	we.environment.tonemap_exposure = {"a1": 0.75, "f3": 0.42}.get(lista[i], 2.15)
	cam.fov = f[3]
	cam.global_transform = Transform3D(Basis.looking_at((f[2] - f[1]).normalized()), f[1])
	for a: Array in f[4]:
		var t: Node3D = current_scene.travado(a[1], a[2], 0, a[3], a[0])
		if a[3] == 0:
			for m in t.boneco.esqueleto.get_children():
				if m is SkeletonModifier3D and "fundura" in m:
					m.fundura = 0.3
		postos.append(t)
	for l: Array in f[5]:
		var o: OmniLight3D = current_scene.luz(l[0], Color(l[1] as String), l[2], l[3], false, true)
		o.omni_shadow_mode = OmniLight3D.SHADOW_CUBE
		postos.append(o)
	match f[6]:
		"lacre":
			_objeto("lacre", Vector3(-1.2, 1.083, -3.62), 25.0, 0.3)
		"canhoto":
			_objeto("canhoto", Vector3(-1.23, 1.082, -3.64), 12.0, 0.2)
			_objeto("lacre", Vector3(-1.09, 1.085, -3.55), -30.0, 0.18)
		"sacos":
			for n in 5:
				_objeto("lacre", Vector3(22.42 + n * 0.14, 0.655, 1.92 + 0.07 * sin(n * 2.0)), n * 67.0, 0.3)
		"nome":
			var w := Label3D.new()
			w.text = "Finado"
			w.font = load("res://assets/fontes/letrista.woff2")
			w.font_size = 160
			w.pixel_size = 0.0004
			w.modulate = Color("141a30")
			w.outline_size = 0
			w.position = Vector3(-9.10, 0.8285, -7.36)
			w.rotation_degrees = Vector3(-90, 192, 0)
			current_scene.add_child(w)
			postos.append(w)

func _objeto(nome: String, p: Vector3, giro: float, esc: float) -> void:
	var n := Node3D.new()
	n.position = p
	n.rotation_degrees.y = giro
	n.scale = Vector3.ONE * esc
	current_scene.add_child(n)
	load("res://scripts/cenario.gd").por_peca(n, nome, Transform3D.IDENTITY, "objetos")
	postos.append(n)

func _foto(n: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(OS.get_environment("SAIDA") + "/" + n + ".png")
	printerr(n)
