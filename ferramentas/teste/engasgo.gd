extends SceneTree
## FASE_MEDIR=frigorifico: quanto custa, em ms, cada capanga que entra no meio do jogo. Sem --fixed-fps.
var i := 0
var antes := 0
var linha: Array = []
var pior := 0.0
const NASCE := {200: 9, 260: 10, 320: 11, 380: 12, 440: 9, 500: 14, 560: 10, 620: 13}

func _initialize() -> void:
	load("res://scripts/fase.gd").pular_menu = true
	Engine.max_fps = 0
	change_scene_to_file("res://cenas/%s.tscn" % OS.get_environment("FASE_MEDIR"))

func _process(_d: float) -> bool:
	var j: Node = current_scene.get("jogador") if current_scene else null
	if j == null or not j.get("ativo"):
		return false
	j.set("vida", 100.0)
	i += 1
	var agora := Time.get_ticks_usec()
	var ms := (agora - antes) * 0.001
	antes = agora
	if NASCE.has(i - 1) or NASCE.has(i - 2) or NASCE.has(i - 3):
		linha.append("%.1f" % ms)
		if linha.size() == 3:
			print("ENTROU  quadros seguintes em ms: ", ", ".join(linha))
			linha.clear()
	elif i > 120:
		pior = maxf(pior, ms)
	if NASCE.has(i):
		var t := Time.get_ticks_usec()
		var c: Node3D = current_scene.call("por_capanga", j.global_position + Vector3(0, 0, 1.5) + j.camera.global_basis.z * 6.0, 0.0, NASCE[i], true)
		c.visible = true
		c.process_mode = Node.PROCESS_MODE_INHERIT
		print("tipo %d criado em %.1f ms" % [NASCE[i], (Time.get_ticks_usec() - t) * 0.001])
	if i == 660:
		var t := Time.get_ticks_usec()
		current_scene.call("_canto_escondido", j.global_position + Vector3(4, 0, 4))
		print("procurar canto escondido: %.1f ms" % ((Time.get_ticks_usec() - t) * 0.001))
	if i > 700:
		print("pior quadro fora disso: %.1f ms" % pior)
		OS.kill(OS.get_process_id())
	return false
