extends Node
## O olho do robo: entra na fase com GRAVA=<pasta>, tira uma foto a cada tantos quadros e anota sozinho o que parece defeito.
## Quem liga e o Fase._ready. Uso: python ferramentas/teste/rodar.py grava [fase ...]

var pasta := ""
var passo := 24
var fase: Fase
var _q := 0
var _n := 0
var _log: FileAccess
var _antes := {}
var _desliza := {}
var _calado := {}
var _atirou := {}
var _camera := 0
var _dito := {}

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	process_priority = 90
	pasta = OS.get_environment("GRAVA")
	if OS.has_environment("GRAVA_PASSO"):
		passo = int(OS.get_environment("GRAVA_PASSO"))
	fase = get_parent() as Fase
	DirAccess.make_dir_recursive_absolute(pasta)
	_log = FileAccess.open(pasta + "/achados.txt", FileAccess.WRITE)

func _achou(chave: String, texto: String) -> void:
	_dito[chave] = int(_dito.get(chave, 0)) + 1
	if int(_dito[chave]) > 3:
		return
	_log.store_line("foto %04d  %s" % [_n, texto])
	_log.flush()

func _process(d: float) -> void:
	var j := fase.jogador
	if j == null or not is_instance_valid(j):
		return
	_q += 1
	if _q % passo == 0:
		var im := get_viewport().get_texture().get_image()
		im.resize(640, 360, Image.INTERPOLATE_BILINEAR)
		im.save_jpg(pasta + "/%04d.jpg" % _n, 0.82)
		_n += 1
	if _q < 60:
		return
	_olhar_camera(j)
	_olhar_gente(j, d)

## Tem parede, grade ou vidro entre a cabeca dele e a lente?
func _olhar_camera(j: Jogador) -> void:
	if j.filmando or j._vitima_t > 0.0 or j.luneta > 0.0 or not j.ativo:
		_camera = 0
		return
	var de := j.global_position + Vector3.UP * (1.0 if j.estado == Jogador.Estado.NORMAL else 0.5)
	var r := j.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(de, j.camera.global_position, 1 | (1 << 7)))
	_camera = _camera + 1 if not r.is_empty() else 0
	if _camera == 20:
		var c := r["collider"] as Node
		_achou("camera %s" % (r["position"] as Vector3).snapped(Vector3.ONE * 2.0), "CAMERA ATRAVESSA %s em %s" % [c.name if c else "?", (r["position"] as Vector3).snapped(Vector3.ONE * 0.1)])

func _olhar_gente(j: Jogador, d: float) -> void:
	for b: Node in fase.find_children("*", "Node3D", true, false) if _q % 6 == 0 else []:
		if not b is Boneco or not (b as Boneco).is_visible_in_tree() or (b as Boneco).queda:
			continue
		var o := b as Boneco
		var id := o.get_instance_id()
		var p := o.global_position
		if _antes.has(id):
			var a: Array = _antes[id]
			var v := Vector2(p.x - a[0].x, p.z - a[0].z).length() / maxf(float(_q - int(a[1])) / 60.0, 0.001) / maxf(Engine.time_scale, 0.05)
			var parado: bool = absf(o._marcha) < 0.04 and not o.gesto_agora in ["anda", "corre", "anda_bebado", "manca"] and o.golpeando <= 0.0
			_desliza[id] = int(_desliza.get(id, 0)) + 1 if v > 0.7 and v < 12.0 and parado and not (o.get_parent() is Jogador and (j.estado != Jogador.Estado.NORMAL or j._no_ar > 0.0)) else 0
			if int(_desliza[id]) == 4:
				_achou("desliza %d" % id, "DESLIZA SEM ANDAR %s em %s, gesto '%s'" % [o._nome, p.snapped(Vector3.ONE * 0.1), o.gesto_agora])
		_antes[id] = [p, _q]
	for c: Capanga in get_tree().get_nodes_in_group("capangas"):
		var id := c.get_instance_id()
		var pente := c._pente
		if int(_atirou.get(id, -1)) != pente or c._tonto > 0.0 or not j.ativo or c.global_position.distance_to(j.global_position) > 40.0 or not c._enxerga() or Armas.lamina(c.arma):
			_calado[id] = 0.0
		else:
			_calado[id] = float(_calado.get(id, 0.0)) + d
		_atirou[id] = pente
		if float(_calado[id]) > 6.0:
			_calado[id] = -20.0
			_achou("calado %d" % id, "VE E NAO ATIRA ha 6 s: %s em %s, estado %s, de_paz %s, espera_entrada %s, teimoso %s, a %.0f m" % [c.arma, c.global_position.snapped(Vector3.ONE * 0.1), Capanga.Estado.keys()[c.estado], c.de_paz, c.aguarda_entrada, c.teimoso, c.global_position.distance_to(j.global_position)])
