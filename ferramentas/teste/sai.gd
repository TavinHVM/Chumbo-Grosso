extends SceneTree
# Abre a fase com janela, joga um pouco, troca de fase e fecha. Se congelar, a ultima linha escrita diz onde.
# CENA=... CENA2=... (vazia = so fecha) NIVEL=0/1/2 muda a qualidade no meio. CORRE=1500: nao fecha, so roda ate esse quadro. CONTA=1 escreve a cada 10 quadros
var q := 0
func diz(t: String) -> void:
	printerr("SAI ", Time.get_ticks_msec(), " q", q, " ", t)
func _initialize() -> void:
	load("res://scripts/fase.gd").pular_menu = true; diz("abrindo"); change_scene_to_file(OS.get_environment("CENA"))
func _process(_d) -> bool:
	q += 1
	if q % 10 == 0 and OS.get_environment("CONTA") != "": diz("compilados %d" % root.get_node("Ajustes")._compilados)
	if q == 5: diz("abriu")
	if q == 200 and OS.get_environment("NIVEL") != "":
		root.get_node("Ajustes").pacote(int(OS.get_environment("NIVEL"))); root.get_node("Grafico").aplicar(); diz("mudou a qualidade")
	var corre := int(OS.get_environment("CORRE"))
	if q == (corre if corre > 0 else 400): _fim()
	return false
func _fim() -> void:
	if OS.get_environment("CENA2") != "":
		diz("trocando"); change_scene_to_file(OS.get_environment("CENA2")); await create_timer(3.0, true, false, true).timeout; diz("trocou")
	match OS.get_environment("SO"):       # uma acao por vez, pra achar o que congela
		"pausa": paused = true
		"mudo": AudioServer.set_bus_mute(0, true)
		"preto":
			var c := CanvasLayer.new(); c.layer = 128; var r := ColorRect.new(); r.color = Color.BLACK; r.set_anchors_preset(Control.PRESET_FULL_RECT); c.add_child(r); root.add_child(c)
		"descarrega": unload_current_scene()
		"nada": pass
		"": diz("fechando"); root.get_node("Ajustes").fechar(); return
	diz("fez " + OS.get_environment("SO")); await create_timer(12.0, true, false, true).timeout; diz("vivo, fechando"); root.get_node("Ajustes").fechar()
