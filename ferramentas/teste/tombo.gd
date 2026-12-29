extends SceneTree
# Filma o tamandua da praca murchando: uma foto a cada PASSO segundos da cena, da camera do filme. SAIDA=pasta
var t := -1.0
var q := 0
var n := 0
func _initialize() -> void:
	load("res://scripts/fase.gd").pular_menu = true; load("res://scripts/fase.gd").marco = 5; change_scene_to_file("res://cenas/praca.tscn")
func _process(d: float) -> bool:
	q += 1
	if q == 1: root.get_node("Ajustes").qualidade = 2; root.get_node("Efeitos").quente = true
	if q == 90: current_scene._deita(); t = 0.0
	if t >= 0.0:
		t += d
		if t > 0.3 + n * 0.75:
			n += 1; _foto(n)
	return false
func _foto(k: int) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(OS.get_environment("SAIDA") + "/tombo%d.png" % k)
	if k == 9: OS.kill(OS.get_process_id())
