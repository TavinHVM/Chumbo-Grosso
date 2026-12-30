class_name Expressao
extends RefCounted
## Duas formas de expressão criadas em memória no molde do rosto.
## A pele, os dentes e a parte interna do lábio têm costuras no mapa de textura.

static var _moldes := {}
var _cabeca: MeshInstance3D
var _pelos: MeshInstance3D      ## barba e cilio acompanham a boca e a palpebra, quando o modelo traz as formas
var _i_pisca := 0
var _i_fala := 1
var _proxima := 0.0
var _falta := 0.0
var _grita := false
var _dublado := false
var _ritmo := 0.0
var _abertura := 0.0
var _palpebra := 0.0
var _sorte := RandomNumberGenerator.new()

func preparar(m: MeshInstance3D, mulher: bool) -> void:
	if m.mesh.get_surface_count() != 1:
		return
	if m.mesh.get_blend_shape_count() > 0:
		# Cabeca feita em ferramentas/cara: as formas ja vem no arquivo, na medida daquele rosto.
		_i_pisca = m.find_blend_shape_by_name("Pisca")
		_i_fala = m.find_blend_shape_by_name("Fala")
		if _i_pisca < 0 or _i_fala < 0:
			return
		_cabeca = m
		_sorte.seed = m.get_instance_id()
		_proxima = _sorte.randf_range(0.6, 4.8)
		return
	var chave := m.mesh.get_rid().get_id()
	if not _moldes.has(chave):
		_moldes[chave] = _modelar(m.mesh, mulher)
	if _moldes[chave] == null:
		return
	_cabeca = m
	m.mesh = _moldes[chave]
	_sorte.seed = m.get_instance_id()
	_proxima = _sorte.randf_range(0.6, 4.8)

static func _forma(dados: Array, movimento: PackedVector3Array) -> Array:
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	# O formato de normal compactada não representa o vetor zero.
	# Repete a base nos alvos e desloca somente os pontos.
	var pontos: PackedVector3Array = dados[Mesh.ARRAY_VERTEX].duplicate()
	for i in pontos.size():
		pontos[i] += movimento[i]
	a[Mesh.ARRAY_VERTEX] = pontos
	a[Mesh.ARRAY_NORMAL] = dados[Mesh.ARRAY_NORMAL]
	a[Mesh.ARRAY_TANGENT] = dados[Mesh.ARRAY_TANGENT]
	return a

static func _modelar(original: Mesh, mulher: bool) -> ArrayMesh:
	var dados := original.surface_get_arrays(0)
	var pontos: PackedVector3Array = dados[Mesh.ARRAY_VERTEX]
	var uv: PackedVector2Array = dados[Mesh.ARRAY_TEX_UV]
	if uv.size() != pontos.size():
		return null
	var pisca := PackedVector3Array()
	var fala := PackedVector3Array()
	pisca.resize(pontos.size())
	fala.resize(pontos.size())
	var boca := Vector3.ZERO
	var melhor := 0.004
	# A costura no centro da boca dá a altura específica de cada cabeça.
	for i in pontos.size():
		var d := uv[i].distance_to(Vector2(0.5, 0.40373))
		if d < melhor:
			melhor = d
			boca = pontos[i]
	if boca == Vector3.ZERO:
		return null
	var olho := Vector2(0.066, 0.284) if mulher else Vector2(0.069, 0.284)
	var emenda := {}
	for i in pontos.size():
		var p := pontos[i]
		var q := Vector2(absf(uv[i].x-0.5), uv[i].y)
		var u := absf(q.x-olho.x)
		var v := q.y-olho.y
		if u < 0.04 and absf(v) < 0.038 and absf(p.x) < 0.06:
			var canto := 1.0 - smoothstep(0.011, 0.034, u)
			var acima := smoothstep(-0.035, -0.011, v)
			var abaixo := 1.0 - smoothstep(0.010, 0.031, v)
			var peso := canto * acima * abaixo
			var cima := 1.0 - smoothstep(-0.006, 0.006, v)
			pisca[i] = Vector3(0, lerpf(0.0022, -0.0093, cima), 0.0028) * peso
		if q.x < 0.129 and q.y > 0.366 and q.y < 0.541:
			var largura := 1.0 - smoothstep(0.008, 0.050, absf(p.x))
			var linha := 0.40349 + 0.0014 * smoothstep(0.015, 0.036, q.x)
			var inferior := 1.0 if q.y > linha else 0.0
			var queixo := 1.0 - smoothstep(0.037, 0.073, boca.y-p.y)
			var desloca := lerpf(0.0014 * smoothstep(0.378, 0.401, q.y), -0.0108, inferior)
			fala[i] = Vector3(0, desloca, desloca*0.19)*largura*queixo
			emenda[p] = fala[i]
	for i in pontos.size():
		var p := pontos[i]
		if emenda.has(p):
			fala[i] = emenda[p]
		elif uv[i].y > 0.69 and uv[i].x < 0.202 and p.y <= boca.y and absf(p.x) < 0.045:
			fala[i] = Vector3(0, -0.009, -0.0017)*(1.0-smoothstep(0.018,0.039,absf(p.x)))
	var m := ArrayMesh.new()
	m.blend_shape_mode = Mesh.BLEND_SHAPE_MODE_NORMALIZED
	m.add_blend_shape("Pisca")
	m.add_blend_shape("Fala")
	var flags: int = Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS if dados[Mesh.ARRAY_BONES].size() == pontos.size()*8 else 0
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, dados, [_forma(dados,pisca), _forma(dados,fala)], {}, flags)
	m.surface_set_material(0, original.surface_get_material(0))
	return m

