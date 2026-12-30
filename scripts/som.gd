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
var tema: AudioStreamPlayer          ## a musica do jogo: a mesma no menu, nos quadrinhos e na fase (o Gustavo nao gostou da antiga da fase)
var _abrigo := 0.0                   ## 0 na rua, 1 dentro de casa
var _abafa: AudioEffectLowPassFilter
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
	# a chuva tem canal proprio: dentro de casa ela fica baixa e abafada pela parede
	AudioServer.add_bus(3)
	AudioServer.set_bus_name(3, "Chuva")
	AudioServer.set_bus_send(3, "Jogo")
	_abafa = AudioEffectLowPassFilter.new()
	_abafa.cutoff_hz = 20000.0
	AudioServer.add_bus_effect(3, _abafa)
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
	tema = _laco("trilha_menu", -60.0)
	chuva = _laco("chuva", -15.0)
	chuva.bus = "Chuva"
	# a dublagem tem canal proprio: e pelo volume dele que a boca de quem fala abre e fecha
	AudioServer.add_bus(4)
	AudioServer.set_bus_name(4, "Voz")
	AudioServer.set_bus_send(4, "Jogo")
	_voz_da_fala = AudioStreamPlayer.new()
	_voz_da_fala.bus = "Voz"
	_voz_da_fala.process_mode = Node.PROCESS_MODE_PAUSABLE     # pausou o jogo, a frase para no meio e continua depois
	add_child(_voz_da_fala)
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
	if not chuva.playing:
		chuva.play()

func aplicar_volume() -> void:
	AudioServer.set_bus_volume_db(0, linear_to_db(maxf(Ajustes.volume, 0.0001)))
	tema.volume_db = _alto_do_tema()
	chuva.volume_db = linear_to_db(maxf(Ajustes.volume_chuva, 0.0001)) - 10.0 - 8.0 * _abrigo

func _alto_do_tema() -> float:
	return linear_to_db(maxf(Ajustes.volume_trilha, 0.0001)) - (4.0 if _no_menu else 7.5)

## Quanto o jogador esta protegido da chuva (0 = na rua, 1 = bem dentro)
func abrigar(q: float, d: float) -> void:
	_abrigo = lerpf(_abrigo, q, 1.0 - exp(-3.0 * d))
	_abafa.cutoff_hz = lerpf(14000.0, 1300.0, pow(_abrigo, 0.6))
	chuva.volume_db = linear_to_db(maxf(Ajustes.volume_chuva, 0.0001)) - 10.0 - 8.0 * _abrigo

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

## A musica nao para nem troca: no jogo ela so abaixa um pouco, pra caber tiro e fala por cima
func musica_do_menu(sim: bool) -> void:
	ambiente()
	if _no_menu == sim:
		return
	_no_menu = sim
	create_tween().tween_property(tema, "volume_db", _alto_do_tema(), 1.6).set_trans(Tween.TRANS_SINE)

# ------------------------------------------------------------------ vozes gravadas

var _numero_da_fala := {}
var _voz_da_fala: AudioStreamPlayer

## Inimigo sorteado pega uma destas vozes e fica com ela ate morrer. As tres depois delas sao do trio do bar.
## A ordem e a de ferramentas/vozes/elenco.json
const VOZES_DE_INIMIGO := 10
const VOZ_DE := {"CRACHÁ": 8, "BONÉ": 1, "MARRECO": 2, "CANELA": 4, "TIÃO": 10, "QUIRINO": 11, "LOURIVAL": 12}

## O audio de uma frase: assets/vozes/<numero>.ogg, r_<numero>.ogg se a voz e de gente real (fica fora do git), <numero>_<voz>.ogg se e grito.
## Os numeros saem de ferramentas/lista_de_falas.py e os audios de ferramentas/vozes/gera_vozes.py. Devolve null se ainda nao tem
func gravacao(frase: String, de_quem := -1) -> AudioStream:
	if _numero_da_fala.is_empty():
		_numero_da_fala = JSON.parse_string(FileAccess.get_file_as_string("res://assets/textos/falas.json"))
	if not _numero_da_fala.has(frase):
		return null
	var n := int(_numero_da_fala[frase])
	for nome: String in (["%d_%d" % [n, de_quem]] if de_quem >= 0 else ["r_%d" % n, "%d" % n]):
		var c := "res://assets/vozes/%s.ogg" % nome
		if ResourceLoader.exists(c):
			return load(c)
	return null

## Segundos de audio da frase. Zero se ela so tem legenda
func duracao_da_voz(frase: String) -> float:
	var g := gravacao(frase)
	return g.get_length() if g else 0.0

func voz(frase: String) -> void:
	_voz_da_fala.stop()
	var g := gravacao(frase)
	if g:
		_voz_da_fala.stream = g
		_voz_da_fala.play()

## Quanto a boca abre agora, pelo volume da frase que esta tocando. -1 quando nao tem audio
func boca_da_voz() -> float:
	if not _voz_da_fala.playing:
		return -1.0
	return smoothstep(-34.0, -9.0, AudioServer.get_bus_peak_volume_left_db(AudioServer.get_bus_index("Voz"), 0))

## Grito de inimigo: sai de onde ele esta, na voz dele. Devolve quantos segundos dura
func grito(frase: String, de_quem: int, pos: Vector3) -> float:
	var g := gravacao(frase, de_quem)
	if g == null:
		return 0.0
	var v := _vozes_3d[_i3]
	_i3 = (_i3 + 1) % _vozes_3d.size()
	v.stream = g
	v.global_position = pos
	v.volume_db = 4.0
	v.pitch_scale = 1.0
	v.play()
	return g.get_length()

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
