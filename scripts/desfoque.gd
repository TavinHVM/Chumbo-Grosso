@tool
class_name Desfoque
extends CompositorEffect
## Desfoque de movimento por pixel, usando o mapa de velocidade que o Godot ja calcula.
## So existe no renderizador forte. O personagem fica nitido porque ele anda junto com a camera.

const ARQUIVO := "res://shaders/desfoque.glsl"

var forca := 0.55
var _rd: RenderingDevice
var _shader: RID
var _tubo: RID
var _amostra: RID

func _init() -> void:
	effect_callback_type = EFFECT_CALLBACK_TYPE_POST_TRANSPARENT
	needs_motion_vectors = true
	RenderingServer.call_on_render_thread(_iniciar)

func _iniciar() -> void:
	_rd = RenderingServer.get_rendering_device()
	if _rd == null:
		return
	var spirv: RDShaderSPIRV = (load(ARQUIVO) as RDShaderFile).get_spirv()
	if spirv.compile_error_compute != "":
		push_error(spirv.compile_error_compute)
		return
	_shader = _rd.shader_create_from_spirv(spirv)
	_tubo = _rd.compute_pipeline_create(_shader)
	var s := RDSamplerState.new()
	s.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	s.mag_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	_amostra = _rd.sampler_create(s)

func _notification(o: int) -> void:
	if o == NOTIFICATION_PREDELETE and _rd:
		if _shader.is_valid():
			_rd.free_rid(_shader)
		if _amostra.is_valid():
			_rd.free_rid(_amostra)

func _render_callback(_tipo: int, dados: RenderData) -> void:
	if _rd == null or not _tubo.is_valid():
		return
	var b := dados.get_render_scene_buffers() as RenderSceneBuffersRD
	if b == null:
		return
	var t := b.get_internal_size()
	if t.x == 0 or t.y == 0:
		return
	if not b.has_texture(&"chumbo", &"copia"):
		var uso := RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_STORAGE_BIT
		b.create_texture(&"chumbo", &"copia", RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT, uso, RenderingDevice.TEXTURE_SAMPLES_1, t, 1, 1, true, false)
	for v in b.get_view_count():
		var cor := b.get_color_layer(v)
		var copia := b.get_texture_slice(&"chumbo", &"copia", v, 0, 1, 1)
		var vel := b.get_velocity_layer(v)
		var prof := b.get_depth_layer(v)
		if not vel.is_valid():
			return
		_passar(cor, vel, prof, copia, t, 0.0)
		_passar(copia, vel, prof, cor, t, 1.0)

func _passar(de: RID, vel: RID, prof: RID, para: RID, t: Vector2i, copiar: float) -> void:
	var us: Array[RDUniform] = []
	var i := 0
	for r: RID in [de, vel, prof]:
		var u := RDUniform.new()
		u.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
		u.binding = i
		u.add_id(_amostra)
		u.add_id(r)
		us.append(u)
		i += 1
	var s := RDUniform.new()
	s.uniform_type = RenderingDevice.UNIFORM_TYPE_IMAGE
	s.binding = 3
	s.add_id(para)
	us.append(s)
	var conj := UniformSetCacheRD.get_cache(_shader, 0, us)
	var pc := PackedFloat32Array([t.x, t.y, forca, copiar]).to_byte_array()
	var l := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(l, _tubo)
	_rd.compute_list_bind_uniform_set(l, conj, 0)
	_rd.compute_list_set_push_constant(l, pc, pc.size())
	_rd.compute_list_dispatch(l, ceili(t.x / 8.0), ceili(t.y / 8.0), 1)
	_rd.compute_list_end()
