class_name Queda
extends Node
## Boneco de pano: na hora da morte cada pedaco do corpo vira um objeto fisico preso nos vizinhos.

## nome, osso que ele move, osso da ponta, raio, massa, pai, abertura (graus), torcao (graus)
const PEDACOS := [
	["quadril", "Body", "Abdomen", 0.13, 14.0, "", 0, 0],
	["peito", "Torso", "Neck", 0.14, 20.0, "quadril", 32, 24],
	["cabeca", "Head", "", 0.11, 5.0, "peito", 42, 34],
	["braco_e", "UpperArm.L", "LowerArm.L", 0.055, 2.6, "peito", 78, 40],
	["antebraco_e", "LowerArm.L", "Wrist.L", 0.045, 2.0, "braco_e", 58, 20],
	["braco_d", "UpperArm.R", "LowerArm.R", 0.055, 2.6, "peito", 78, 40],
	["antebraco_d", "LowerArm.R", "Wrist.R", 0.045, 2.0, "braco_d", 58, 20],
	["coxa_e", "UpperLeg.L", "LowerLeg.L", 0.08, 8.0, "quadril", 52, 18],
	["canela_e", "LowerLeg.L", "Foot.L", 0.06, 4.5, "coxa_e", 46, 8],
	["coxa_d", "UpperLeg.R", "LowerLeg.R", 0.08, 8.0, "quadril", 52, 18],
	["canela_d", "LowerLeg.R", "Foot.R", 0.06, 4.5, "coxa_d", 46, 8],
]
## os pes nao sao filhos das canelas neste esqueleto, entao vao de carona
const CARONA := {"Foot.L": "canela_e", "PT.L": "canela_e", "Foot.R": "canela_d", "PT.R": "canela_d"}
const DE_ACERTO := {
	"Head": "cabeca", "Torso": "peito", "Hips": "quadril", "UpperArm.L": "braco_e", "UpperArm.R": "braco_d",
	"UpperLeg.L": "coxa_e", "UpperLeg.R": "coxa_d", "LowerLeg.L": "canela_e", "LowerLeg.R": "canela_d",
}

var corpos := {}
var _sk: Skeleton3D
var _seguir: Array = []
var _idade := 0.0

