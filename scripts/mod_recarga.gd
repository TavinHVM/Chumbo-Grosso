class_name ModRecarga
extends SkeletonModifier3D
## Recarga montada na mao: roda depois da mira. A arma vem pro peito e inclina, a esquerda tira o pente velho (que cai de verdade),
## busca outro no cinto, encaixa com um tapa e puxa o ferrolho. Em camera lenta vira um giro: o pente vazio sai voando,
## o novo sobe no ar, o corpo da a volta e a arma apanha ele na descida. Com duas armas, os dois pentes caem juntos, as maos descem
## ate os pentes presos no cinto, encaixam uma de cada vez e soltam os ferrolhos na subida.

signal som(nome: String, volume: float, tom: float)

var mira: ModMira
var boneco: Boneco
var u := 0.0                     ## 0 a 1 dentro da recarga (no tubo, dentro de um cartucho)
var ativa := false
var peso := 0.0
var pausa := false               ## no meio de um rolamento a mao larga tudo
var giro := false                ## a versao de camera lenta
var volta := 0.0                 ## quanto o corpo ja girou, em radianos
var no_ar := false               ## pulando: quem gira e o corpo inteiro (jogador.gd), nao o quadril em pe
var duas := false
var agacha := 0.0
var _tipo := ""
var _ficha: Dictionary = {}
var _antes := 0.0
var _arma_local := Transform3D.IDENTITY
var _solto: Node3D               ## municao na mao ou no ar
var _na_mao := false
var _tapa := 0.0
var _mao := Vector3.ZERO         ## onde a palma esquerda esta
var _vel_velho := Vector3.ZERO

func comecar(tipo: String, com_giro: bool, dupla := false) -> void:
	parar()
	duas = dupla
	_tipo = tipo
	_ficha = Armas.T[tipo]
	giro = com_giro and _ficha["jeito"] == "pente"
	ativa = true
	u = 0.0
	_antes = 0.0
	if _solto:
		_solto.queue_free()
	_solto = null
	if duas:
		return
	_solto = Arma.municao(tipo)
	_solto.visible = false
	get_skeleton().add_child(_solto)

func parar() -> void:
	ativa = false
	no_ar = false
	if is_instance_valid(boneco.pistola_e):
		boneco.pistola_e.mostrar_pente(true)
		boneco.pistola_e.puxado = 0.0
		boneco.pistola_e.aberto = 0.0
	volta = 0.0
	if _solto:
		_solto.queue_free()
		_solto = null
	var a := boneco.pistola
	if is_instance_valid(a):
		a.mostrar_pente(true)
		a.puxado = 0.0
		a.aberto = 0.0

## um cartucho terminou e vem outro
func mais_um() -> void:
	u = 0.0
	_antes = 0.0

func _passou(t: float) -> bool:
	return _antes < t and u >= t

static func _entre(a: float, b: float, x: float) -> float:
	return smoothstep(a, b, x)

## sobe em a, cheio no meio, desce ate b
static func _pulso(a: float, b: float, x: float) -> float:
	return sin(clampf((x - a) / (b - a), 0.0, 1.0) * PI)

