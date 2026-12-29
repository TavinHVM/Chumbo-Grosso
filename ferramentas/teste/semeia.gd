extends SceneTree
# Espalha objetos pela fase: acha parede livre, monta uma cena pequena encostada nela e confere fisica, porta e caminho.
# CENA=... ROTA="x,z[,y][,E|W..];..." QUER=quantas ALVO=arquivo.json SEMENTE=n
var q := 0
var f
var r := RandomNumberGenerator.new()
var sai := []
var feitos := []          # centros de cena ja postos
var evita := []           # [ponto, raio]
var rota := []
var esp
var conta := {}
var usados := {}

# cada cena: [largura, tema, [ [nome, ao longo da parede, longe da parede, giro, altura, tombo x, tombo z, modo, cores] ... ]]
# nome com | sorteia. altura pode ser o nome de quem esta embaixo. modo 0 solto, 1 preso, 2 enfeite
const C := {
	"lixo": [1.5, [["saco_lixo", -0.42, 0.30, 0, 0], ["saco_lixo", 0.12, 0.34, 140, 0], ["saco_lixo", -0.12, 0.72, 70, 0], ["caixa_papelao", 0.62, 0.36, 20, 0], ["vinho_a|vinho_b|vinho_c", 0.40, 0.80, 35, 0.04, 0, 90]]],
	"lixo2": [1.2, [["lata_lixo|lata_lixo_b", -0.30, 0.34, 0, 0], ["saco_lixo", 0.30, 0.32, 200, 0], ["lata_ferrugem", 0.05, 0.70, 0, 0.05, 0, 90], ["saco_lixo", 0.72, 0.34, 80, 0]]],
	"lixo3": [0.9, [["lata_lixo", -0.2, 0.33, 40, 0], ["lata_lixo_b", 0.38, 0.33, 150, 0]]],
	"tambores": [1.9, [["tambor_v|tambor_a", -0.62, 0.36, 0, 0], ["tambor_a|tambor_v", 0.02, 0.36, 50, 0], ["bombona|tambor_a", 0.64, 0.36, 90, 0], ["galao", 0.32, 0.86, 200, 0]]],
	"tambores2": [1.3, [["tambor_a", -0.3, 0.36, 0, 0], ["tambor_v", 0.32, 0.36, 0, 0], ["lata_ferrugem", -0.3, 0.36, 0, "tambor_a"]]],
	"bombonas": [1.3, [["bombona", -0.32, 0.34, 0, 0], ["bombona", 0.32, 0.34, 70, 0], ["balde", 0.0, 0.84, 30, 0]]],
	"pneus": [1.5, [["pneu", -0.35, 0.36, 0, 0.0825, 90, 0], ["pneu", -0.33, 0.37, 0, 0.2475, 90, 0], ["pneu", -0.36, 0.35, 0, 0.4125, 90, 0], ["roda", 0.34, 0.24, 8, 0.0, -14, 0], ["pneu", 0.70, 0.18, 0, 0.0, -10, 0]]],
	"pneus2": [0.8, [["pneu", 0.0, 0.36, 0, 0.0825, 90, 0], ["pneu", 0.03, 0.34, 0, 0.2475, 90, 0]]],
	"engradados": [1.5, [["engradado", -0.36, 0.28, 0, 0], ["engradado", -0.35, 0.29, 4, "engradado"], ["engradado_v", 0.22, 0.28, 8, 0], ["engradado_v|engradado", 0.66, 0.30, 30, 0], ["vinho_a|vinho_b|champanhe", 0.0, 0.62, 0, 0]]],
	"engradados2": [0.9, [["engradado_v", -0.05, 0.28, 3, 0], ["engradado_v", -0.04, 0.29, -5, "engradado_v"], ["engradado", 0.42, 0.34, 35, 0]]],
	"papelao": [1.5, [["caixa_papelao", -0.40, 0.32, 5, 0], ["caixa_papelao", 0.08, 0.32, -8, 0], ["caixa_papelao", -0.18, 0.32, 14, "caixa_papelao"], ["caixa_papelao", 0.58, 0.40, 38, 0], ["livro_a", 0.10, 0.76, 60, 0.02, 90, 0]]],
	"papelao2": [0.8, [["caixa_papelao", 0.0, 0.30, 10, 0], ["caixa_papelao", 0.05, 0.32, -20, "caixa_papelao"]]],
	"carga": [1.6, [["carrinho_carga", -0.45, 0.30, 0, 0], ["caixote", 0.38, 0.30, 0, 0], ["caixote", 0.36, 0.30, 6, "caixote"], ["pe_de_cabra", 0.42, 0.72, 80, 0.02, 90, 0]]],
	"caixotes": [1.4, [["caixote", -0.1, 0.28, 0, 0], ["caixote", -0.06, 0.28, 3, "caixote"], ["caixa_papelao", 0.62, 0.32, 15, 0]]],
	"gas": [0.9, [["botijao", -0.24, 0.27, 0, 0], ["botijao", 0.22, 0.27, 100, 0]]],
	"calcada": [1.6, [["cadeira_plastico", -0.42, 0.44, 12, 0], ["cadeira_plastico", 0.42, 0.48, -22, 0], ["vinho_b", 0.02, 0.36, 0, 0], ["lata_ferrugem", 0.10, 0.62, 0, 0]]],
	"cadeira_caida": [1.1, [["cadeira_plastico", 0.0, 0.62, 40, 0.30, -90, 0], ["vinho_c|vinho_a", 0.50, 0.40, 70, 0.04, 0, 90]]],
	"armario_rua": [0.7, [["armario_rua", 0.0, 0.24, 0, 0, 0, 0, 1]]],
	"fogo": [1.6, [["tambor_fogo", 0.0, 0.70, 0, 0], ["engradado", -0.66, 0.62, 25, 0], ["caixote", 0.74, 0.55, -30, 0], ["vinho_a|vinho_b", 0.42, 0.98, 0, 0]]],
	"faxina": [0.9, [["vassourao|vassoura", -0.22, 0.20, 0, 0, -8, 0], ["balde", 0.16, 0.26, 0, 0], ["galao_plastico", 0.42, 0.20, 30, 0]]],
	"escada": [1.0, [["escada_mao", 0.0, 0.34, 0, 0], ["lata_ferrugem", 0.05, 0.75, 0, 0]]],
	"oficina": [1.7, [["bau_ferramenta", -0.40, 0.28, 0, 0], ["caixa_ferramenta", 0.36, 0.26, 10, 0], ["marreta", 0.72, 0.16, 0, 0, -8, 0], ["galao", -0.86, 0.22, 90, 0]]],
	"oficina2": [1.3, [["carrinho_oficina", 0.0, 0.30, 0, 0, 0, 0, 0]]],
	"compressor": [1.6, [["compressor", 0.0, 0.42, 0, 0, 0, 0, 1], ["galao", 0.80, 0.24, 20, 0]]],
	"solda": [1.0, [["solda", 0.0, 0.42, 0, 0, 0, 0, 1]]],
	"prateleira": [1.3, [["prateleira_aco", 0.0, 0.32, 0, 0, 0, 0, 1], ["caixa_papelao", 0.72, 0.30, 12, 0]]],
	"carrinho": [1.0, [["carrinho_arm", 0.0, 0.32, 0, 0]]],
	"malas": [1.1, [["mala", -0.28, 0.20, 0, 0, -4, 0], ["mala_b", 0.28, 0.28, 20, 0]]],
	"malas2": [0.8, [["mala_b", 0.0, 0.34, 80, 0.09, 90, 0]]],
	"banco": [1.3, [["banco_v", 0.0, 0.24, 0, 0]]],
	"poltrona": [1.3, [["poltrona", 0.0, 0.46, 0, 0], ["criado", 0.62, 0.30, 0, 0], ["vinho_a|vinho_c", 0.62, 0.30, 0, "criado"]]],
	"sofa": [2.1, [["sofa_couro", 0.0, 0.46, 0, 0], ["almofada", -0.45, 0.42, 20, 0.40]]],
	"criado": [0.7, [["criado", 0.0, 0.30, 0, 0], ["despertador", 0.10, 0.28, -10, "criado"], ["livro_a", -0.12, 0.30, 30, "criado+", 90, 0]]],
	"armario": [1.4, [["armario_branco", 0.0, 0.34, 0, 0, 0, 0, 1], ["panela", -0.25, 0.34, 0, "armario_branco"], ["chaleira", 0.25, 0.34, 40, "armario_branco"]]],
	"estante": [1.6, [["estante_pobre", 0.0, 0.31, 0, 0, 0, 0, 1], ["livros", 0.95, 0.24, 0, 0]]],
	"estante_v": [0.8, [["estante_v", 0.0, 0.21, 0, 0]]],
	"cama": [2.1, [["cama_ferro", 0.0, 0.48, 90, 0, 0, 0, 1]]],
	"cadeiras": [1.4, [["cadeira_branca|cadeira_azul", -0.36, 0.32, 5, 0], ["cadeira_azul|cadeira_branca", 0.36, 0.34, -12, 0]]],
	"cadeira_tombo": [1.0, [["cadeira_azul|cadeira_branca", 0.0, 0.62, 60, 0.24, -90, 0]]],
	"escola": [1.6, [["cadeira_escola", -0.55, 0.36, 0, 0], ["cadeira_escola", 0.0, 0.36, 4, 0], ["cadeira_escola", 0.55, 0.38, -6, 0]]],
	"mesa_aco": [1.8, [["mesa_aco", 0.0, 0.46, 180, 0, 0, 0, 0], ["lampada_mesa", -0.45, 0.36, 160, "mesa_aco"], ["prancheta", 0.18, 0.55, 20, "mesa_aco+", 90, 0], ["cadeira_escola", 0.1, 1.12, 170, 0]]],
	"arquivo_morto": [1.5, [["caixa_papelao", -0.42, 0.32, 0, 0], ["caixa_papelao", -0.42, 0.33, 6, "caixa_papelao"], ["livros", 0.18, 0.22, 0, 0], ["caixa_papelao", 0.62, 0.34, -10, 0]]],
	"hospital": [1.6, [["cadeira_rodas", -0.30, 0.50, 15, 0], ["muleta", 0.42, 0.16, 0, 0, -8, 0], ["caixa_medica", 0.60, 0.34, 20, 0]]],
	"mesa_canto": [1.5, [["mesa_madeira", 0.0, 0.40, 0, 0], ["tv_preta|som", 0.22, 0.34, -10, "mesa_madeira"], ["jarra|panela", -0.28, 0.40, 30, "mesa_madeira"], ["banco_alto_b", 0.15, 1.05, 0, 0]]],
	"tv_morta": [0.9, [["tv_velha", 0.0, 0.32, 8, 0], ["lata_ferrugem", 0.42, 0.42, 0, 0]]],
	"spray": [0.7, [["spray", -0.12, 0.20, 0, 0], ["spray_b", 0.05, 0.34, 50, 0.03, 0, 90], ["spray", 0.20, 0.18, 0, 0]]],
	"bola": [0.6, [["bola", 0.0, 0.30, 0, 0]]],
	"garrafas": [0.8, [["vinho_a", -0.18, 0.14, 0, 0], ["vinho_b", -0.06, 0.18, 0, 0], ["vinho_c", 0.10, 0.12, 0, 0], ["champanhe", 0.24, 0.26, 40, 0.045, 0, 90]]],
	"fogao": [1.0, [["fogao", 0.0, 0.34, 0, 0], ["panela", -0.12, 0.34, 20, "fogao"]]],
	"barreiras": [1.8, [["barreira", 0.0, 0.5, 6, 0, 0, 0, 1]]],
}
# tema -> [cena, peso]
const T := {
	"beco": {"lixo": 5, "lixo2": 4, "lixo3": 3, "tambores": 2, "pneus": 3, "pneus2": 2, "engradados": 3, "engradados2": 3, "papelao": 3, "papelao2": 2, "caixotes": 1, "gas": 1, "cadeira_caida": 1, "armario_rua": 2, "garrafas": 4, "bola": 1, "spray": 2, "escada": 1, "tv_morta": 1},
	"bar": {"engradados": 4, "engradados2": 4, "garrafas": 4, "faxina": 3, "gas": 2, "caixotes": 2, "papelao2": 1, "bombonas": 1},
	"estacao": {"malas": 4, "malas2": 3, "banco": 3, "carga": 4, "caixotes": 4, "lixo": 2, "lixo2": 1, "pneus2": 1, "tambores2": 2, "cadeira_tombo": 2, "papelao": 3, "garrafas": 3, "tv_morta": 1, "escada": 1, "faxina": 1, "spray": 2, "estante_v": 1},
	"saguao": {"poltrona": 3, "malas": 3, "banco": 1, "criado": 2, "cadeiras": 1, "faxina": 1},
	"corredor": {"malas2": 2, "cadeira_tombo": 2, "criado": 3, "garrafas": 3, "faxina": 2, "cadeiras": 2, "papelao2": 1, "tv_morta": 1},
	"porao": {"tambores": 3, "bombonas": 3, "faxina": 3, "pneus2": 2, "papelao": 3, "caixotes": 2, "carga": 1, "oficina": 2, "prateleira": 3, "escada": 1, "tv_morta": 2, "cadeira_caida": 2, "gas": 1, "arquivo_morto": 1},
	"frigorifico": {"bombonas": 5, "engradados": 5, "engradados2": 4, "carrinho": 2, "prateleira": 2, "faxina": 4, "tambores2": 2, "gas": 2, "oficina": 1, "compressor": 1, "papelao2": 1, "caixotes": 1},
	"escritorio": {"arquivo_morto": 5, "escola": 4, "estante": 3, "cadeiras": 1, "faxina": 1, "criado": 1, "mesa_aco": 3, "papelao": 2, "estante_v": 2, "hospital": 1},
	"diretoria": {"poltrona": 3, "estante": 3, "estante_v": 3, "criado": 2, "arquivo_morto": 1, "sofa": 1},
	"predio": {"arquivo_morto": 4, "papelao": 3, "cadeira_tombo": 3, "escola": 2, "estante": 2, "criado": 2, "garrafas": 2, "faxina": 3, "tv_morta": 1, "malas2": 1, "cadeiras": 2, "estante_v": 2},
	"esgoto": {"lixo": 3, "pneus": 3, "pneus2": 3, "tambores2": 2, "garrafas": 3, "spray": 3, "bola": 1, "engradados2": 2, "fogo": 3, "cadeira_caida": 2, "tv_morta": 2, "papelao2": 1, "malas2": 1},
	"obra": {"tambores": 2, "caixotes": 3, "carga": 2, "escada": 2, "oficina": 2, "lixo": 1, "papelao": 2, "pneus2": 1, "garrafas": 2, "compressor": 1, "solda": 1, "spray": 2},
	"praca": {"lixo2": 3, "lixo3": 3, "lixo": 3, "garrafas": 3, "engradados2": 3, "papelao": 2, "papelao2": 2, "calcada": 2, "cadeira_caida": 1, "bola": 1, "spray": 2, "armario_rua": 1, "fogo": 1},
}

