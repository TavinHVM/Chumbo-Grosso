shader_type canvas_item;
render_mode unshaded, blend_disabled;
// A cara do jogo: capa de livro de bolso policial. A imagem vira pincelada, ganha traco de nanquim e sai em poucas tintas.
// Cada fase tem a rampa dela (scripts/tintas.gd). Na camera lenta a cor vai embora e so quem atira, o sangue e o tiro saem na chapa vermelha.
// Este passo pinta uma imagem pequena no canto da tela; o amplia.gdshader estica ela sem deixar ponto torto.

uniform sampler2D tela : hint_screen_texture, repeat_disable, filter_linear_mipmap;
uniform vec2 tamanho = vec2(1920.0, 1080.0);    // a tela de verdade, em pontos
uniform vec2 grade = vec2(960.0, 540.0);        // a imagem pintada
uniform vec3 tintas[16];                        // em oklab
uniform vec3 tintas_cor[16];                    // as mesmas, prontas pra tela
uniform int quantas = 12;
uniform vec4 rampa[6];                          // x = claridade, yzw = cor em oklab
uniform float cor_viva = 0.6;                   // quanto da cor de verdade do objeto sobra
uniform float claro = 1.3;
uniform float pontilhado = 0.75;
uniform float risco = 1.15;
uniform float forca = 1.0;
uniform float lento = 0.0;
uniform float dano = 0.0;
uniform float morto = 0.0;
uniform float fraco = 0.0;                      // pouca vida: a cor vai embora
uniform float relogio = 0.0;
uniform float lente = 0.0;
uniform float faixa = 0.0;
uniform float brilho = 1.0;

const vec3 LUZ = vec3(0.3, 0.59, 0.11);
const float PONTO[64] = float[](
	24.0, 10.0, 12.0, 26.0, 35.0, 47.0, 49.0, 37.0,
	8.0, 0.0, 2.0, 14.0, 45.0, 59.0, 61.0, 51.0,
	22.0, 6.0, 4.0, 16.0, 43.0, 57.0, 63.0, 53.0,
	30.0, 20.0, 18.0, 28.0, 33.0, 41.0, 55.0, 39.0,
	34.0, 46.0, 48.0, 36.0, 25.0, 11.0, 13.0, 27.0,
	44.0, 58.0, 60.0, 50.0, 9.0, 1.0, 3.0, 15.0,
	42.0, 56.0, 62.0, 52.0, 23.0, 7.0, 5.0, 17.0,
	32.0, 40.0, 54.0, 38.0, 31.0, 21.0, 19.0, 29.0);

float ponto(ivec2 p) {
	ivec2 q = p & ivec2(7);
	return (PONTO[q.y * 8 + q.x] + 0.5) / 64.0;
}

float bayer(ivec2 p) {
	ivec2 q = p & ivec2(7);
	int x = q.x ^ q.y;
	int v = ((x & 1) << 5) | ((q.y & 1) << 4) | ((x & 2) << 2) | ((q.y & 2) << 1) | ((x & 4) >> 1) | ((q.y & 4) >> 2);
	return (float(v) + 0.5) / 64.0;
}

vec3 oklab(vec3 c) {
	c = mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c));
	vec3 l = vec3(dot(c, vec3(0.41222147, 0.53633254, 0.05144599)), dot(c, vec3(0.21190350, 0.68069955, 0.10739696)), dot(c, vec3(0.08830246, 0.28171884, 0.62997870)));
	l = pow(max(l, vec3(0.0)), vec3(1.0 / 3.0));
	return vec3(dot(l, vec3(0.21045426, 0.79361779, -0.00407205)), dot(l, vec3(1.97799850, -2.42859221, 0.45059371)), dot(l, vec3(0.02590404, 0.78277177, -0.80867577)));
}

// revelacao: a mesma do resto do jogo, sombra fria e luz ambar
vec3 filme(vec3 cor) {
	cor = pow(max(cor, vec3(0.0)), vec3(1.0 / brilho));
	float l = dot(cor, LUZ);
	vec3 f = mix(vec3(l), cor, 0.78);
	f = mix(f, f * f * (3.0 - 2.0 * f), 0.25);
	f *= 0.88 + 0.10 * smoothstep(0.5, 0.95, l);
	return f * mix(vec3(0.92, 1.01, 1.07), vec3(1.03, 1.0, 0.94), smoothstep(0.04, 0.62, l));
}

vec3 na_rampa(float l) {
	for (int i = 1; i < 6; i++) {
		if (l <= rampa[i].x || i == 5) {
			return mix(rampa[i - 1].yzw, rampa[i].yzw, clamp((l - rampa[i - 1].x) / max(rampa[i].x - rampa[i - 1].x, 0.001), 0.0, 1.0));
		}
	}
	return rampa[5].yzw;
}