func _process(delta: float) -> void:
	peso = move_toward(peso, 1.0 if ativa and not pausa else 0.0, delta * (9.0 if ativa else 5.5))
	_tapa = move_toward(_tapa, 0.0, delta * 7.0)
	agacha = move_toward(agacha, _pulso(0.05, 0.88, u) if ativa and giro and not no_ar else 0.0, delta * 4.0)
	# a volta ocupa quase a recarga toda: comeca devagar, embala no meio e para macio
	volta = TAU * _gira(clampf((u - 0.08) / 0.74, 0.0, 1.0)) if ativa and giro and not no_ar else 0.0
	var a := boneco.pistola
	if not ativa or not is_instance_valid(a):
		return
	if duas:
		_eventos_duas(a)
		_antes = u
		return
	match _ficha["jeito"]:
		"pente":
			var solta := 0.10 if giro else 0.17
			if _passou(solta):
				a.mostrar_pente(false)
				_largar_velho(a)
				som.emit("pente_sai", -4.0, 1.0)
			if giro and _passou(0.34):
				som.emit("vento", -9.0, 1.3)
			if _passou(0.70):
				a.mostrar_pente(true)
				_tapa = 1.0
				som.emit("pente_entra", -1.0, 1.0)
			a.puxado = _entre(0.80, 0.86, u) * (1.0 - _entre(0.885, 0.90, u))
			if _passou(0.82):
				som.emit("ferrolho", -2.0, 1.0)
			if _passou(0.89):
				_tapa = 0.6
				a.recarregou()
		"tambor":
			a.aberto = _entre(0.10, 0.17, u) * (1.0 - _entre(0.80, 0.84, u))
			if _passou(0.11):
				som.emit("pente_sai", -7.0, 1.35)
			if _passou(0.27):
				_tapa = 0.8
				som.emit("cartucho", -5.0, 0.9)
				var t := a.global_transform
				for i in 6:
					Efeitos.capsula(t * Vector3(-0.03, 0.03, -0.03), (-t.basis.x * 0.6 + t.basis.z * randf_range(-0.5, 0.5)).normalized() * 0.5)
			if _passou(0.66):
				_tapa = 0.7
				som.emit("cartucho", -2.0, 0.75)
			if _passou(0.82):
				_tapa = 1.0
				som.emit("pente_entra", -3.0, 1.3)
		"tubo":
			if _passou(0.62):
				_tapa = 0.45
				som.emit("cartucho", -2.0, randf_range(0.94, 1.06))
	_antes = u

static func _gira(x: float) -> float:
	return x * x * x * (x * (x * 6.0 - 15.0) + 10.0)

## Duas armas: direita encaixa em 0.56, esquerda em 0.63
func _eventos_duas(a: Arma) -> void:
	var b := boneco.pistola_e
	if not is_instance_valid(b):
		return
	if _ficha["jeito"] == "tambor":
		a.aberto = _entre(0.06, 0.14, u) * (1.0 - _entre(0.70, 0.75, u))
		b.aberto = _entre(0.06, 0.14, u) * (1.0 - _entre(0.76, 0.81, u))
		if _passou(0.22):
			for t: Transform3D in [a.global_transform, b.global_transform]:
				for i in 6:
					Efeitos.capsula(t * Vector3(-0.03, 0.03, -0.03), (-t.basis.x * 0.6 + t.basis.z * randf_range(-0.5, 0.5)).normalized() * 0.5)
	else:
		if _passou(0.13):
			a.mostrar_pente(false)
			b.mostrar_pente(false)
			_largar_velho(a)
			_largar_velho(b)
		if _passou(0.56):
			a.mostrar_pente(true)
		if _passou(0.63):
			b.mostrar_pente(true)
		a.puxado = 1.0 - _entre(0.845, 0.86, u) if u > 0.10 else 0.0
		b.puxado = 1.0 - _entre(0.885, 0.90, u) if u > 0.10 else 0.0
	if _passou(0.13):
		som.emit("pente_sai", -4.0, 1.0)
	if _passou(0.56):
		_tapa = 1.0
		som.emit("pente_entra", -1.0, 1.0)
	if _passou(0.63):
		_tapa = 1.0
		som.emit("pente_entra", -1.0, 1.08)
	if _passou(0.85):
		a.recarregou()
		b.recarregou()
		som.emit("ferrolho", -4.0, 1.1)