func _initialize() -> void:
	change_scene_to_file(OS.get_environment("CENA"))

func tema(p: Vector3, dentro: bool) -> String:
	match OS.get_environment("CENA").get_file().get_basename():
		"boteco": return "bar" if dentro else "beco"
		"estacao": return "estacao" if dentro else "beco"
		"hotel": return "beco" if not dentro else "porao" if p.y < -1.5 else "saguao" if p.y < 1.5 else "corredor"
		"frigorifico": return "beco" if not dentro else "diretoria" if p.x > 13.0 and p.y > 3.0 else "frigorifico"
		"praca": return "predio" if dentro and p.x > 45.0 else "diretoria" if dentro and p.y > 6.0 else "obra" if dentro or p.y > 1.0 else "praca"
		"secretaria": return "porao" if p.y < -1.0 else "escritorio"
		"galeria": return "esgoto"
	return "beco"

func raio(de: Vector3, ate: Vector3) -> Dictionary:
	return esp.intersect_ray(PhysicsRayQueryParameters3D.create(de, ate, 1))

func _process(_d) -> bool:
	q += 1
	if q == 1:
		root.get_node("Efeitos").quente = true
		RenderingServer.render_loop_enabled = false
	if q < 30: return false
	f = current_scene
	r.seed = int(OS.get_environment("SEMENTE")) if OS.get_environment("SEMENTE") != "" else 11
	esp = root.world_3d.direct_space_state
	var mapa = root.world_3d.navigation_map
	for g in ["capangas", "parados"]:
		for n in get_nodes_in_group(g): evita.append([n.global_position, 1.0])
	for n in get_nodes_in_group("armas_soltas"): evita.append([n.global_position, 0.7])
	evita.append([f.nascimento()[0], 1.8])
	acha_portas(f)
	for u in f.get("_usaveis") if f.get("_usaveis") != null else []: evita.append([u["pos"], 0.9])
	# caminho dos robos: o jogo tem que continuar passavel
	var ant = f.nascimento()[0]
	for s in OS.get_environment("ROTA").split(";", false):
		var a := Array(s.split(","))
		var num := a.filter(func(x): return String(x).is_valid_float())
		if num.size() < 2: continue
		var p := Vector3(float(num[0]), float(num[2]) if num.size() > 2 else 0.0, float(num[1]))
		var cam := NavigationServer3D.map_get_path(mapa, ant, p, true)
		if cam.size() < 2: cam = PackedVector3Array([ant, p])
		for i in cam.size() - 1:
			var n := maxi(1, int(cam[i].distance_to(cam[i + 1]) / 0.4))
			for k in n: rota.append(cam[i].lerp(cam[i + 1], float(k) / n))
		ant = p
	var quer := int(OS.get_environment("QUER"))
	var tent := 0
	while feitos.size() < quer and tent < quer * 260:
		tent += 1
		tenta(NavigationServer3D.map_get_random_point(mapa, 1, true))
	print("cenas ", feitos.size(), " objetos ", sai.size(), " em ", tent, " tentativas ", conta, " | recusas ", rj)
	var l := []
	for o in sai: l.append(JSON.stringify(o))
	var a := FileAccess.open(OS.get_environment("ALVO"), FileAccess.WRITE)
	a.store_string("[\n" + ",\n".join(PackedStringArray(l)) + "\n]\n")
	a.close()
	OS.kill(OS.get_process_id())
	return true

