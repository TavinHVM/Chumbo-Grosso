extends Node
## Qualidade da imagem. No PC usa o renderizador Forward+; no navegador cai pro modo leve.

enum Nivel { LEVE, MEDIO, BONITO }
const NOMES := ["Leve", "Médio", "Bonito"]

var forte := false
var nivel := Nivel.BONITO
var reflexo := true
var escala_reflexo := 0.6
var ambiente: Environment
var camera: Camera3D
var espelho: Espelho
var _desfoque: Desfoque
var _compositor: Compositor
var _alivio := 1.0            ## PC que nao segura 50 quadros: o 3D encolhe sozinho, ate um limite
var _janela := 0.0
var _quadros := 0
var _pausa := 6.0

## Mede de tres em tres segundos, so com o jogo andando. Cada degrau da uma travadinha, entao sao no maximo tres
func _process(delta: float) -> void:
	var real := delta / maxf(Engine.time_scale, 0.001)
	if camera == null or not is_instance_valid(camera) or get_tree().paused or OS.has_environment("SEM_TELA_CHEIA") or real > 0.25:
		_janela = 0.0
		_quadros = 0
		return
	_pausa -= real
	if _pausa > 0.0 or _alivio < 0.68:
		return
	_janela += real
	_quadros += 1
	if _janela >= 3.0:
		var fps := _quadros / _janela
		_janela = 0.0
		_quadros = 0
		if fps < 50.0 and (Engine.max_fps == 0 or Engine.max_fps > 50):
			_alivio -= 0.12
			_pausa = 4.0
			aplicar()

func _enter_tree() -> void:
	forte = RenderingServer.get_current_rendering_method() == "forward_plus"

func _ready() -> void:
	nivel = clampi(Ajustes.qualidade, 0, 2) as Nivel

func preparar(e: Environment, c: Camera3D, m: Espelho) -> void:
	ambiente = e
	camera = c
	espelho = m
	aplicar()

func aplicar() -> void:
	nivel = clampi(Ajustes.qualidade, 0, 2) as Nivel
	var v := get_viewport()
	reflexo = Ajustes.espelho > 0
	escala_reflexo = [0.25, 0.3, 0.4, 0.5][clampi(Ajustes.espelho, 0, 3)]
	# monitor 2K ou 4K nao paga mais por isso: o 3D sai em no maximo 1080 linhas vezes a escala, e a pintura estica
	var w := get_window()
	var linhas := float(w.size.y if w.content_scale_mode != Window.CONTENT_SCALE_MODE_VIEWPORT else int(v.get_visible_rect().size.y))
	var escala: float = Ajustes.escala_3d * Ajustes.fracao_3d * minf(1.0, 1080.0 / maxf(linhas, 1.0)) * _alivio
	v.scaling_3d_scale = escala
	if forte:
		v.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR if escala < 0.99 else Viewport.SCALING_3D_MODE_BILINEAR
		v.screen_space_aa = [Viewport.SCREEN_SPACE_AA_DISABLED, Viewport.SCREEN_SPACE_AA_FXAA, Viewport.SCREEN_SPACE_AA_SMAA, Viewport.SCREEN_SPACE_AA_DISABLED, Viewport.SCREEN_SPACE_AA_DISABLED][Ajustes.suavizar]
		v.use_taa = Ajustes.suavizar == 3
		v.msaa_3d = Viewport.MSAA_4X if Ajustes.suavizar == 4 else Viewport.MSAA_DISABLED
		RenderingServer.directional_soft_shadow_filter_set_quality([1, 2, 3][Ajustes.sombra])
		RenderingServer.positional_soft_shadow_filter_set_quality([1, 2, 3][Ajustes.sombra])
		RenderingServer.directional_shadow_atlas_set_size([1024, 2048, 4096][Ajustes.sombra], true)
		v.positional_shadow_atlas_size = [1024, 2048, 4096][Ajustes.sombra]
	else:
		v.msaa_3d = [Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_2X, Viewport.MSAA_4X, Viewport.MSAA_4X][Ajustes.suavizar]
	if ambiente:
		ambiente.volumetric_fog_enabled = forte and Ajustes.nevoa
		ambiente.ssao_enabled = forte and Ajustes.oclusao
		ambiente.glow_enabled = Ajustes.clarao
	if espelho:
		espelho.mudar()
	if camera:
		var borra := forte and Ajustes.desfoque
		if borra and _compositor == null:
			_desfoque = Desfoque.new()
			_compositor = Compositor.new()
			var lista: Array[CompositorEffect] = [_desfoque]
			_compositor.compositor_effects = lista
		camera.compositor = _compositor if borra else null