## As duas maos fazem o mesmo caminho, espelhado: vira a arma pra fora e o pente cai, desce ate o cinto, soca, sobe
func _posar_duas(sk: Skeleton3D) -> void:
	var quadril := sk.get_bone_global_pose(sk.find_bone("Hips")).origin
	var alvo := sk.global_transform.affine_inverse() * mira.alvo
	for i in 2:
		var braco: Array[int] = mira._braco if i == 0 else mira._braco_e
		var s := 1.0 if i == 0 else -1.0                      # +1 = direita (x negativo)
		var ombro := sk.get_bone_global_pose(braco[0]).origin
		var dir := (alvo - ombro).normalized()
		dir.y *= 0.3
		dir = dir.normalized()
		var lado := dir.cross(Vector3.UP).normalized() * s      # pra fora do corpo
		var solta := _entre(0.02, 0.12, u) * (1.0 - _entre(0.18, 0.34, u))
		var bate := 0.56 + 0.07 * i
		var baixo := _entre(0.20, 0.44, u) * (1.0 - _entre(bate + 0.05, bate + 0.24, u))
		var soco := _pulso(bate - 0.07, bate + 0.05, u)
		var punho := ombro + dir * 0.36 - Vector3.UP * 0.16 - lado * 0.03
		punho = punho.lerp(quadril + Vector3(-0.245 * s, 0.155, 0.075), baixo)
		punho += lado * 0.09 * solta + Vector3.UP * (0.05 * solta - 0.045 * soco) + Vector3.UP * 0.02 * _entre(0.80, 0.85, u) * (1.0 - _entre(0.88, 0.96, u))
		# cano: na soltura sobe e tomba pra fora; no cinto aponta pra baixo e pra frente; na subida volta reto
		var arfa := 0.55 * solta - 0.85 * baixo + 0.18 * _pulso(0.80, 0.95, u)
		var rola := 0.75 * solta
		var cano_ref := mira._cano_ref if i == 0 else Vector3(-mira._cano_ref.x, mira._cano_ref.y, mira._cano_ref.z)
		var reto := ModMira.arco(cano_ref, dir) * Quaternion(mira._ref[braco[2]] as Basis)
		var eixo := dir.cross(Vector3.UP).normalized()
		var vira := Quaternion(eixo, arfa) * Quaternion(dir, rola * s)
		mira._dois_ossos(sk, braco[0], braco[1], braco[2], punho, -Vector3.UP * 0.55 + lado * 0.8 - dir * 0.55, peso)
		var g := sk.get_bone_global_pose(braco[2])
		g.basis = Basis(Quaternion(g.basis.orthonormalized()).slerp((vira * reto).normalized(), peso))
		sk.set_bone_global_pose(braco[2], g)
	mira.fechar_dedos(sk, peso)
	for q: int in [mira._braco[0], mira._braco[1], mira._braco[2], mira.osso_arma, mira._sup_e, mira._ant_e, mira._braco_e[2], mira._mao_e]:
		mira.poses[q] = sk.get_bone_global_pose(q)

## bomba ou ferrolho no fim do tubo
func fechar() -> void:
	_tapa = 0.8

func _largar_velho(a: Arma) -> void:
	var c := RigidBody3D.new()
	c.collision_layer = 1 << 6
	c.collision_mask = 1
	c.mass = 0.25
	c.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_ON
	var n := Arma.municao(_tipo)
	var meio: Vector3 = _ficha["pente_em"]
	n.position = -meio
	c.add_child(n)
	Obra.colisor(c, Vector3(0.05, 0.12, 0.025), Vector3.ZERO)
	boneco.get_tree().current_scene.add_child(c)
	c.global_transform = a.global_transform * Transform3D(Basis.IDENTITY, meio)
	c.reset_physics_interpolation()
	var b := a.global_transform.basis
	var sai: Vector3 = (b * (_ficha["sai"] as Vector3)).normalized()
	if giro:
		c.linear_velocity = sai * 0.6 + b.z * 2.6 + Vector3.UP * 3.0
		c.angular_velocity = b.x * 14.0 + b.y * 5.0
	else:
		c.linear_velocity = sai * 1.3 - b.z * 0.35
		c.angular_velocity = Vector3(randf_range(-4, 4), randf_range(-4, 4), randf_range(-4, 4))
	c.body_entered.connect(func(_x: Node) -> void:
		if c.linear_velocity.length() > 0.8:
			Som.em("pente_cai", c.global_position, -9.0))
	c.contact_monitor = true
	c.max_contacts_reported = 1
	boneco.get_tree().create_timer(14.0).timeout.connect(c.queue_free)

