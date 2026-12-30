class_name ModBracos
extends SkeletonModifier3D
## Os bracos no pulo. Quem pula joga os dois pra tras, sobe com eles e cai de braco aberto pra se equilibrar.
## Vem antes da mira: a mao que segura a arma continua mandada por ela.

var peso := 0.0
var t := 0.0                  ## ponto do clipe do pulo, em segundos
## [tempo, braco (fora, cima, frente), antebraco (fora, cima, frente)]
const POSES := [
	[0.24, Vector3(0.28, -1.0, -0.50), Vector3(0.20, -0.95, -0.02)],
	[0.60, Vector3(0.42, -0.90, 0.35), Vector3(0.28, -0.25, 0.90)],
	[0.95, Vector3(0.62, -0.80, 0.10), Vector3(0.55, -0.20, 0.72)],
	[1.27, Vector3(0.60, -0.85, 0.0), Vector3(0.50, -0.45, 0.66)],
	[1.50, Vector3(0.40, -0.95, 0.08), Vector3(0.26, -0.65, 0.68)],
	[1.80, Vector3(0.20, -1.0, 0.0), Vector3(0.15, -0.94, 0.28)],
]
var _b: Array = []

func _process_modification_with_delta(_delta: float) -> void:
	var sk := get_skeleton()
	if sk and peso > 0.005:
		_posar(sk, POSES, t, peso)

func _posar(sk: Skeleton3D, tabela: Array, quando: float, forca: float) -> void:
	if _b.is_empty():
		for s: String in ["L", "R"]:
			_b.append([sk.find_bone("UpperArm." + s), sk.find_bone("LowerArm." + s), 1.0 if s == "L" else -1.0])
	var h := sk.get_bone_global_pose(sk.find_bone("Hips"))
	var frente := h.basis.x.cross(Vector3.UP).normalized()
	var fora := Vector3.UP.cross(frente)
	var i := 0
	while i < tabela.size() - 2 and quando > tabela[i + 1][0]:
		i += 1
	var u := smoothstep(float(tabela[i][0]), float(tabela[i + 1][0]), quando)
	for q: Array in _b:
		for k in 2:
			var d: Vector3 = (tabela[i][k + 1] as Vector3).normalized().slerp((tabela[i + 1][k + 1] as Vector3).normalized(), u)
			var para := (fora * d.x * float(q[2]) + Vector3.UP * d.y + frente * d.z).normalized()
			var g := sk.get_bone_global_pose(q[k])
			var de := g.basis.y.normalized()
			g.basis = Basis(Quaternion.IDENTITY.slerp(ModMira.arco(de, para), forca)) * g.basis
			sk.set_bone_global_pose(q[k], g)