func acha_portas(n: Node) -> void:
	for c in n.get_children():
		var s = c.get_script()
		if s:
			var nome: String = s.resource_path.get_file()
			if nome == "porta.gd": evita.append([c.global_transform * Vector3(0.55, 0, 0), 1.75])
			elif nome == "quebravel.gd": evita.append([c.global_position, 0.5])
			elif c is AnimatableBody3D: evita.append([c.global_position, 1.6])
		acha_portas(c)

func longe_da_rota(p: Vector3, d: float) -> bool:
	for x in rota:
		if absf(x.y - p.y) < 1.5 and Vector2(x.x - p.x, x.z - p.z).length() < d: return false
	return true

func livre(p: Vector3) -> bool:
	for e in evita:
		if absf(e[0].y - p.y) < 2.2 and Vector2(e[0].x - p.x, e[0].z - p.z).length() < e[1]: return false
	return true

func parede(p: Vector3) -> Array:
	var melhor := []
	var a0 := r.randf() * TAU
	for i in 16:
		var d := Vector3(cos(a0 + i * TAU / 16.0), 0, sin(a0 + i * TAU / 16.0))
		var h := raio(p + Vector3.UP * 0.4, p + Vector3.UP * 0.4 + d * 2.8)
		if h.is_empty() or absf(h.normal.y) > 0.08 or not h.collider is StaticBody3D: continue
		var n: Vector3 = h.normal.slide(Vector3.UP).normalized()
		var z := raio(p + Vector3.UP * 0.4, p + Vector3.UP * 0.4 - n * 3.0)
		if z.is_empty() or z.normal.dot(n) < 0.99: continue
		var s := raio(p + Vector3.UP * 1.45, p + Vector3.UP * 1.45 - n * 3.0)
		if s.is_empty() or absf(s.position.distance_to(p + Vector3.UP * 1.45) - z.position.distance_to(p + Vector3.UP * 0.4)) > 0.05: continue
		if melhor.is_empty() or z.position.distance_to(p) < melhor[0].distance_to(p): melhor = [z.position, n]
	return melhor