func _process_modification_with_delta(_delta: float) -> void:
	if peso < 0.002 or boneco == null or not is_instance_valid(boneco.pistola) or _ficha.is_empty():
		return
	var sk := get_skeleton()
	if duas:
		_posar_duas(sk)
		return
	var braco := mira._braco
	var ombro := sk.get_bone_global_pose(braco[0]).origin
	# pra onde a arma apontava antes de mexer
	var alvo := sk.global_transform.affine_inverse() * mira.alvo
	var dir := (alvo - ombro).normalized()
	if giro:
		dir = dir.lerp(Vector3(0, 0, 1), _entre(0.05, 0.2, u) * (1.0 - _entre(0.72, 0.95, u))).normalized()
	dir.y *= 0.45
	dir = dir.normalized()
	var lado := dir.cross(Vector3.UP).normalized()
	var cima := lado.cross(dir).normalized()
	var longa: bool = _ficha["longa"]
	var jeito: String = _ficha["jeito"]
	# ---- a arma: posicao do punho, bico pra cima (arfa) e tombada mostrando a barriga pra esquerda (rola)
	var arfa := 0.30 if longa else 0.46
	var rola := 0.42 if longa else 0.60
	var punho := ombro + dir * (0.23 if longa else 0.33) - cima * (0.20 if longa else 0.13) - lado * (0.02 if longa else 0.13)
	match jeito:
		"pente":
			var bolt := _entre(0.74, 0.80, u) * (1.0 - _entre(0.90, 0.97, u))
			rola = lerpf(rola, -0.12, bolt)
			arfa = lerpf(arfa, 0.12, bolt)
			punho += lado * 0.04 * bolt
			if giro:
				var aberto := _entre(0.02, 0.14, u) * (1.0 - _entre(0.52, 0.68, u))
				punho += (lado * 0.24 + cima * 0.05 - dir * 0.02) * aberto
				rola = lerpf(rola, 1.25, _pulso(0.02, 0.24, u))
				arfa += 0.35 * _pulso(0.05, 0.66, u)
				punho += cima * 0.10 * _entre(0.55, 0.70, u) * (1.0 - _entre(0.72, 0.84, u))
		"tambor":
			var despeja := _entre(0.12, 0.22, u) * (1.0 - _entre(0.32, 0.44, u))
			var enche := _entre(0.38, 0.50, u) * (1.0 - _entre(0.72, 0.80, u))
			var fecha := _pulso(0.76, 0.90, u)
			arfa = 0.35 + 0.95 * despeja - 0.75 * enche
			rola = 0.55 + 0.25 * enche - 1.0 * fecha
			punho += cima * 0.07 * despeja
		"tubo":
			arfa = 0.22 + 0.05 * _pulso(0.4, 0.8, u)
			rola = 0.85
	punho += cima * 0.030 * _tapa + dir * 0.012 * _tapa
	arfa += 0.10 * _tapa
	var vira := Quaternion(lado, arfa) * Quaternion(dir, rola)
	# pulso apontado pra dir, do jeito que a mira faria, e virado por cima
	var reto := ModMira.arco(mira._cano_ref, dir) * Quaternion(mira._ref[braco[2]] as Basis)
	mira._dois_ossos(sk, braco[0], braco[1], braco[2], punho, -cima * 0.85 + lado * 0.6, peso)
	var g := sk.get_bone_global_pose(braco[2])
	g.basis = Basis(Quaternion(g.basis.orthonormalized()).slerp((vira * reto).normalized(), peso))
	sk.set_bone_global_pose(braco[2], g)
	# ---- a mao esquerda
	var w := sk.get_bone_global_pose(mira.osso_arma) * boneco.pistola.transform
	var quadril := sk.get_bone_global_pose(sk.find_bone("Hips"))
	var cinto := quadril.origin + Vector3(0.19, 0.05, 0.07)
	var pega: Vector3 = _ficha["pente_em"]
	var sai: Vector3 = (_ficha["sai"] as Vector3).normalized()
	var no_pente := w * pega
	var fora := w * (pega + sai * (0.09 if jeito == "tambor" else 0.15))
	var apoio := w * (_ficha.get("mao_e", Vector3(0.03, -0.05, -0.02)) as Vector3)
	var trilho: Array
	var na_mao := 0.0            # 1 = a municao acompanha a mao
	var mostra := false
	match jeito:
		"pente":
			var puxa := w * (_ficha["puxa"] as Vector3)
			var atras := w * ((_ficha["puxa"] as Vector3) - Vector3(_ficha.get("curso", 0.036), 0, 0))
			if giro:
				trilho = [[0.0, apoio], [0.10, no_pente], [0.24, cinto], [0.29, cinto], [0.36, ombro + dir * 0.34 + cima * 0.02 - lado * 0.42], [0.62, ombro + dir * 0.30 - cima * 0.12 - lado * 0.46], [0.68, fora], [0.71, no_pente], [0.79, puxa], [0.81, puxa], [0.87, atras], [0.90, atras], [1.0, apoio]]
				mostra = u > 0.27 and u < 0.70
			else:
				trilho = [[0.0, apoio], [0.13, no_pente], [0.17, no_pente], [0.23, fora], [0.40, cinto], [0.45, cinto], [0.62, fora], [0.70, no_pente], [0.73, no_pente], [0.795, puxa], [0.81, puxa], [0.87, atras], [0.90, atras], [1.0, apoio]]
				mostra = u > 0.42 and u < 0.70
		"tambor":
			trilho = [[0.0, apoio], [0.10, w * Vector3(0.03, 0.03, -0.05)], [0.20, w * Vector3(0.09, 0.04, -0.05)], [0.27, w * Vector3(0.05, 0.035, -0.04)], [0.44, cinto], [0.48, cinto], [0.60, fora], [0.66, no_pente], [0.70, no_pente], [0.80, w * Vector3(0.0, 0.03, -0.09)], [1.0, apoio]]
			mostra = u > 0.45 and u < 0.68
		"tubo":
			trilho = [[0.0, no_pente], [0.25, cinto], [0.30, cinto], [0.52, fora], [0.64, no_pente], [1.0, no_pente]]
			mostra = u > 0.27 and u < 0.64
	var onde := apoio
	for i in trilho.size() - 1:
		if u >= trilho[i][0] and u <= trilho[i + 1][0]:
			onde = (trilho[i][1] as Vector3).lerp(trilho[i + 1][1], _entre(trilho[i][0], trilho[i + 1][0], u))
	# a palma fica no ponto; o pulso, um palmo atras dela, vindo da esquerda e de baixo
	var recuo := w.basis.orthonormalized() * Vector3(-0.03, -0.045, -0.055)
	mira._dois_ossos(sk, mira._sup_e, mira._ant_e, mira._pulso_e, onde + recuo, -Vector3.UP * 0.9 - lado * 0.7, peso)
	mira.fechar_dedos(sk, peso * (0.85 if mostra or jeito != "tambor" and u < 0.24 or u > 0.78 else 0.35))
	if _solto:
		_solto.visible = mostra and peso > 0.5
		var b := w.basis.orthonormalized()
		# longe da arma, a municao vai na palma de verdade; perto dela, no trilho do encaixe
		var palma := sk.get_bone_global_pose(mira._mao_e)
		var perto := 1.0 - smoothstep(0.02, 0.22, onde.distance_to(fora))
		var p := (palma * Vector3(0, 0.05, 0)).lerp(onde, perto)
		if giro and u > 0.34 and u < 0.68:
			# no ar: sobe, da duas voltas e cai na boca da arma
			var k := (u - 0.34) / 0.34
			p = (ombro + dir * 0.34 + cima * 0.02 - lado * 0.42).lerp(fora, k) + Vector3.UP * 4.0 * 0.40 * k * (1.0 - k)
			# desconta a volta do corpo no comeco e no fim: o pente sobe reto enquanto ele gira
			b = Basis(lado, TAU * 2.0 * k) * b
		_solto.transform = Transform3D(b, p - b * pega)
		if jeito == "tubo":
			_solto.transform = Transform3D(b, p)
	for q: int in [braco[0], braco[1], braco[2], mira.osso_arma, mira._sup_e, mira._ant_e, mira._braco_e[2], mira._mao_e]:
		mira.poses[q] = sk.get_bone_global_pose(q)
