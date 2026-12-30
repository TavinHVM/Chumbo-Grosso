class_name Espelho
extends Node
## Reflexo planar: uma segunda camera de ponta-cabeca embaixo do chao (y = 0).
## O piso do bar e o asfalto estao no mesmo plano, entao um espelho so serve pros dois.

const CAMADA_CHAO := 1 << 1       ## o que esta nesta camada visual nao aparece no reflexo

var principal: Camera3D
var _vista: SubViewport
var _camera: Camera3D

func ligar(cam: Camera3D) -> void:
	principal = cam
	process_priority = 200
	_vista = SubViewport.new()
	_vista.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	# sombra no reflexo ninguem nota, e cada vista com atlas proprio refaz todas as sombras da cena
	_vista.positional_shadow_atlas_size = 0
	_vista.use_hdr_2d = Grafico.forte
	_vista.msaa_3d = Viewport.MSAA_DISABLED
	add_child(_vista)
	_camera = Camera3D.new()
	_camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_camera.cull_mask = 0xFFFFF & ~CAMADA_CHAO
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color("070a12")
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("8296b8")
	e.ambient_light_energy = 0.5
	e.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	_camera.environment = e
	_vista.add_child(_camera)
	_camera.make_current()
	RenderingServer.global_shader_parameter_set("espelho", _vista.get_texture())
	mudar()

func mudar() -> void:
	var ligado := Grafico.reflexo
	_vista.render_target_update_mode = SubViewport.UPDATE_ALWAYS if ligado else SubViewport.UPDATE_DISABLED
	RenderingServer.global_shader_parameter_set("espelho_forca", 1.0 if ligado else 0.0)

func _process(_delta: float) -> void:
	if not Grafico.reflexo or not is_instance_valid(principal):
		return
	var t := Vector2i(get_viewport().get_visible_rect().size * Grafico.escala_reflexo)
	# o espelho e o chao do terreo: de outro andar ninguem ve, e ele desenhava a fase inteira de novo a cada quadro
	var perto := principal.global_position.y > 0.05 and principal.global_position.y < 5.7
	var modo := SubViewport.UPDATE_ALWAYS if perto else SubViewport.UPDATE_DISABLED
	if _vista.render_target_update_mode != modo:
		_vista.render_target_update_mode = modo
		RenderingServer.global_shader_parameter_set("espelho_forca", 1.0 if perto else 0.0)
	if not perto:
		return
	if _vista.size != t:
		_vista.size = t
	var x := principal.global_transform
	var r := x.basis.get_euler()
	_camera.global_transform = Transform3D(Basis.from_euler(Vector3(-r.x, r.y, -r.z)), Vector3(x.origin.x, -x.origin.y, x.origin.z))
	_camera.fov = principal.fov
	_camera.near = principal.near
	_camera.far = 45.0