var rj := {}
func rej(i: int) -> void: rj[i] = rj.get(i, 0) + 1

func tenta(p: Vector3) -> void:
	var piso := raio(p + Vector3.UP * 0.7, p + Vector3.DOWN * 0.7)
	if piso.is_empty() or piso.normal.y < 0.98: rej(0); return
	p.y = piso.position.y
	var w := parede(p)
	if w.is_empty(): rej(1); return
	var n: Vector3 = w[1]
	var t := Vector3.UP.cross(n)           # ao longo da parede
	var pe: Vector3 = w[0]
	pe.y = p.y
	var dentro := not raio(p + Vector3.UP * 1.0, p + Vector3.UP * 6.5).is_empty()
	var tm := tema(p, dentro)
	var esc = f.get("rua")
	for c in feitos:
		if absf(c.y - pe.y) < 1.5 and c.distance_to(pe) < (2.7 if dentro else 3.4): rej(2); return
	# sorteia a cena pelo peso, com desconto pra que ja saiu muito
	var total := 0.0
	for k in T[tm]: total += T[tm][k] / (1.0 + 1.6 * usados.get(k, 0))
	var x := r.randf() * total
	var nome := ""
	for k in T[tm]:
		x -= T[tm][k] / (1.0 + 1.6 * usados.get(k, 0))
		if x <= 0.0:
			nome = k
			break
	if usados.get(nome, 0) >= {"bola": 1, "tv_morta": 2, "armario_rua": 3, "solda": 1, "compressor": 1, "oficina": 2, "oficina2": 1, "fogo": 2, "escada": 2, "spray": 3, "hospital": 1, "cadeira_caida": 2, "poltrona": 2, "calcada": 2}.get(nome, 99): return
	var larg: float = C[nome][0]
	# a parede tem que ser lisa na largura toda
	for u in [-larg * 0.5, 0.0, larg * 0.5]:
		for y in [0.35, 1.2]:
			var o: Vector3 = pe + t * u + n * 0.9 + Vector3.UP * y
			var h := raio(o, o - n * 1.1)
			if h.is_empty() or absf(h.position.distance_to(o) - 0.9) > 0.035: rej(3); return
	# tem que sobrar passagem na frente, e dar pra chegar la andando
	for u in [-0.35, 0.35]:
		if not raio(pe + t * u + n * 0.95 + Vector3.UP * 0.45, pe + t * u + n * 2.25 + Vector3.UP * 0.45).is_empty(): rej(4); return
	var perto = null
	var dp := 16.0
	for pr in rota:
		if absf(pr.y - p.y) < 1.6 and pr.distance_to(p) < dp:
			dp = pr.distance_to(p)
			perto = pr
	if perto == null: rej(5); return
	var ida := NavigationServer3D.map_get_path(root.world_3d.navigation_map, perto, p, true)
	if ida.is_empty() or Vector2(ida[ida.size() - 1].x - p.x, ida[ida.size() - 1].z - p.z).length() > 0.6: rej(6); return
	if not longe_da_rota(pe + n * 0.4, 0.95) or not livre(pe + n * 0.35): rej(7); return
	var novo := []
	var alt := {}
	var esp_y := {}
	for i in C[nome][1].size():
		var it: Array = C[nome][1][i]
		var ob: String = Array(String(it[0]).split("|"))[r.randi() % String(it[0]).split("|").size()]
		var tam: Vector3 = load("res://scripts/objeto.gd").tamanho(ob)
		var u: float = it[1] + r.randf_range(-0.03, 0.03)
		var d: float = it[2]
		var tx: float = it[5] if it.size() > 5 else 0.0
		var tz: float = it[6] if it.size() > 6 else 0.0
		var giro: float = it[3] + r.randf_range(-7, 7)
		if i > 0 and not it[4] is String and r.randf() < 0.14: continue
		var pos: Vector3 = pe + t * u + n * d
		var y := 0.0
		if it[4] is String:
			var emb: String = String(it[4]).trim_suffix("+")
			if not alt.has(emb): continue
			y = alt[emb]
			if String(it[4]).ends_with("+"): y += 0.02
		else: y = it[4]
		var chao := raio(pos + Vector3.UP * 0.9, pos + Vector3.DOWN * 0.5)
		if chao.is_empty() or chao.normal.y < 0.98 or absf(chao.position.y - pe.y) > 0.16:
			if i == 0: rej(8); return
			continue
		pos.y = chao.position.y + y
		var ry := rad_to_deg(atan2(n.x, n.z)) + giro
		var b := Basis.from_euler(Vector3(deg_to_rad(tx), deg_to_rad(ry), deg_to_rad(tz)))
		if tx == 90.0 or tz == 90.0 or tx == -90.0: pos -= b * Vector3(0, tam.y * 0.5, 0)      # deitado gira em volta do meio
		# cabe? caixa do objeto contra o mundo e contra o que ja foi posto
		var cx := BoxShape3D.new()
		cx.size = (tam - Vector3.ONE * 0.05).max(Vector3.ONE * 0.02)
		var qq := PhysicsShapeQueryParameters3D.new()
		qq.shape = cx
		qq.transform = Transform3D(b, pos + b * Vector3(0, tam.y * 0.5, 0) + Vector3.UP * 0.045)
		qq.collision_mask = 1 | (1 << 2) | (1 << 3) | (1 << 7)
		if not esp.intersect_shape(qq, 1).is_empty():
			if i == 0: rej(9); return
			continue
		var bate := false
		for o in sai + novo:
			if o[0] == ob and absf(o[2] - pos.y) < 0.08 and Vector2(o[1] - pos.x, o[3] - pos.z).length() < 0.25: bate = true
		if bate: continue
		if not livre(pos) or not longe_da_rota(pos, 0.62):
			if i == 0: rej(10); return
			continue
		if not it[4] is String: alt[ob] = y + tam.y
		else: alt[ob] = alt.get(ob, 0.0) + tam.y
		for alias in String(it[0]).split("|"): alt[alias] = alt[ob]
		novo.append([ob, snappedf(pos.x, 0.001), snappedf(pos.y + 0.002, 0.001), snappedf(pos.z, 0.001), snappedf(tx, 0.1), snappedf(ry, 0.1), snappedf(tz, 0.1), it[7] if it.size() > 7 else 0])
	if novo.is_empty(): rej(11); return
	sai.append_array(novo)
	feitos.append(pe)
	conta[nome] = conta.get(nome, 0) + 1
	usados[nome] = usados.get(nome, 0) + 1
