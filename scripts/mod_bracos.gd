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
## No chute os bracos sobem pra guarda e abrem na hora que a perna estica. O da frente vai com o ombro contrario ao da perna
const CHUTE := [
	[0.0, Vector3(0.20, -1.0, 0.05), Vector3(0.10, -0.70, 0.70)],
	[0.32, Vector3(0.36, -0.90, 0.22), Vector3(-0.12, 0.45, 0.88)],
	[0.56, Vector3(0.58, -0.80, 0.0), Vector3(0.16, 0.12, 0.96)],
	[0.80, Vector3(0.42, -0.90, 0.12), Vector3(-0.02, 0.32, 0.92)],
	[1.38, Vector3(0.18, -1.0, 0.02), Vector3(0.10, -0.80, 0.55)],
]
var chute := -1.0             ## ponto do clipe do chute; menor que zero, sem chute
var _peso_chute := 0.0
var _b: Array = []

func _process_modification_with_delta(delta: float) -> void:
	var sk := get_skeleton()
	if chute >= 0.0:
		_peso_chute = minf(1.0, _peso_chute + delta * 11.0)
		chute += delta * float(Boneco.RITMOS["chute"][0])
		if chute > 1.12:
			chute = -1.0
	else:
		_peso_chute = maxf(0.0, _peso_chute - delta * 3.4)
	if sk == null:
		return
	if _peso_chute > 0.005:
		_posar(sk, CHUTE, chute if chute >= 0.0 else 1.38, _peso_chute * _peso_chute * (3.0 - 2.0 * _peso_chute), 0.34 * smoothstep(0.2, 0.55, chute) * (1.0 - smoothstep(0.7, 1.1, chute)))
	if peso > 0.005:
		_posar(sk, POSES, t, peso, 0.0)

func _posar(sk: Skeleton3D, tabela: Array, quando: float, forca: float, torto: float) -> void:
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
			var para := (fora * d.x * float(q[2]) + Vector3.UP * d.y + frente * (d.z + torto * float(q[2]))).normalized()
			var g := sk.get_bone_global_pose(q[k])
			var de := g.basis.y.normalized()
			g.basis = Basis(Quaternion.IDENTITY.slerp(ModMira.arco(de, para), forca)) * g.basis
			sk.set_bone_global_pose(q[k], g)
