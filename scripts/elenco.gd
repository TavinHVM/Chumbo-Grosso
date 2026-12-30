class_name Elenco
## Gente montada antes da hora. Montar um capanga do zero custa de 25 a 200 ms (modelo, roupa, animacao, arma), e isso no meio da
## fase era o soluco que avisava que tinha gente na sala. Aqui eles ficam prontos atras da tela de carregamento, fora da cena,
## e entram num quadro so.

static var _prontos := {}         ## nome do modelo -> bonecos esperando

## Monta um boneco dentro da cena (o esqueleto so se mede direito na arvore) e guarda fora dela
static func montar_um(nome: String, onde: Node) -> void:
	var b := Boneco.new()
	onde.add_child(b)
	b.montar(nome, null, 1 << 2)
	onde.remove_child(b)
	devolver(b)

static func devolver(b: Boneco) -> void:
	b.transform = Transform3D.IDENTITY       # quem posou pra lente voltava com o corpo longe do dono
	if not _prontos.has(b._nome):
		_prontos[b._nome] = []
	_prontos[b._nome].append(b)

static func pegar(nome: String) -> Boneco:
	var l: Array = _prontos.get(nome, [])
	return null if l.is_empty() else l.pop_back()

static func tem(nome: String) -> int:
	return (_prontos.get(nome, []) as Array).size()

static func limpar() -> void:
	for l: Array in _prontos.values():
		for b: Boneco in l:
			if is_instance_valid(b):
				b.free()
	_prontos.clear()