func soltar(b: Boneco, velocidade: Vector3, osso: String, impulso: Vector3) -> void:
	_sk = b.esqueleto
	b.arvore.active = false
	b.mira.active = false
	b.pernas.active = false
	for i: int in (b.mira.poses if b.pose_solta.is_empty() else b.pose_solta):
		_sk.set_bone_global_pose(i, b.mira.poses[i] if b.pose_solta.is_empty() else b.pose_solta[i])
	var poses := {}
	for i in _sk.get_bone_count():
		poses[i] = _sk.get_bone_global_pose(i)
	b._mancha.visible = false
	b.set_process(false)

	var mundo := _sk.global_transform
	var pai_no := b.get_tree().current_scene
	for p: Array in PEDACOS:
		var i := _sk.find_bone(p[1])
		var xf: Transform3D = (mundo * (poses[i] as Transform3D)).orthonormalized()
		var ponta: Vector3
		if p[2] == "":
			ponta = xf.origin + xf.basis.y * 0.22
		else:
			ponta = mundo * (poses[_sk.find_bone(p[2])] as Transform3D).origin
		var dir := (ponta - xf.origin).normalized()
		var comp := xf.origin.distance_to(ponta)
		var rb := RigidBody3D.new()
		rb.mass = p[4]
		rb.collision_layer = 1 << 4
		rb.collision_mask = 1
		rb.angular_damp = 2.2
		rb.linear_damp = 0.12
		rb.continuous_cd = p[0] in ["quadril", "peito", "cabeca"]
		var fis := PhysicsMaterial.new()
		fis.friction = 0.9
		rb.physics_material_override = fis
		var forma := CollisionShape3D.new()
		var cap := CapsuleShape3D.new()
		cap.radius = p[3]
		cap.height = maxf(comp + p[3] * 0.8, p[3] * 2.05)
		forma.shape = cap
		rb.add_child(forma)
		rb.set_meta("carne", true)
		pai_no.add_child(rb)
		rb.global_transform = Transform3D(Basis(ModMira.arco(Vector3.UP, dir)), (xf.origin + ponta) * 0.5)
		rb.reset_physics_interpolation()
		rb.linear_velocity = velocidade
		corpos[p[0]] = rb
		_seguir.append([i, rb, rb.global_transform.affine_inverse() * xf])
		if p[5] != "":
			var j := ConeTwistJoint3D.new()
			pai_no.add_child(j)
			# o eixo do cone e o X da junta
			j.global_transform = Transform3D(Basis(ModMira.arco(Vector3.RIGHT, dir)), xf.origin)
			j.set_param(ConeTwistJoint3D.PARAM_SWING_SPAN, deg_to_rad(p[6]))
			j.set_param(ConeTwistJoint3D.PARAM_TWIST_SPAN, deg_to_rad(p[7]))
			j.node_a = j.get_path_to(corpos[p[5]])
			j.node_b = j.get_path_to(rb)
			rb.set_meta("junta", j)
	for n: String in CARONA:
		var i := _sk.find_bone(n)
		if i >= 0:
			var rb: RigidBody3D = corpos[CARONA[n]]
			_seguir.append([i, rb, rb.global_transform.affine_inverse() * (mundo * (poses[i] as Transform3D))])
	var alvo: RigidBody3D = corpos[DE_ACERTO.get(osso, "peito")]
	alvo.apply_impulse(impulso * clampf(alvo.mass / 14.0, 0.35, 1.0))
	(corpos["peito"] as RigidBody3D).apply_central_impulse(impulso * 0.8)
	(corpos["quadril"] as RigidBody3D).apply_central_impulse(impulso * 0.35)

## Tiro na testa: a cabeca vai embora, o pescoco esguicha e o sangue fica na parede
func estourar_cabeca(dir: Vector3) -> void:
	var peito: RigidBody3D = corpos.get("peito")
	var cabeca: RigidBody3D = corpos.get("cabeca")
	if peito == null or cabeca == null:
		return
	var i := _sk.find_bone("Head")
	for s: Array in _seguir:
		if s[0] == i:
			s[2] = (s[2] as Transform3D) * Transform3D(Basis.from_scale(Vector3.ONE * 0.015), Vector3(0, -0.015, 0))
	var toco := MeshInstance3D.new()
	var e := SphereMesh.new()
	e.radius = 0.062
	e.height = 0.075
	e.radial_segments = 12
	e.rings = 6
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.20, 0.008, 0.006)
	m.roughness = 0.18
	m.emission_enabled = true
	m.emission = Color(0.12, 0.003, 0.002)
	e.material = m
	toco.mesh = e
	peito.add_child(toco)
	toco.global_position = (cabeca.global_transform * (Vector3.DOWN * 0.10))
	Efeitos.cabeca(cabeca.global_position, dir, toco)

func _process(delta: float) -> void:
	_idade += delta
	var inv := _sk.global_transform.affine_inverse()
	for s: Array in _seguir:
		var rb: RigidBody3D = s[1]
		if is_instance_valid(rb):
			_sk.set_bone_global_pose(s[0], inv * (rb.get_global_transform_interpolated() * (s[2] as Transform3D)))
	if _idade > 9.0:
		# parou de cair faz tempo: congela no lugar e tira da fisica
		for n: String in corpos:
			var rb: RigidBody3D = corpos[n]
			rb.freeze = true
		set_process(false)

func limpar() -> void:
	for n: String in corpos:
		var rb: RigidBody3D = corpos[n]
		if is_instance_valid(rb):
			if rb.has_meta("junta"):
				(rb.get_meta("junta") as Node).queue_free()
			rb.queue_free()
	corpos.clear()
	set_process(false)