// as duas tintas mais perto da cor pedida; a trama decide qual entra em cada ponto
vec3 mistura(vec3 alvo, float trama) {
	const vec3 PESO = vec3(1.0, 1.35, 1.35);
	int a = 0;
	float menor = 1e9;
	for (int i = 0; i < quantas; i++) {
		vec3 d = (alvo - tintas[i]) * PESO;
		float e = dot(d, d);
		if (e < menor) { menor = e; a = i; }
	}
	vec3 falta = (alvo - tintas[a]) * PESO;
	int b = a;
	float t = 0.0;
	menor = dot(falta, falta);
	for (int i = 0; i < quantas; i++) {
		vec3 d = (tintas[i] - tintas[a]) * PESO;
		float n = dot(d, d);
		if (n < 1e-6) { continue; }
		float u = clamp(dot(falta, d) / n, 0.0, 0.5);
		vec3 r = falta - d * u;
		float e = dot(r, r) + d.x * d.x * 0.010 + dot(d.yz, d.yz) * 0.10 * step(0.02, u);
		if (e < menor) { menor = e; b = i; t = u; }
	}
	return tintas_cor[t > trama ? b : a];
}

void fragment() {
	ivec2 casa = ivec2(FRAGCOORD.xy);
	vec2 uv = (vec2(casa) + 0.5) / grade;
	vec2 c = uv - 0.5;
	float r2 = dot(c, c);
	if (abs(lente) > 0.001) {
		c *= 1.0 - lente * (0.42 - r2 * 0.9);
		uv = c + 0.5;
		r2 = dot(c, c);
	}
	vec2 px = 1.0 / grade;
	float nivel = max(0.0, log2(tamanho.y / grade.y));
	// passo curto e copia nitida: o pincel alisa a parede mas nao come letra nem rosto
	const float passo = 0.72;
	float fundo = max(0.0, nivel - 0.7);

	// pincel: vinte e cinco amostras em volta, e cada quarto da roda disputa quem e o mais liso
	vec3 soma[4] = vec3[](vec3(0.0), vec3(0.0), vec3(0.0), vec3(0.0));
	vec3 quad = vec3(0.0);
	vec4 s1 = vec4(0.0);
	vec4 s2 = vec4(0.0);
	vec4 sw = vec4(0.0);
	float fino = 0.0;
	float largo = 0.0;
	float pf = 0.0;
	float pl = 0.0;
	vec3 meio = vec3(0.0);
	for (int y = -2; y <= 2; y++) {
		for (int x = -2; x <= 2; x++) {
			vec3 q = textureLod(tela, uv + vec2(float(x), float(y)) * px * passo, fundo).rgb;
			if (x == 0 && y == 0) { meio = q; }
			float d2 = float(x * x + y * y);
			float w = exp(-d2 * 0.22);
			float l = sqrt(max(dot(q, LUZ), 0.0));
			vec4 dentro = vec4(x <= 0 && y <= 0 ? 1.0 : 0.0, x >= 0 && y <= 0 ? 1.0 : 0.0, x <= 0 && y >= 0 ? 1.0 : 0.0, x >= 0 && y >= 0 ? 1.0 : 0.0) * w;
			for (int k = 0; k < 4; k++) { soma[k] += q * dentro[k]; }
			s1 += dentro * l;
			s2 += dentro * l * l;
			sw += dentro;
			float a = exp(-d2 * 0.62);
			float b = exp(-d2 * 0.15);
			fino += l * a; pf += a;
			largo += l * b; pl += b;
		}
	}
	s1 /= sw;
	vec4 var = max(s2 / sw - s1 * s1, vec4(0.0));
	vec4 voto = pow(1.0 / (1.0 + sqrt(var) * 40.0), vec4(8.0));
	vec3 pinta = vec3(0.0);
	for (int k = 0; k < 4; k++) { pinta += soma[k] / sw[k] * voto[k]; }
	pinta /= voto.x + voto.y + voto.z + voto.w;
	float nanquim = clamp((largo / pl - fino / pf - 0.008) * risco / 0.024, 0.0, 1.0);

	// devolve o miolo: a pincelada fica no liso, a quina continua viva
	vec3 perto = pinta + (meio - pinta) * mix(0.35, 0.85, smoothstep(0.02, 0.10, abs(sqrt(dot(meio, LUZ)) - largo / pl)));
	vec3 cor = filme(max(perto, vec3(0.0)));
	float v = 1.0 - smoothstep(0.05, 0.65, r2 * 1.25);
	cor *= mix(0.66, 1.0, v);
	vec3 lab = oklab(cor);
	// contraste de perto: compara com a media em volta, tirada das copias pequenas da tela
	float n2 = nivel + 5.0;
	vec2 g2 = px * 18.0;
	vec3 volta = (textureLod(tela, uv + g2, n2).rgb + textureLod(tela, uv - g2, n2).rgb + textureLod(tela, uv + vec2(g2.x, -g2.y), n2).rgb + textureLod(tela, uv + vec2(-g2.x, g2.y), n2).rgb) * 0.25;
	float lv = oklab(filme(volta) * mix(0.66, 1.0, v)).x;
	float geral = oklab(filme(textureLod(tela, vec2(0.5), 20.0).rgb)).x;
	float l = lv + (lab.x - lv) * 1.9;
	l = pow(clamp((l - 0.10) / 0.88, 0.0, 1.0), 1.0 / (claro * clamp(pow(0.36 / max(geral, 0.05), 0.55), 0.82, 1.28)));

	vec3 alvo = na_rampa(l);
	vec2 croma = lab.yz * 1.6 * clamp(l / max(lab.x, 0.06), 0.0, 2.2);
	// vermelho de verdade (neon, sangue, plastico) entra inteiro e nunca apaga
	float cheio = max(perto.r, max(perto.g, perto.b)) + 0.001;
	float rubro = smoothstep(0.55, 0.80, (perto.r - max(perto.g, perto.b)) / cheio) * smoothstep(0.06, 0.20, perto.r) * (1.0 - smoothstep(0.10, 0.26, (perto.g - perto.b) / cheio));
	alvo.yz = mix(alvo.yz, croma, clamp((length(croma) - 0.030) / 0.07, 0.0, 1.0) * max(cor_viva, rubro));
	alvo = mix(alvo, vec3(clamp(alvo.x * 1.2 + 0.02, 0.15, 0.66), 0.170 * smoothstep(0.02, 0.30, l), 0.092 * smoothstep(0.02, 0.30, l)), rubro * 0.70);
	alvo *= 1.0 - nanquim * 0.93;
	alvo = mix(alvo, vec3(l * 0.62, 0.17 * l, 0.09 * l), max(morto * 0.85, dano * smoothstep(0.05, 0.34, r2) * 0.9));
	float tr = clamp((bayer(casa) - 0.5) * pontilhado + 0.5, 0.0, 1.0);
	vec3 saida = mistura(alvo, tr);

	vec3 crua = filme(meio) * mix(0.7, 1.0, v);
	if (lento > 0.01) {
		// segunda pagina: chumbo sobre papel, em ponto de jornal
		const vec3 CINZA[6] = vec3[](vec3(0.027, 0.031, 0.047), vec3(0.078, 0.102, 0.125), vec3(0.184, 0.227, 0.259), vec3(0.459, 0.471, 0.478), vec3(0.788, 0.749, 0.651), vec3(0.957, 0.918, 0.816));
		float p = ponto(casa);
		float e = clamp(l * 1.04, 0.0, 0.999) * 5.0;
		float b = floor(e);
		int i = int(b) + (clamp((e - b - 0.5) * 1.45 + 0.5, 0.0, 1.0) > p ? 1 : 0);
		vec3 folha = nanquim > 0.42 ? CINZA[0] : CINZA[clamp(i, 0, 5)];
		// a chapa vermelha entra um fio fora do lugar
		vec3 f = textureLod(tela, uv + vec2(1.4, -0.8) * px, nivel).rgb * 0.6 + pinta * 0.4;
		// o corte e alto porque tapete vinho e ceu roxo tambem puxam pro magenta e enchiam o chao de vermelho
		// so quem atira (e o sangue dele) vem marcado em magenta. Todo o resto, ate luz vermelha, sai em chumbo
		float maior = max(f.r, max(f.g, f.b)) + 0.001;
		float chapa = smoothstep(0.26, 0.40, (f.b - f.g) / maior) * step(f.b, f.r + 0.02) * smoothstep(0.03, 0.08, f.r);
		if (chapa > ponto(ivec2(casa.y + 3, casa.x)) * 0.8 + 0.08) {
			float tv = f.r + (ponto(casa) - 0.5) * 0.16;
			vec3 verm = tv < 0.36 ? vec3(0.361, 0.039, 0.055) : tv < 0.56 ? vec3(0.702, 0.082, 0.059) : vec3(0.910, 0.188, 0.110);
			folha = nanquim > 0.6 ? CINZA[0] : verm;
		}
		float mm = max(meio.r, max(meio.g, meio.b)) + 0.001;
		float marcado = smoothstep(0.26, 0.40, (meio.b - meio.g) / mm) * step(meio.b, meio.r + 0.02) * smoothstep(0.03, 0.08, meio.r);
		crua = mix(crua, mix(vec3(dot(crua, LUZ)) * vec3(0.96, 1.0, 1.05), vec3(1.35, 0.16, 0.10) * meio.r, marcado), lento);
		// a troca de pagina acontece ponto a ponto
		saida = lento * 1.15 > ponto(casa.yx + ivec2(5)) ? folha : saida;
	}
	saida = mix(crua, saida, forca);
	float cinza = dot(saida, LUZ);
	saida = mix(saida, vec3(cinza) * vec3(0.93, 0.98, 1.04) * mix(1.0, 0.80, smoothstep(0.10, 0.45, r2)), fraco * 0.94);
	saida *= smoothstep(0.115 * faixa - 0.002, 0.115 * faixa, uv.y) * smoothstep(0.115 * faixa - 0.002, 0.115 * faixa, 1.0 - uv.y);
	COLOR = vec4(saida, 1.0);
}
