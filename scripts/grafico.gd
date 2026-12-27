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
	reflexo = nivel >= Nivel.MEDIO
	escala_reflexo = [0.35, 0.45, 0.65][nivel]
	if forte:
		v.scaling_3d_scale = [0.75, 1.0, 1.0][nivel]
		v.screen_space_aa = Viewport.SCREEN_SPACE_AA_SMAA
		v.msaa_3d = Viewport.MSAA_DISABLED
		RenderingServer.directional_soft_shadow_filter_set_quality([1, 2, 4][nivel])
		RenderingServer.positional_soft_shadow_filter_set_quality([1, 2, 4][nivel])
	else:
		v.msaa_3d = [Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_4X][nivel]
	if ambiente:
		ambiente.volumetric_fog_enabled = forte and nivel >= Nivel.MEDIO
		ambiente.ssao_enabled = forte and nivel >= Nivel.MEDIO
		ambiente.ssil_enabled = forte and nivel == Nivel.BONITO
		ambiente.glow_enabled = true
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
