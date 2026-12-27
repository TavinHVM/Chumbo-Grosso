extends Node
## Toca os sons. Nomes com numero no fim (tiro_1, tiro_2...) viram variacoes de "tiro".

const PASTA := "res://assets/sons/"
const VARIACOES := {
	"tiro": 3, "tiro_inimigo": 3, "capsula": 2, "parede": 3, "carne": 3, "vidro": 3, "passo": 4, "dor": 3,
}
const UNICOS := ["recarga", "vazio", "queda", "mergulho", "lento_entra", "lento_sai", "coracao", "acerto", "cabeca", "cafe"]

var _banco := {}
var _vozes_3d: Array[AudioStreamPlayer3D] = []
var _vozes: Array[AudioStreamPlayer] = []
var _i3 := 0
var _i := 0
var trilha: AudioStreamPlayer
var chuva: AudioStreamPlayer

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for n: String in VARIACOES:
		_banco[n] = []
		for i in VARIACOES[n]:
			_banco[n].append(load("%s%s_%d.wav" % [PASTA, n, i + 1]))
	for n: String in UNICOS:
		_banco[n] = [load(PASTA + n + ".wav")]
	for i in 28:
		var v := AudioStreamPlayer3D.new()
		v.unit_size = 7.0
		v.max_db = 2.0
		v.attenuation_model = AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE
		v.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		add_child(v)
		_vozes_3d.append(v)
	for i in 10:
		var v := AudioStreamPlayer.new()
		add_child(v)
		_vozes.append(v)
	trilha = _laco("trilha", -9.0)
	chuva = _laco("chuva", -15.0)
	aplicar_volume()

func _laco(nome: String, db: float) -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	var s: AudioStreamOggVorbis = load(PASTA + nome + ".ogg")
	s.loop = true
	p.stream = s
	p.volume_db = db
	add_child(p)
	return p

func ambiente() -> void:
	if not trilha.playing:
		trilha.play()
	if not chuva.playing:
		chuva.play()

func aplicar_volume() -> void:
	AudioServer.set_bus_volume_db(0, linear_to_db(maxf(Ajustes.volume, 0.0001)))
	trilha.volume_db = linear_to_db(maxf(Ajustes.volume_trilha, 0.0001)) - 5.0

func em(nome: String, pos: Vector3, db := 0.0, tom := 1.0, variar := 0.06) -> void:
	var v := _vozes_3d[_i3]
	_i3 = (_i3 + 1) % _vozes_3d.size()
	v.stream = _banco[nome].pick_random()
	v.global_position = pos
	v.volume_db = db
	v.pitch_scale = tom * randf_range(1.0 - variar, 1.0 + variar)
	v.play()

func tocar(nome: String, db := 0.0, tom := 1.0, variar := 0.03) -> void:
	var v := _vozes[_i]
	_i = (_i + 1) % _vozes.size()
	v.stream = _banco[nome].pick_random()
	v.volume_db = db
	v.pitch_scale = tom * randf_range(1.0 - variar, 1.0 + variar)
	v.play()
