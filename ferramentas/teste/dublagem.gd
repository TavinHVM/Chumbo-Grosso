extends SceneTree
## A dublagem anda junto? Legenda dura o audio, boca segue o volume e fecha no fim, cada inimigo tem uma voz so.
var q := 0
var som: Node
var tela
var exp_          # sem tipo: quem roda por fora do jogo nao pode citar classe que usa o Som
var maior := 0.0
var bocas: Array[float] = []
var espera := 0.0
var frase := ""
var erros := 0
func diga(ok: bool, o_que: String) -> void:
	print("ok    " if ok else "ERRO  ", o_que)
	erros += 0 if ok else 1
func _initialize() -> void:
	change_scene_to_file("res://cenas/boteco.tscn")
func _process(d: float) -> bool:
	q += 1
	if q == 60:
		current_scene.jogador.ativo = true
		current_scene.tela._apertou()
	if q == 260:
		som = root.get_node("Som")
		tela = load("res://scripts/tela.gd")
		var falas: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/textos/falas.json"))
		var tem := 0
		var curta := 0
		for f: String in falas:
			var s: float = som.duracao_da_voz(f)
			if s > 0.0:
				tem += 1
				if s > espera and s < 6.0:
					espera = s; frase = f
				curta += int(tela.tempo_da_frase(f, 0.0) < s + 0.2)
		diga(tem > 0, "%d falas com audio" % tem)
		diga(curta == 0, "legenda nunca some antes do audio (%d somem)" % curta)
		var cs := get_nodes_in_group("capangas")
		diga(cs.size() > 0 and cs.all(func(c: Node) -> bool: return c.voz >= 0 and c.voz < 13), "%d inimigos com voz: %s" % [cs.size(), cs.map(func(c: Node) -> int: return c.voz)])
		var gritos := 0
		for v in 13:
			for l: Array in load("res://scripts/capanga.gd").GRITOS.values():
				for g: String in l:
					gritos += int(som.gravacao(g, v) != null)
		print("      %d de %d gritos gravados" % [gritos, 13 * 25])
		if frase == "" or cs.is_empty():
			quit(1)
			return true
		exp_ = current_scene.jogador.boneco.expressao      # os inimigos estao no meio da conversa deles
		exp_.falar(tela.tempo_da_frase(frase, 1.0)); som.voz(frase); maior = 0.0; q = 1000
	elif q > 1000 and espera > -0.4:
		# maquina lenta toca o som atrasado: so conta o fim depois que o audio calou de verdade
		espera = 0.0 if som._voz_da_fala.playing else minf(espera, 0.0) - d
		bocas.append(exp_._abertura)
		maior = maxf(maior, som.boca_da_voz())
	elif q > 1000:
		var meio := bocas.slice(0, int(bocas.size() * 0.8))
		diga(maior > 0.3, "volume da voz chega na boca (maior %.2f)" % maior)
		diga(meio.max() > 0.25 and meio.min() < 0.12, "a boca abre e fecha (de %.2f a %.2f)" % [meio.min(), meio.max()])
		diga(exp_._abertura < 0.02, "boca fechada quando o audio acaba (%.2f)" % exp_._abertura)
		quit(1 if erros else 0)
		return true
	return false
