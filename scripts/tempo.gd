extends Node
## Dono da camera lenta. Todo mundo que quer mexer na velocidade do jogo passa por aqui.

const LENTO := 0.27
const TICKS := 60

## Quanto o jogador e mais rapido que o resto do mundo durante a camera lenta.
const VANTAGEM := 1.55

var lento := false
var fator := 1.0
var drama := 1.0          ## a cena de cinema e a camera da vitima mandam aqui
var _congelado := 0.0
var _foto_lenta := OS.has_environment("LENTA")      ## so pras fotos de teste

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	process_priority = -100

func _process(delta: float) -> void:
	var real := delta / maxf(Engine.time_scale, 0.001)
	var alvo := LENTO if lento else 1.0
	var pressa := 14.0 if lento else 6.0
	fator = lerpf(fator, alvo, 1.0 - exp(-pressa * minf(real, 0.05)))
	if absf(fator - alvo) < 0.004:
		fator = alvo
	_congelado = maxf(0.0, _congelado - real)
	var escala := fator * drama * (0.12 if _congelado > 0.0 else 1.0)
	Engine.time_scale = escala
	RenderingServer.global_shader_parameter_set("camera_lenta", intensidade() if Ajustes.filtro == Ajustes.CHUMBO or Ajustes.filtro == Ajustes.JORNAL else 0.0)
	# sem isto a fisica roda a 16 passos por segundo na camera lenta e tudo engasga
	Engine.physics_ticks_per_second = mini(roundi(TICKS / maxf(fator * drama, 0.05)), 480)
	AudioServer.playback_speed_scale = lerpf(0.5, 1.0, intensidade_inversa())

## 0 na camera lenta total, 1 na velocidade normal
func intensidade_inversa() -> float:
	return clampf(inverse_lerp(LENTO, 1.0, fator), 0.0, 1.0)

func intensidade() -> float:
	return 1.0 if _foto_lenta else 1.0 - intensidade_inversa()

## Multiplicador que o jogador aplica no proprio movimento e na cadencia
func vantagem() -> float:
	return lerpf(1.0, VANTAGEM, intensidade())

## Da uma travadinha na imagem pra dar peso num tiro bem dado
func congelar(segundos: float) -> void:
	_congelado = maxf(_congelado, segundos)

func zerar() -> void:
	lento = false
	fator = 1.0
	_congelado = 0.0
	drama = 1.0
	Engine.time_scale = 1.0
	Engine.physics_ticks_per_second = TICKS
	AudioServer.playback_speed_scale = 1.0
