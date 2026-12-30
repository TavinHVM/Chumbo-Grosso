extends Node3D
## Todas as balas do jogo. Elas voam de verdade, entao da pra ver e desviar na camera lenta.

const MUNDO := 1
const ALVO_INIMIGO := 1 << 2
const CAIDO := 1 << 4
const ALVO_JOGADOR := 1 << 5
const VIDRACA := 1 << 7

class Bala:
	var pos: Vector3
	var vel: Vector3
	var dano: float
	var mascara: int
	var vida: float
	var andou: float
	var no: MeshInstance3D
	var do_jogador: bool
	var tipo: String
	var passou: bool

var tipo := ""                  ## arma e distancia da bala que esta acertando agora; quem leva o tiro olha aqui
var andou := 0.0

signal tiro_dado                ## o jogador atirou

var _ativas: Array[Bala] = []
var _sobras: Array[MeshInstance3D] = []
var _malha: ArrayMesh
var _mat_minha: StandardMaterial3D
var _mat_deles: StandardMaterial3D

func _ready() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_malha = _rastro()
	_mat_minha = _material(Color(3.2, 2.1, 0.9))
	_mat_deles = _material(Color(3.4, 1.0, 0.35))

func _material(cor: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.vertex_color_use_as_albedo = true
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.albedo_color = cor
	return m

## Duas laminas cruzadas: ponta clara em z=0, some em z=1 (que e esticado pro tamanho do rastro)
func _rastro() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for lado: Vector3 in [Vector3.RIGHT, Vector3.UP]:
		var faixas := [[0.0, 0.010, 1.0], [0.06, 0.016, 1.0], [0.12, 0.009, 0.45], [1.0, 0.002, 0.0]]
		for i in faixas.size() - 1:
			var a: Array = faixas[i]
			var b: Array = faixas[i + 1]
			var pts := [
				[lado * a[1] + Vector3(0, 0, a[0]), a[2]], [lado * -a[1] + Vector3(0, 0, a[0]), a[2]],
				[lado * b[1] + Vector3(0, 0, b[0]), b[2]], [lado * -b[1] + Vector3(0, 0, b[0]), b[2]],
			]
			for k: int in [0, 1, 2, 1, 3, 2]:
				st.set_color(Color(1, 1, 1, pts[k][1]))
				st.add_vertex(pts[k][0])
	return st.commit()

func disparar(origem: Vector3, boca: Vector3, dir: Vector3, vel: float, dano: float, do_jogador: bool, arma := "") -> void:
	if do_jogador and dano > 0.0:
		tiro_dado.emit()
	var b := Bala.new()
	b.pos = origem
	b.vel = dir * vel
	b.dano = dano
	b.do_jogador = do_jogador
	b.tipo = arma
	b.mascara = MUNDO | CAIDO | VIDRACA | (ALVO_INIMIGO if do_jogador else ALVO_JOGADOR)
	b.vida = 2.0
	# confere primeiro se nao tem parede entre o peito e a ponta da arma
	if _testar(b, boca):
		return
	b.pos = boca
	b.no = _sobras.pop_back() if not _sobras.is_empty() else null
	if b.no == null:
		b.no = MeshInstance3D.new()
		b.no.mesh = _malha
		b.no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(b.no)
	b.no.material_override = _mat_minha if do_jogador else _mat_deles
	b.no.visible = false
	_ativas.append(b)

func _physics_process(delta: float) -> void:
	for i in range(_ativas.size() - 1, -1, -1):
		var b := _ativas[i]
		b.vida -= delta
		var destino := b.pos + b.vel * delta
		if _testar(b, destino) or b.vida <= 0.0:
			b.no.visible = false
			_sobras.append(b.no)
			_ativas.remove_at(i)
			continue
		b.andou += b.pos.distance_to(destino)
		b.pos = destino
		var n := b.vel.normalized()
		var rastro := minf(b.andou, lerpf(3.2, 1.7, Tempo.intensidade()))
		var cima := Vector3.UP if absf(n.y) < 0.98 else Vector3.RIGHT
		b.no.global_transform = Transform3D(Basis.looking_at(n, cima) * Basis.from_scale(Vector3(1, 1, maxf(rastro, 0.05))), b.pos)
		b.no.visible = true

func _testar(b: Bala, destino: Vector3) -> bool:
	var q := PhysicsRayQueryParameters3D.create(b.pos, destino, b.mascara)
	q.collide_with_areas = true
	var r := get_world_3d().direct_space_state.intersect_ray(q)
	if r.is_empty():
		return false
	var c: Object = r.collider
	var dir := b.vel.normalized()
	if c.has_meta("dono"):
		var dono: Node = c.get_meta("dono")
		tipo = b.tipo
		andou = b.andou + b.pos.distance_to(r.position)
		dono.call("levar_tiro", b.dano * (Armas.quanto_doi(tipo, andou) if b.do_jogador else 1.0), c.get_meta("parte"), c.get_meta("osso"), r.position, dir)
		Efeitos.sangue(r.position, dir, false, Armas.quanto_sangra(tipo, andou))
		Efeitos.ferida((c as Node3D).get_parent() as Node3D, r.position, dir)
		return true
	if c.has_meta("carne"):
		(c as RigidBody3D).apply_impulse(dir * 38.0, r.position - (c as RigidBody3D).global_position)
		Efeitos.sangue(r.position, dir, false, Armas.quanto_sangra(b.tipo, b.andou))
		Efeitos.ferida(c as Node3D, r.position, dir)
		Som.em("carne", r.position, -4.0)
		return true
	if c.has_method("levar_bala"):
		return c.call("levar_bala", r.position, dir)
	if c is RigidBody3D:
		(c as RigidBody3D).apply_impulse(dir * 9.0, r.position - (c as RigidBody3D).global_position)
		Efeitos.parede(r.position, r.normal, true, c as Node3D)
		Som.em("parede", r.position, -6.0, 1.3)
		return true
	Efeitos.parede(r.position, r.normal, false, c as Node3D if c is AnimatableBody3D else null)
	return true

func limpar() -> void:
	for b in _ativas:
		b.no.visible = false
		_sobras.append(b.no)
	_ativas.clear()

func quantas_deles() -> int:
	return _ativas.filter(func(b: Bala) -> bool: return not b.do_jogador).size()