## Placas de barba, sobrancelha e cilio com as mesmas formas da cabeca
func acompanhar(m: MeshInstance3D) -> void:
	if m.mesh.get_blend_shape_count() > 0:
		_pelos = m

func _forma_em(nome: String, i: int, q: float) -> void:
	_cabeca.set_blend_shape_value(i, q)
	if _pelos:
		var j := _pelos.find_blend_shape_by_name(nome)
		if j >= 0:
			_pelos.set_blend_shape_value(j, q)

## Expressao extra que alguns modelos trazem ("sorriso"). q de 0 a 1. Devolve falso se o modelo nao tem
func cara(nome: String, q: float) -> bool:
	if _cabeca == null:
		return false
	var i := _cabeca.find_blend_shape_by_name(nome)
	if i < 0:
		return false
	_forma_em(nome, i, clampf(q, 0.0, 1.0))
	return true

## grita: o som sai do lugar dele, nao do canal da dublagem
func falar(segundos: float, grita := false) -> void:
	_falta = segundos
	_grita = grita
	_dublado = false
	_ritmo = 0.0

func atualizar(d: float) -> void:
	if _cabeca == null:
		return
	_proxima -= d
	if _proxima < -0.19:
		_proxima = _sorte.randf_range(2.2, 6.3)
	var olho := smoothstep(0.0, 0.066, -_proxima) * (1.0-smoothstep(0.085, 0.19, -_proxima))
	if olho != _palpebra:
		_forma_em("Pisca", _i_pisca, olho)
		_palpebra = olho
	if _falta <= 0.0 and _abertura == 0.0:
		return
	_falta -= d
	_ritmo += d
	var silaba := 0.46 + 0.32*sin(24.1*_ritmo) + 0.19*sin(42.3*_ritmo) + 0.09*sin(9.1*_ritmo)
	var meta := clampf(silaba, 0.0, 0.80) * smoothstep(0.0, 0.11, _falta)
	# com dublagem a boca segue o volume do audio, e um pouco da silaba inventada pra nao virar tampa abrindo e fechando
	var som := Som.boca_da_voz() if _falta > 0.0 and not _grita else -1.0
	if som < 0.0 and _dublado:
		_falta = 0.0         # o audio acabou: boca fechada, mesmo com o tempo lento
		meta = 0.0
	if som >= 0.0:
		_dublado = true
		meta = som * (0.62 + 0.38 * clampf(silaba, 0.0, 1.0))
	_abertura = move_toward(_abertura, meta, d * (14.0 if som >= 0.0 else 9.0))
	_forma_em("Fala", _i_fala, _abertura)
