extends "res://ferramentas/teste/robo_bar.gd"
## Mesmo percurso do robô, com desenho a cada passo de 1/60 s da simulação.
## Mede tempo real. Só guarda imagens se CAPTURAR estiver no ambiente.

var _intervalos := PackedInt64Array()
var _total := 0
var _anterior := 0
var _inicio := 0
var _mostrar := false

func _initialize() -> void:
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	root.content_scale_aspect = Window.CONTENT_SCALE_ASPECT_KEEP
	root.content_scale_size = Vector2i(1920,1080)
	root.content_scale_factor = 1.0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	_mostrar = OS.has_environment("CAPTURAR")
	super._initialize()

func _process(d: float) -> bool:
	if q == 0:
		root.get_node("Ajustes").pacote(2)
	var acabou := super._process(d)
	var agora := Time.get_ticks_usec()
	if q == 90:
		_inicio = Engine.get_frames_drawn()
	if q > 90:
		_intervalos.append(agora-_anterior)
		_total += agora-_anterior
	_anterior = agora
	if _mostrar and q%180 == 90:
		var nome := OS.get_environment("SAIDA").path_join("partida%05d.jpg" % q)
		root.get_texture().get_image().save_jpg(nome,0.91)
	if acabou and not _intervalos.is_empty():
		var n := _intervalos.size()
		_intervalos.sort()
		var quadros := Engine.get_frames_drawn() - _inicio
		print("PARTIDA %s %d/%d quadros %.1f fps p95 %.2f ms p99 %.2f ms fotos %s" % [root.get_texture().get_size(), quadros, n, quadros*1000000.0/_total, _intervalos[ceili(n*0.95)-1]*0.001, _intervalos[ceili(n*0.99)-1]*0.001, _mostrar])
	return acabou
