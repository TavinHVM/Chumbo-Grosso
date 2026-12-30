class_name ModBracos
extends SkeletonModifier3D
## Os bracos no pulo. Quem pula joga os dois pra tras, sobe com eles e cai de braco aberto pra se equilibrar.
## Vem antes da mira: a mao que segura a arma continua mandada por ela.

var peso := 0.0
var t := 0.0                  ## ponto do clipe do pulo, em segundos
## [tempo, braco (fora, cima, frente), antebraco (fora, cima, frente)]
const POSES := [
	[0.24, Vector3(0.30, -1.0, -0.55), Vector3(0.22, -0.95, -0.05)],
	[0.60, Vector3(0.55, -0.80, 0.45), Vector3(0.35, -0.10, 0.90)],
	[0.95, Vector3(0.90, -0.50, 0.12), Vector3(0.70, 0.05, 0.62)],
	[1.27, Vector3(0.85, -0.62, 0.02), Vector3(0.62, -0.35, 0.60)],
	[1.50, Vector3(0.48, -0.90, 0.10), Vector3(0.28, -0.60, 0.70)],
	[1.80, Vector3(0.22, -1.0, 0.0), Vector3(0.16, -0.92, 0.32)],
]
var _b: Array = []

func _process_modification_with_delta(_delta: float) -> void:
	var sk := get_skeleton()
	if sk == null or peso < 0.005:
		return
	if _b.is_empty():
		for s: String in ["L", "R"]:
			_b.append([sk.find_bone("UpperArm." + s), sk.find_bone("LowerArm." + s), 1.0 if s == "L" else -1.0])
	var h := sk.get_bone_global_pose(sk.find_bone("Hips"))
	var frente := h.basis.x.cross(Vector3.UP).normalized()
	var fora := Vector3.UP.cross(frente)
	var i := 0
	while i < POSES.size() - 2 and t > POSES[i + 1][0]:
		i += 1
	var u := smoothstep(float(POSES[i][0]), float(POSES[i + 1][0]), t)
	for q: Array in _b:
		for k in 2:
			var d: Vector3 = (POSES[i][k + 1] as Vector3).normalized().slerp((POSES[i + 1][k + 1] as Vector3).normalized(), u)
			var para := (fora * d.x * float(q[2]) + Vector3.UP * d.y + frente * d.z).normalized()
			var g := sk.get_bone_global_pose(q[k])
			var de := g.basis.y.normalized()
			g.basis = Basis(Quaternion.IDENTITY.slerp(ModMira.arco(de, para), peso)) * g.basis
			sk.set_bone_global_pose(q[k], g)
