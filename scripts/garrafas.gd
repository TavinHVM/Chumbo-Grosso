class_name Garrafas
extends Node3D
## Todas as garrafas do bar em poucas chamadas de desenho. Cada uma continua quebrando sozinha.

const CORES := {
	"cerveja": [Color("3a1d08"), Color("2c1606"), Color("1d3315")], "cachaca": [Color("a8b0a4"), Color("9a7030"), Color("b8b6a6")],
	"bojuda": [Color("5a1414"), Color("2a4a30"), Color("6b4210")], "conhaque": [Color("6a3410"), Color("4a2208")], "garrafao": [Color("33402a"), Color("8a8c7c")],
}
const TAMANHO := {"cerveja": Vector2(0.038, 0.277), "cachaca": Vector2(0.042, 0.327), "bojuda": Vector2(0.058, 0.257), "conhaque": Vector2(0.05, 0.262), "garrafao": Vector2(0.088, 0.337)}
const ROTULOS := [Color("c9bd98"), Color("a53a28"), Color("d8d2c0"), Color("3f5a44"), Color("b98e3a")]

var _lista := {}

func por(tipo: String, pos: Vector3) -> void:
	if not _lista.has(tipo):
		_lista[tipo] = []
	_lista[tipo].append(pos)

## Chamar depois de por todas
func fechar() -> void:
	var vidro := StandardMaterial3D.new()
	vidro.vertex_color_use_as_albedo = true
	vidro.vertex_color_is_srgb = true
	vidro.roughness = 0.12
	Obra.verniz(vidro, 1.0, 0.04)
	var papel := StandardMaterial3D.new()
	papel.vertex_color_use_as_albedo = true
	papel.vertex_color_is_srgb = true
	papel.roughness = 0.8
	for tipo: String in _lista:
		var ps: Array = _lista[tipo]
		var mms: Array[MultiMesh] = []
		for p: Array in Cenario.peca("garrafa_" + tipo):
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_colors = true
			mm.mesh = _sem_cor(p[0])
			mm.instance_count = ps.size()
			var mi := MultiMeshInstance3D.new()
			mi.multimesh = mm
			mi.material_override = papel if p[1] == "rotulo" else vidro
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(mi)
			mms.append(mm)
			for i in ps.size():
				mm.set_instance_color(i, ROTULOS.pick_random() if p[1] == "rotulo" else CORES[tipo].pick_random())
		var t: Vector2 = TAMANHO[tipo]
		for i in ps.size():
			var xf := Transform3D(Basis(Vector3.UP, randf() * TAU), ps[i])
			for mm in mms:
				mm.set_instance_transform(i, xf)
			var g := Quebravel.new()
			g.cor = (CORES[tipo][0] as Color).lightened(0.2)
			g.position = ps[i]
			add_child(g)
			Obra.colisor(g, Vector3(t.x * 2.0, t.y, t.x * 2.0), Vector3(0, t.y * 0.5, 0))
			g.quebrou.connect(func() -> void:
				for mm in mms:
					mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), Vector3(0, -50, 0))))

## A cor de cada garrafa vem da instancia, entao tira a cor assada da malha
func _sem_cor(m: Mesh) -> ArrayMesh:
	var a := m.surface_get_arrays(0)
	a[Mesh.ARRAY_COLOR] = null
	var n := ArrayMesh.new()
	n.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return n
