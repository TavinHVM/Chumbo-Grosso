class_name Mira
## A mira do meio da tela. O desenho e um so pro jogo e pra amostra do menu.

const NOMES := ["Ponto", "Cruz", "Círculo", "Cantos", "Seta", "Xis", "Tê", "Dos lados", "Sem mira"]
const NOMES_COR := ["Papel", "Branco", "Vermelho", "Laranja", "Amarelo", "Verde", "Ciano", "Azul", "Rosa", "Preto", "Do seu jeito"]
const CORES := ["ded6c4", "ffffff", "e5281c", "ff8a1f", "ffd92e", "3df06a", "35e6f0", "3f7bff", "ff5fb0", "0a0a0c"]

static func cor() -> Color:
	var c := Color.from_hsv(Ajustes.mira_matiz / 360.0, 0.85, 1.0) if Ajustes.mira_cor >= CORES.size() else Color(CORES[Ajustes.mira_cor])
	return Color(c, Ajustes.mira_forte)

## abre: 0 parado, 1 no meio do tiro
static func desenhar(o: CanvasItem, c: Vector2, abre := 0.0) -> void:
	var tipo: int = Ajustes.mira_tipo
	if tipo == NOMES.size() - 1:
		return
	var k: float = Ajustes.mira_tamanho
	var g: float = Ajustes.mira_grossura
	var v: float = Ajustes.mira_vao * k + (abre * 9.0 if Ajustes.mira_abre else 0.0)
	var t := 9.0 * k
	var riscos: Array[PackedVector2Array] = []
	match tipo:
		1:
			for d: Vector2 in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:
				riscos.append(PackedVector2Array([d * v, d * (v + t)]))
		2:
			var a := PackedVector2Array()
			for i in 41:
				a.append(Vector2.from_angle(TAU * i / 40.0) * (v + t * 0.8))
			riscos.append(a)
		3:
			var r := v + t * 0.9
			for d: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
				riscos.append(PackedVector2Array([d * r - Vector2(d.x * t * 0.7, 0), d * r, d * r - Vector2(0, d.y * t * 0.7)]))
		4:
			riscos.append(PackedVector2Array([Vector2(-t * 0.85, v + t), Vector2(0, v), Vector2(t * 0.85, v + t)]))
		5:
			for d: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
				riscos.append(PackedVector2Array([d.normalized() * v, d.normalized() * (v + t)]))
		6:
			for d: Vector2 in [Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:
				riscos.append(PackedVector2Array([d * v, d * (v + t)]))
		7:
			for d: Vector2 in [Vector2.LEFT, Vector2.RIGHT]:
				riscos.append(PackedVector2Array([d * (v + t * 0.4), d * (v + t * 1.7)]))
	var tinta := cor()
	var fundo := Color(Color.WHITE if Ajustes.mira_cor == 9 else Color.BLACK, 0.72 * tinta.a)
	var tem_ponto: bool = tipo == 0 or Ajustes.mira_ponto
	var raio := maxf(1.0, g * (1.1 * k if tipo == 0 else 0.7))
	for passo in 2:
		if passo == 0 and not Ajustes.mira_contorno:
			continue
		var tom := fundo if passo == 0 else tinta
		var mais := 1.4 if passo == 0 else 0.0
		for r in riscos:
			var p := PackedVector2Array()
			for q in r:
				p.append(c + q)
			if passo == 0:       # a sombra passa um tiquinho das pontas
				p[0] += (p[0] - p[1]).normalized() * mais
				p[-1] += (p[-1] - p[-2]).normalized() * mais
			o.draw_polyline(p, tom, g + mais * 2.0, true)
		if tem_ponto:
			o.draw_circle(c, raio + mais, tom, true, -1.0, true)
