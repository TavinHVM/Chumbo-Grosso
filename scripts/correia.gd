class_name Correia
## Bandoleira: a correia que cruza o peito do ombro direito ate o quadril esquerdo e segura a arma comprida nas costas.
## Nasce da propria roupa: corta o corpo num plano inclinado, pega a beirada de fora e dobra junto com o pano.

const LARGURA := 0.042
const FOLGA := 0.007
const VOLTAS := 72
static var _feitas := {}          ## por boneco: [malha, fundo das costas]
static var _couro: StandardMaterial3D

static func material() -> StandardMaterial3D:
	if _couro == null:
		_couro = StandardMaterial3D.new()
		_couro.albedo_texture = load("res://assets/texturas/correia.png")
		_couro.roughness = 0.62
		_couro.cull_mode = BaseMaterial3D.CULL_DISABLED
		_couro.vertex_color_use_as_albedo = true
	return _couro

## Devolve [ArrayMesh, z das costas]. Vazio se o corpo nao deixou medir
static func de(nome: String, corpo: MeshInstance3D, sk: Skeleton3D) -> Array:
	if _feitas.has(nome):
		return _feitas[nome]
	var a := corpo.mesh.surface_get_arrays(0)
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	var bo: PackedInt32Array = a[Mesh.ARRAY_BONES]
	var pe: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]
	var por := bo.size() / v.size()
	var braco := {}
	for i in corpo.skin.get_bind_count():
		var o := corpo.skin.get_bind_bone(i)
		var n := String(corpo.skin.get_bind_name(i)) if o < 0 else sk.get_bone_name(o)
		if "Arm" in n or "Wrist" in n or n.right(2) in [".L", ".R"] and not ("Leg" in n or "Shoulder" in n or "Foot" in n):
			braco[i] = true
	var fora := PackedByteArray()
	fora.resize(v.size())
	for i in v.size():
		var m := 0.0
		for k in por:
			if braco.has(bo[i * por + k]):
				m += pe[i * por + k]
		fora[i] = 1 if m > 0.45 else 0
	var ombro := sk.get_bone_global_rest(sk.find_bone("UpperArm.R")).origin
	var peito := sk.get_bone_global_rest(sk.find_bone("Chest")).origin
	var bacia := sk.get_bone_global_rest(sk.find_bone("Hips")).origin
	var topo := Vector3(ombro.x * 0.52, ombro.y + 0.085, peito.z)
	var baixo := Vector3(-ombro.x * 0.98, bacia.y + 0.075, peito.z + 0.01)
	var ao_longo := (baixo - topo).normalized()
	var n := ao_longo.cross(Vector3(0, 0, 1)).normalized()
	var meio := (topo + baixo) * 0.5
	var metade := topo.distance_to(baixo) * 0.5 + 0.05
	var raio := PackedFloat32Array()
	raio.resize(VOLTAS)
	raio.fill(-1.0)
	var dono := PackedInt32Array()
	dono.resize(VOLTAS)
	var fundo := 0.0
	for i in v.size():
		if fora[i] == 0 and absf(v[i].x) < 0.13 and v[i].y > peito.y - 0.14 and v[i].y < peito.y + 0.10:
			fundo = minf(fundo, v[i].z)
	for t in range(0, ix.size(), 3):
		var q := [ix[t], ix[t + 1], ix[t + 2]]
		if fora[q[0]] + fora[q[1]] + fora[q[2]] > 0:
			continue
		var d := [(v[q[0]] - meio).dot(n), (v[q[1]] - meio).dot(n), (v[q[2]] - meio).dot(n)]
		if d[0] > 0.0 == (d[1] > 0.0) and d[1] > 0.0 == (d[2] > 0.0):
			continue
		var pts: Array[Vector3] = []
		for e: Array in [[0, 1], [1, 2], [2, 0]]:
			var x: float = d[e[0]]
			var y: float = d[e[1]]
			if x > 0.0 != (y > 0.0):
				pts.append(v[q[e[0]]].lerp(v[q[e[1]]], x / (x - y)))
		if pts.size() < 2:
			continue
		for k in 5:
			var p := pts[0].lerp(pts[1], k / 4.0) - meio
			var s := p.dot(ao_longo)
			if absf(s) > metade:
				continue
			var i := posmod(roundi(atan2(p.z, s) / TAU * VOLTAS), VOLTAS)
			var r := Vector2(s, p.z).length()
			if r > raio[i]:
				raio[i] = r
				dono[i] = q[0] if (v[q[0]] - meio - p).length() < (v[q[1]] - meio - p).length() else q[1]
	# o que faltou copia do vizinho; depois alisa, sempre por fora
	for passo in 6:
		for i in VOLTAS:
			if raio[i] < 0.0:
				for j: int in [posmod(i - 1, VOLTAS), (i + 1) % VOLTAS]:
					if raio[j] > 0.0:
						raio[i] = raio[j]
						dono[i] = dono[j]
	if raio.has(-1.0):
		_feitas[nome] = []
		return []
	for passo in 3:
		var velho := raio.duplicate()
		for i in VOLTAS:
			raio[i] = maxf(velho[i], (velho[posmod(i - 1, VOLTAS)] + velho[i] * 2.0 + velho[(i + 1) % VOLTAS]) * 0.25)
	# cada volta dobrava com o osso do vertice mais perto, e a correia saia em ziguezague no peito: o peso tambem e alisado
	var pesos: Array[Dictionary] = []
	for i in VOLTAS:
		var d := {}
		for m in por:
			var w := pe[dono[i] * por + m]
			if w > 0.0:
				d[bo[dono[i] * por + m]] = d.get(bo[dono[i] * por + m], 0.0) + w
		pesos.append(d)
	for passo in 8:
		var velho_p := pesos.duplicate()
		for i in VOLTAS:
			var d := {}
			for viz: Array in [[posmod(i - 1, VOLTAS), 0.25], [i, 0.5], [(i + 1) % VOLTAS, 0.25]]:
				for o: int in velho_p[viz[0]]:
					d[o] = d.get(o, 0.0) + velho_p[viz[0]][o] * viz[1]
			pesos[i] = d
	var ossos: Array[PackedInt32Array] = []
	var forcas: Array[PackedFloat32Array] = []
	for d in pesos:
		var l := d.keys()
		l.sort_custom(func(x: int, y: int) -> bool: return d[x] > d[y])
		var o4 := PackedInt32Array([0, 0, 0, 0])
		var w4 := PackedFloat32Array([0.0, 0.0, 0.0, 0.0])
		var soma := 0.0
		for m in mini(4, l.size()):
			o4[m] = l[m]
			w4[m] = d[l[m]]
			soma += d[l[m]]
		for m in 4:
			w4[m] /= maxf(soma, 0.0001)
		ossos.append(o4)
		forcas.append(w4)
	var st := {"v": PackedVector3Array(), "n": PackedVector3Array(), "u": PackedVector2Array(), "b": PackedInt32Array(), "w": PackedFloat32Array(), "c": PackedColorArray(), "i": PackedInt32Array()}
	var corre := 0.0
	var antes := Vector3.ZERO
	for i in VOLTAS + 1:
		var j := i % VOLTAS
		var ang := TAU * j / VOLTAS
		var p := meio + ao_longo * cos(ang) * (raio[j] + FOLGA) + Vector3(0, 0, 1) * sin(ang) * (raio[j] + FOLGA)
		var pra_fora := (ao_longo * cos(ang) + Vector3(0, 0, 1) * sin(ang)).normalized()
		if i > 0:
			corre += p.distance_to(antes)
		antes = p
		# quatro pontos na largura: beirada dobrada pra dentro, pra correia ter grossura
		for k in 4:
			var largo: float = [-0.5, -0.44, 0.44, 0.5][k]
			var fundo_k: float = [-0.005, 0.0, 0.0, -0.005][k]
			st["v"].append(p + n * LARGURA * largo + pra_fora * fundo_k)
			st["n"].append((pra_fora + n * [-0.9, -0.15, 0.15, 0.9][k]).normalized())
			st["u"].append(Vector2(corre / LARGURA * 0.25, [0.0, 0.08, 0.92, 1.0][k]))
			st["c"].append(Color.WHITE)
			st["b"].append_array(ossos[j])
			st["w"].append_array(forcas[j])
		if i > 0:
			for k in 3:
				var o := (i - 1) * 4 + k
				st["i"].append_array([o, o + 4, o + 1, o + 1, o + 4, o + 5])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = st["v"]
	arr[Mesh.ARRAY_NORMAL] = st["n"]
	arr[Mesh.ARRAY_TEX_UV] = st["u"]
	arr[Mesh.ARRAY_COLOR] = st["c"]
	arr[Mesh.ARRAY_BONES] = st["b"]
	arr[Mesh.ARRAY_WEIGHTS] = st["w"]
	arr[Mesh.ARRAY_INDEX] = st["i"]
	var malha := ArrayMesh.new()
	malha.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	malha.surface_set_material(0, material())
	_feitas[nome] = [malha, fundo]
	return _feitas[nome]
