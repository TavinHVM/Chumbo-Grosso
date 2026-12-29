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
	var escala: float = Ajustes.escala_3d * Ajustes.fracao_3d
	if Ajustes.filtro == Ajustes.CHUMBO:
		escala = minf(escala, 1.0)      # a pintura sai em 540 linhas: desenhar o 3D maior que a tela so gastava placa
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
