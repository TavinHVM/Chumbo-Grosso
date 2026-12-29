extends SceneTree
# Joga um pouco, passa por um ponto de volta, "fecha", e confere se Continuar devolve a mesma fase, o mesmo ponto e as mesmas armas. Precisa de PARTIDA=<arquivo>
var q := 0; var passo := 0; var F: GDScript; var antes: Array
func erro(t: String) -> void: printerr("FALHA ", t); quit(1)
func _initialize() -> void:
	F = load("res://scripts/fase.gd"); F.apagar_partida(); F.pular_menu = true
	if not F.partida().is_empty(): return erro("nasceu com partida")
	change_scene_to_file("res://cenas/hotel.tscn")
func _process(_d) -> bool:
	q += 1
	if q < 120: return false
	var f = current_scene
	match passo:
		0:
			if not f.jogador.ativo: return false
			if F.partida().get("cena") != "res://cenas/hotel.tscn": erro("nao gravou ao entrar")
			f.jogador.armas["escopeta"] = {"tem": 1, "balas": 3, "reserva": 11} if load("res://scripts/armas.gd").T.has("escopeta") else {}
			if f.jogador.armas["escopeta"].is_empty(): f.jogador.armas.erase("escopeta")
			f.jogador.cafes = 4; F.no_marco[f.jogador.quem] = f.jogador.fechar_mochila(); F.marco = 1; antes = f.jogador.fechar_mochila(); passo = 1; q = 100
		1:
			var p: Dictionary = F.partida()
			if p["marco"] != 1: erro("marco nao gravado: %s" % p)
			F.marco = 0; F.no_marco = {}; F.mochila = {}; passo = 2; q = 0; F.continuar(self)
		2:
			if not f.jogador.ativo: return false
			var agora: Array = f.jogador.fechar_mochila()
			if f.scene_file_path != "res://cenas/hotel.tscn" or F.marco != 1: erro("voltou pro lugar errado")
			for t in antes[0]: if not agora[0].has(t): erro("perdeu a arma " + t)
			if agora[2] < 4: erro("perdeu cafe")
			F.apagar_partida(); printerr("PARTIDA ok, armas ", agora[0].keys(), " cafes ", agora[2]); quit()
	return false
