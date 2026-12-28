extends Node
## Toca os sons. Nomes com numero no fim (tiro_1, tiro_2...) viram variacoes de "tiro".

const PASTA := "res://assets/sons/"
const VARIACOES := {
	"tiro": 4, "tiro_inimigo": 4, "capsula": 2, "parede": 3, "carne": 3, "vidro": 3, "passo": 4, "dor": 3,
	"tiro_revolver": 3, "tiro_12": 3, "tiro_metralha": 4, "soco": 3, "vento": 2, "trovao": 2,
	"facao": 3, "lamina": 2, "tiro_aguia": 3, "tiro_spas": 3, "tiro_ak": 4, "tiro_m4": 4, "tiro_thompson": 4, "tiro_awm": 2,
}
const UNICOS := ["recarga", "vazio", "queda", "mergulho", "lento_entra", "lento_sai", "coracao", "acerto", "cabeca", "cafe", "porta", "porta_range", "porta_bate", "portao", "papel", "bomba", "cartucho", "tambor", "pegar_arma", "pente_sai", "pente_entra", "pente_cai", "ferrolho"]

var _banco := {}
var _vozes_3d: Array[AudioStreamPlayer3D] = []
var _vozes: Array[AudioStreamPlayer] = []
var _i3 := 0
var _i := 0
var trilha: AudioStreamPlayer
var tema: AudioStreamPlayer          ## musica de tensao: menu e quadrinhos
var _no_menu := true
var _eco: AudioEffectReverb
var chuva: AudioStreamPlayer

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	# tudo que acontece no mundo passa por este canal, que imita o eco do lugar
	AudioServer.add_bus(1)
	AudioServer.set_bus_name(1, "Lugar")
	_eco = AudioEffectReverb.new()
	AudioServer.add_bus_effect(1, _eco)
	# e o resto do jogo por este outro, pra pausa calar tudo menos a musica do menu
	AudioServer.add_bus(2)
	AudioServer.set_bus_name(2, "Jogo")
	AudioServer.set_bus_send(1, "Jogo")
	AudioServer.move_bus(2, 1)
	var teto := AudioEffectHardLimiter.new()
	teto.ceiling_db = -0.8
	AudioServer.add_bus_effect(0, teto)
	eco(true)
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
		v.bus = "Lugar"
		add_child(v)
		_vozes_3d.append(v)
	for i in 10:
		var v := AudioStreamPlayer.new()
		v.bus = "Jogo"
		add_child(v)
		_vozes.append(v)
	trilha = _laco("trilha", -9.0)
	tema = _laco("trilha_menu", -60.0)
	chuva = _laco("chuva", -15.0)
	trilha.bus = "Jogo"
	chuva.bus = "Jogo"
	aplicar_volume()

func _laco(nome: String, db: float) -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	var s: AudioStreamOggVorbis = load(PASTA + nome + ".ogg")
	s.loop = true
	p.stream = s
	p.volume_db = db
	add_child(p)
	return p

## Pausa e menu: so a musica do menu continua
func calar(sim: bool) -> void:
	AudioServer.set_bus_mute(AudioServer.get_bus_index("Jogo"), sim)

## Alt-tab: silencio total ate voltar
func _notification(o: int) -> void:
	if o == NOTIFICATION_APPLICATION_FOCUS_OUT:
		AudioServer.set_bus_mute(0, true)
	elif o == NOTIFICATION_APPLICATION_FOCUS_IN:
		AudioServer.set_bus_mute(0, false)

## Lugar fechado: eco curto e perto. Rua: cauda longa e distante.
func eco(fechado: bool) -> void:
	_eco.room_size = 0.42 if fechado else 0.85
	_eco.damping = 0.55 if fechado else 0.8
	_eco.wet = 0.2 if fechado else 0.1
	_eco.predelay_msec = 12.0 if fechado else 90.0
	_eco.predelay_feedback = 0.1 if fechado else 0.3
	_eco.dry = 1.0
	_eco.hipass = 0.15

func ambiente() -> void:
	if not tema.playing:
		tema.play()
	if not trilha.playing:
		trilha.play()
	if not chuva.playing:
		chuva.play()

func aplicar_volume() -> void:
	AudioServer.set_bus_volume_db(0, linear_to_db(maxf(Ajustes.volume, 0.0001)))
	var m := linear_to_db(maxf(Ajustes.volume_trilha, 0.0001)) - 5.0
	trilha.volume_db = -70.0 if _no_menu else m
	tema.volume_db = m + 1.0 if _no_menu else -70.0
	chuva.volume_db = linear_to_db(maxf(Ajustes.volume_chuva, 0.0001)) - 14.0

func em(nome: String, pos: Vector3, db := 0.0, tom := 1.0, variar := 0.06) -> void:
	var v := _vozes_3d[_i3]
	_i3 = (_i3 + 1) % _vozes_3d.size()
	v.stream = _achar(nome).pick_random()
	v.global_position = pos
	v.volume_db = db
	v.pitch_scale = tom * randf_range(1.0 - variar, 1.0 + variar)
	v.play()

func tocar(nome: String, db := 0.0, tom := 1.0, variar := 0.03) -> void:
	var v := _vozes[_i]
	_i = (_i + 1) % _vozes.size()
	v.stream = _achar(nome).pick_random()
	v.volume_db = db
	v.pitch_scale = tom * randf_range(1.0 - variar, 1.0 + variar)
	v.play()

## Som de fase nao precisa estar na lista: carrega na primeira vez que toca
func _achar(nome: String) -> Array:
	if not _banco.has(nome):
		var c := "res://assets/sons/%s.wav" % nome
		_banco[nome] = [load(c)] if ResourceLoader.exists(c) else [load("res://assets/sons/vazio.wav")]
	return _banco[nome]

## Troca devagar entre a musica do menu e a do jogo
func musica_do_menu(sim: bool) -> void:
	ambiente()
	if _no_menu == sim:
		return
	_no_menu = sim
	var m := linear_to_db(maxf(Ajustes.volume_trilha, 0.0001)) - 5.0
	if sim:
		tema.play()
	var t := create_tween().set_parallel()
	t.tween_property(tema if sim else trilha, "volume_db", m + (1.0 if sim else 0.0), 1.6).set_trans(Tween.TRANS_SINE)
	t.tween_property(trilha if sim else tema, "volume_db", -70.0, 3.5).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)

# ------------------------------------------------------------------ vozes gravadas

var _numero_da_fala := {}
var _voz_da_fala: AudioStreamPlayer

## Toca a gravacao da frase, se alguem ja gravou: assets/vozes/<numero>.ogg. A lista de numeros sai de ferramentas/lista_de_falas.py
func voz(frase: String) -> void:
	if _numero_da_fala.is_empty():
		_numero_da_fala = JSON.parse_string(FileAccess.get_file_as_string("res://assets/textos/falas.json"))
		_voz_da_fala = AudioStreamPlayer.new()
		add_child(_voz_da_fala)
	_voz_da_fala.stop()
	if not _numero_da_fala.has(frase):
		return
	var c := "res://assets/vozes/%d.ogg" % int(_numero_da_fala[frase])
	if ResourceLoader.exists(c):
		_voz_da_fala.stream = load(c)
		_voz_da_fala.play()

var _fila_de_voz := 0

## Varias frases, uma depois da outra. Lista nova cala a velha
func vozes(frases: Array[String]) -> void:
	_fila_de_voz += 1
	var eu := _fila_de_voz
	for f: String in frases:
		if eu != _fila_de_voz:
			return
		voz(f)
		if _voz_da_fala.playing:
			await _voz_da_fala.finished
