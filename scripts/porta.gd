class_name Porta
extends AnimatableBody3D
## Porta de dobradica com fisica: abre porque alguem encosta, no embalo de quem passa, e fica onde parou.
## Fechada ou aberta, segura bala e tapa a vista. Trancada so abre quando a fase manda.

signal abriu

const LIMITE := 1.92
const CORPO := 0.34              ## raio de quem empurra, ja com a folga

var peca := "porta_verde"
var arquivo := "estacao_pecas"
var larg := 1.12
var alto := 2.18
var trancada := false
var angulo := 0.0
var _vel := 0.0
var _aberta := false
var _base := 0.0
var _lado := {}                  ## de que lado da folha cada um estava
var _calada := 0.0
var _entalado := 0.0             ## ha quanto tempo o jogador empurra a folha e nao sai do lugar
var _cede := 0.0                 ## tempo em que a folha sai da frente, sem colisao
var _onde := Vector3.ZERO

func _ready() -> void:
	sync_to_physics = false
	collision_layer = 1
	_base = rotation.y
	Cenario.por_peca(self, peca, Transform3D.IDENTITY, arquivo)
	Obra.colisor(self, Vector3(larg, alto, 0.06), Vector3(larg * 0.5, alto * 0.5, 0))

func _physics_process(d: float) -> void:
	_calada -= d
	if trancada:
		return
	if _cede > 0.0:
		_cede -= d
		if _cede <= 0.0:
			collision_layer = 1
	var antes := angulo
	var mexe := false
	for n: Node3D in [] if _cede > 0.0 else get_tree().get_nodes_in_group("abre_porta") + get_tree().get_nodes_in_group("capangas"):
		if n is Capanga and (n as Capanga).estado == Capanga.Estado.FOLGADO:
			continue
		var p := (n.global_position - global_position).rotated(Vector3.UP, -_base)
		var longe := Vector2(p.x, p.z).length()
		if absf(p.y) > 1.6 or longe > larg + 0.4 or longe < 0.05:
			_lado.erase(n.get_instance_id())
			continue
		# angulo de quem encosta, medido em volta da dobradica do mesmo jeito que a folha
		var dele := atan2(-p.z, p.x)
		var dif := wrapf(dele - angulo, -PI, PI)
		var id := n.get_instance_id()
		var corre := 0.0
		if n is CharacterBody3D:
			corre = Vector2((n as CharacterBody3D).velocity.x, (n as CharacterBody3D).velocity.z).length()
		var folga := asin(clampf((CORPO + 0.02 * corre) / maxf(longe, CORPO + 0.02 * corre), 0.0, 1.0))
		if not _lado.has(id) or absf(dif) > folga * 1.3:
			_lado[id] = signf(dif) if dif != 0.0 else 1.0
		var lado: float = _lado[id]
		if dif * lado < folga and absf(dif) < 1.7:
			angulo = clampf(dele - lado * folga, -LIMITE, LIMITE)
			mexe = true
		# espremido entre a folha e a parede: depois de um instante a porta cede e gira pro outro lado dele
		if n is Jogador and _cede <= 0.0 and absf(dif) < folga * 1.6:
			var parado := n.global_position.distance_to(_onde) < 0.35 * d
			_onde = n.global_position
			_entalado = _entalado + d if parado and Input.get_vector("esquerda", "direita", "frente", "tras").length() > 0.3 else 0.0
			if _entalado > 0.45:
				_entalado = 0.0
				_cede = 0.6
				collision_layer = 0
				_vel = signf(dif) * 6.5
				mexe = false
	if mexe:
		_vel = clampf((angulo - antes) / d, -9.0, 9.0) * 0.55
	elif absf(_vel) > 0.02:
		angulo += _vel * d
		_vel *= exp(-2.4 * d)
		if absf(angulo) > LIMITE:
			angulo = clampf(angulo, -LIMITE, LIMITE)
			if absf(_vel) > 1.6:
				Som.em("porta_bate", global_position + Vector3.UP, -7.0, 1.1)
			_vel *= -0.22
	if angulo == antes:
		return
	if absf(_vel) > 0.7 and _calada <= 0.0:
		_calada = 1.4
		Som.em("porta" if absf(antes) < 0.15 else "porta_range", global_position + Vector3.UP, -5.0, randf_range(0.92, 1.08))
	rotation.y = _base + angulo
	if not _aberta and absf(angulo) > 0.35:
		_aberta = true
		abriu.emit()

## A fase abre sozinha (alguem que sai de la, um chute)
func abrir(de: Vector3) -> void:
	trancada = false
	var z := (de - global_position).rotated(Vector3.UP, -_base).z
	_vel = (1.0 if z >= 0.0 else -1.0) * 5.2

## Bala na folha: marca, e a porta balanca
func levar_bala(onde: Vector3, dir: Vector3) -> bool:
	var frente := global_basis.z
	Efeitos.parede(onde, frente * (-1.0 if frente.dot(dir) > 0.0 else 1.0), false, self)
	if not trancada and absf(angulo) > 0.05:
		_vel += -frente.dot(dir) * 0.8 * clampf(global_position.distance_to(onde), 0.2, 1.1)
	return true
