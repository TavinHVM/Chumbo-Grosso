extends SceneTree
## Simula o reinício pelo menu em cada ponto de volta das fases.
## Testa a posição, o controle e a pausa. O inventário é o padrão da fase.

var _falhas := 0
var _pontos := 0

func _initialize() -> void:
	seed(713)
	call_deferred("_conferir")

func _conferir() -> void:
	var base := load("res://scripts/fase.gd") as GDScript
	base.pular_menu = true
	for dados: Array in base.FASES:
		var caminho: String = dados[1]
		var nome := caminho.get_file().get_basename()
		var codigo := load("res://scripts/" + nome + ".gd") as GDScript
		var lista: Array = codigo.get_script_constant_map()["VOLTA"]
		base.marco = 0
		base.mochila.clear()
		base.no_marco.clear()
		change_scene_to_file(caminho)
		await scene_changed
		for quadro in 125:
			await process_frame
		for numero in range(1, lista.size()):
			base.marco = numero
			var tela: Node = current_scene.tela
			tela.pausar()
			await process_frame
			var pausou := paused
			var alvo: Vector3 = current_scene.nascimento()[0]
			var anterior := current_scene.get_instance_id()
			tela._menu.outra_rodada.emit()
			await scene_changed
			for quadro in 100:
				await process_frame
			var j: Node3D = current_scene.jogador
			var erro := j.global_position.distance_to(alvo)
			var livre: bool = not paused and (j.ativo or j.filmando) and j.vida > 0
			var ok: bool = livre and erro < 1.0 and pausou and j.is_on_floor() and current_scene.get_instance_id() != anterior
			if not ok:
				_falhas += 1
			_pontos += 1
			print("VOLTA ", nome, " ", numero, " ", "OK" if ok else "REVER", " lugar ", j.global_position, " delta %.2f" % erro, " pausou ", pausou, " livre ", livre, " arma ", j.na_mao, " chão ", j.is_on_floor())
	print("PONTOS ", _pontos, " REVER ", _falhas)
	unload_current_scene()
	for tipo: String in ["AudioStreamPlayer", "AudioStreamPlayer3D"]:
		for canal: Node in root.find_children("*", tipo, true, false):
			canal.call("stop")
	await create_timer(0.6, true, false, true).timeout
	quit(0 if _falhas == 0 else 1)

func _process(_delta: float) -> bool:
	if Time.get_ticks_msec() > 260000:
		print("FALHA no tempo de reinício")
		return true
	return false
