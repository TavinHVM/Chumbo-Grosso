shader_type canvas_item;
// Acabamento da imagem: granulado de filme, vinheta, cor, e o clima da camera lenta e do dano.

uniform sampler2D tela : hint_screen_texture, repeat_disable, filter_linear;
uniform float lento : hint_range(0.0, 1.0) = 0.0;
uniform float dano : hint_range(0.0, 1.0) = 0.0;
uniform float morto : hint_range(0.0, 1.0) = 0.0;
uniform float relogio = 0.0;
uniform float lente = 0.0;     // > 0 incha o meio, < 0 afunda
uniform float faixa = 0.0;     // tarja preta de cinema
uniform float brilho = 1.0;
uniform float granulado = 1.0;
uniform float cor_viva : hint_range(0.0, 1.0) = 0.75;
// a cara do jogo: 0 limpo, 1 jornal, 2 fita, 3 porao, 4 bruma
uniform int filtro = 0;
uniform float forca : hint_range(0.0, 1.0) = 1.0;
uniform vec2 tamanho = vec2(1920.0, 1080.0);

float ruido(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

// a matriz de Bayer, o pontilhado dos videogames velhos
float bayer(vec2 p) {
	ivec2 q = ivec2(mod(p, 8.0));
	int x = q.x ^ q.y;
	int v = ((x & 1) << 5) | ((q.y & 1) << 4) | ((x & 2) << 2) | ((q.y & 2) << 1) | ((x & 4) >> 1) | ((q.y & 4) >> 2);
	return (float(v) + 0.5) / 64.0;
}

// a trama de jornal: grade de ponto redondo inclinada, de 0 (centro do ponto) a 1 (meio do vao)
float trama(vec2 p, float giro, float passo) {
	float a = cos(giro);
	float b = sin(giro);
	vec2 q = vec2(a * p.x - b * p.y, b * p.x + a * p.y) * 3.14159 / passo;
	return 0.5 + 0.5 * sin(q.x) * sin(q.y) * 1.0;
}

// mancha de papel: tres nuvens de ruido, paradas na tela
float papel(vec2 p) {
	float s = 0.0;
	float a = 0.5;
	for (int i = 0; i < 4; i++) {
		vec2 k = floor(p);
		vec2 f = p - k;
		f = f * f * (3.0 - 2.0 * f);
		s += a * mix(mix(ruido(k), ruido(k + vec2(1.0, 0.0)), f.x), mix(ruido(k + vec2(0.0, 1.0)), ruido(k + vec2(1.0, 1.0)), f.x), f.y);
		p = p * 2.3 + 7.1;
		a *= 0.5;
	}
	return s;
}

// a tinta de chumbo: preto azulado, cinza de chumbo, cinza quente, papel
vec3 chumbo(float l) {
	vec3 a = vec3(0.030, 0.034, 0.046);
	vec3 b = vec3(0.150, 0.178, 0.205);
	vec3 c = vec3(0.470, 0.445, 0.385);
	vec3 d = vec3(0.945, 0.880, 0.745);
	return l < 0.30 ? mix(a, b, l / 0.30) : l < 0.66 ? mix(b, c, (l - 0.30) / 0.36) : mix(c, d, (l - 0.66) / 0.34);
}

void fragment() {
	vec2 uv = SCREEN_UV;
	// linhas de imagem de cada cara; o limpo usa a tela inteira
	float linhas = filtro == 2 ? 486.0 : filtro == 3 ? tamanho.y / max(2.0, floor(tamanho.y / 380.0)) : tamanho.y;
	vec2 grade = vec2(linhas * tamanho.x / tamanho.y, linhas);
	vec2 casa = floor(uv * grade);
	if (filtro == 2) {
		// fita: a linha treme um tiquinho, e la embaixo a cabeca do video se perde
		float y = casa.y;
		float solto = smoothstep(0.965, 1.0, uv.y);
		uv.x += (ruido(vec2(y, floor(relogio * 30.0))) - 0.5) * (0.0009 + 0.018 * solto) * forca;
	}
	if (filtro == 3) {
		uv = mix(uv, (casa + 0.5) / grade, step(0.01, forca));
	}
	vec2 c = uv - 0.5;
	float r = dot(c, c);
	if (abs(lente) > 0.001) {
		c *= 1.0 - lente * (0.42 - r * 0.9);
		uv = c + 0.5;
		r = dot(c, c);
	}
	vec2 desvio = c * r * (0.0014 + 0.022 * lento + 0.02 * dano + 0.02 * abs(lente));
	vec3 cor;
	cor.r = texture(tela, uv + desvio).r;
	cor.g = texture(tela, uv).g;
	cor.b = texture(tela, uv - desvio).b;
	if (filtro == 3) {
		// a casa e maior que um ponto da tela: junta os vizinhos, senao a imagem ferve quando a camera anda
		vec2 q = 0.25 / grade;
		cor = (cor + texture(tela, uv + vec2(q.x, q.y)).rgb + texture(tela, uv + vec2(-q.x, q.y)).rgb + texture(tela, uv + vec2(q.x, -q.y)).rgb + texture(tela, uv - q).rgb) * 0.2;
	} else if (filtro == 2) {
		// na fita o brilho tem definicao e a cor nao: ela escorre pro lado
		vec3 y = vec3(0.0);
		vec3 c2 = vec3(0.0);
		float px = 1.0 / grade.x;
		for (int i = -3; i <= 3; i++) {
			float k = float(i);
			y += texture(tela, uv + vec2(k * px * 0.33, 0.0)).rgb * (1.0 - abs(k) * 0.24);
			c2 += texture(tela, uv + vec2((k * 1.7 - 3.2) * px, 0.0)).rgb;
		}
		y /= 4.12 - 0.24 * 0.0;
		c2 /= 7.0;
		const vec3 LU = vec3(0.3, 0.59, 0.11);
		vec3 nitido = cor;
		float ly = dot(y, LU);
		// realce de contorno do aparelho
		ly += (dot(nitido, LU) - ly) * 1.35;
		cor = mix(nitido, max(vec3(0.0), vec3(ly) + (c2 - vec3(dot(c2, LU))) * 1.18), forca);
	} else if (filtro == 4) {
		// bruma: a luz vaza em volta do que e claro
		vec3 vaza = vec3(0.0);
		for (int i = 0; i < 8; i++) {
			float a = float(i) * 0.785398;
			vaza += texture(tela, uv + vec2(cos(a), sin(a) * tamanho.x / tamanho.y) * (i % 2 == 0 ? 0.004 : 0.010)).rgb;
		}
		cor = mix(cor, max(cor, vaza * 0.125) * 0.55 + vaza * 0.125 * 0.45, 0.65 * forca);
	}

	cor = pow(cor, vec3(1.0 / brilho));
	float l = dot(cor, vec3(0.3, 0.59, 0.11));
	// revelacao de filme noturno: sombra puxando pro azul esverdeado, luz pro ambar, preto que nao fecha de vez
	vec3 filme = mix(vec3(l), cor, mix(0.22, 0.83, cor_viva));
	// Curva de copia em papel: pretos densos, luzes com detalhe e tinta vermelha.
	float rubi = smoothstep(0.09, 0.38, cor.r - max(cor.g, cor.b));
	filme = mix(filme, cor, rubi * cor_viva);
	filme = mix(filme, filme * filme * (3.0 - 2.0 * filme), 0.31);
	filme *= 0.89 + 0.09 * smoothstep(0.5, 0.95, l);
	filme *= mix(vec3(0.90, 1.015, 1.09), vec3(1.035, 1.0, 0.925), smoothstep(0.04, 0.62, l));
	filme += vec3(0.024, 0.027, 0.032) * (1.0 - smoothstep(0.0, 0.25, l));
	// camera lenta: a cor vai embora e sobra um sepia, com o vermelho ainda vivo
	float maior = max(cor.r, max(cor.g, cor.b)) + 0.001;
	float vermelho = smoothstep(0.52, 0.80, (cor.r - max(cor.g, cor.b)) / maior) * (1.0 - smoothstep(0.07, 0.24, (cor.g - cor.b) / maior));
	vec3 frio = mix(vec3(l) * vec3(1.10, 0.99, 0.78), cor, mix(0.30, 0.85, vermelho));
	cor = mix(filme, frio * 1.06, lento * 0.85);
	cor = mix(cor, vec3(l) * vec3(0.95, 0.3, 0.26), morto * 0.75);

	float v = 1.0 - smoothstep(0.05, 0.65, r * (1.25 + 0.55 * lento));
	cor *= mix(0.61, 1.0, v);
	vec3 pura = cor;
	if (filtro == 1) {
		// JORNAL: pagina policial. Tinta de chumbo em ponto redondo sobre papel barato, e uma segunda chapa so pro vermelho, um fio fora do lugar
		vec2 px = SCREEN_UV * tamanho;
		float passo = tamanho.y / 200.0;
		float y = dot(cor, vec3(0.3, 0.59, 0.11));
		y = pow(clamp(y * 1.22, 0.0, 1.0), 0.76);
		y = mix(y, y * y * (3.0 - 2.0 * y), 0.45);
		const float DEGRAU = 4.0;
		float d = trama(px, 0.7854, passo);
		// entre um degrau e outro quem faz o meio tom e o tamanho do ponto, com a beirada macia
		float e = y * DEGRAU;
		float base = floor(e);
		float q = (base + smoothstep(-0.16, 0.16, (e - base) - (0.10 + 0.80 * d))) / DEGRAU;
		q = mix(q, y, 0.34);          // um pouco do tom liso por baixo: segura rosto e bicho no escuro
		vec3 tinta = chumbo(q);
		vec3 tom = clamp(cor / max(dot(cor, vec3(0.3, 0.59, 0.11)), 0.03) * dot(tinta, vec3(0.3, 0.59, 0.11)), 0.0, 1.0);
		tinta = mix(tinta, tom, 0.36 * cor_viva);
		vec2 fu = uv + vec2(1.6, -1.0) * (tamanho.y / 1080.0) / tamanho;
		vec2 fb = 1.5 / tamanho;
		vec3 fora = (texture(tela, fu).rgb * 2.0 + texture(tela, fu + fb).rgb + texture(tela, fu - fb).rgb + texture(tela, fu + vec2(fb.x, -fb.y)).rgb + texture(tela, fu + vec2(-fb.x, fb.y)).rgb) / 6.0;
		float mx = max(fora.r, max(fora.g, fora.b)) + 0.001;
		float verm = smoothstep(0.50, 0.80, (fora.r - max(fora.g, fora.b)) / mx) * smoothstep(0.045, 0.14, fora.r) * (1.0 - smoothstep(0.08, 0.26, (fora.g - fora.b) / mx));
		float chapa = smoothstep(-0.14, 0.14, verm * 1.5 - 0.10 - trama(px, 0.2618, passo));
		float cheio = clamp(pow(fora.r, 0.8) * 1.25, 0.16, 1.0);
		tinta = mix(tinta, mix(vec3(0.17, 0.012, 0.012), vec3(0.84, 0.070, 0.045), cheio), chapa * 0.94 * step(0.02, cor_viva));
		float fibra = papel(px / (tamanho.y / 24.0));
		tinta *= 0.92 + 0.17 * fibra;
		tinta += vec3(0.022, 0.020, 0.016) * smoothstep(0.62, 0.80, papel(px / (tamanho.y / 130.0)));
		cor = mix(pura, tinta, forca);
	} else if (filtro == 2) {
		// FITA: linhas de varredura, preto lavado, chiado que corre
		float linha = 0.5 + 0.5 * cos(SCREEN_UV.y * linhas * 6.28318);
		cor *= 1.0 - 0.17 * linha * forca;
		cor = mix(cor, cor * vec3(1.02, 0.99, 1.07) * 0.93 + vec3(0.034, 0.030, 0.050), forca);
		float t = floor(relogio * 30.0);
		float chia = ruido(vec2(floor(SCREEN_UV.x * grade.x * 0.33), casa.y) + t * 13.0) - 0.5;
		cor += chia * 0.075 * forca;
		float risco = step(0.9988, ruido(vec2(casa.y * 1.7, t * 3.1))) * step(0.55, ruido(vec2(floor(SCREEN_UV.x * 36.0), casa.y + t)));
		cor += risco * 0.30 * forca;
		cor = mix(cor, vec3(ruido(vec2(casa.x * 0.2, casa.y) + t)) * 0.55, smoothstep(0.975, 1.0, SCREEN_UV.y) * 0.65 * forca);
	} else if (filtro == 3) {
		// PORAO: imagem de maquina velha. Poucas cores, tudo pontilhado, amarelo doente na luz e verde de mofo na sombra
		vec3 q = pow(clamp(cor * 1.10, 0.0, 1.0), vec3(0.94));
		float y = dot(q, vec3(0.3, 0.59, 0.11));
		q = mix(vec3(y), q, 0.72);
		q *= mix(vec3(0.80, 1.02, 0.86), vec3(1.14, 1.02, 0.74), smoothstep(0.02, 0.45, y));
		q = mix(q, q * q * (3.0 - 2.0 * q), 0.55);
		const vec3 NIVEIS = vec3(11.0, 11.0, 8.0);
		q = floor(q * NIVEIS + bayer(casa)) / NIVEIS;
		cor = mix(pura, q, forca);
	} else if (filtro == 4) {
		// BRUMA: filme forcado no revelador, grao grosso, cor quase nenhuma
		float y = dot(cor, vec3(0.3, 0.59, 0.11));
		vec3 q = mix(vec3(y), cor, 0.42) * mix(vec3(0.95, 1.02, 0.94), vec3(1.05, 1.0, 0.88), smoothstep(0.05, 0.5, y));
		q = q * 0.92 + vec3(0.040, 0.044, 0.040);
		float t = floor(relogio * 18.0);
		vec2 gp = SCREEN_UV * tamanho / 2.4;
		float gr = (ruido(floor(gp) + t * 31.0) + ruido(floor(gp * 0.5 + 0.3) + t * 17.0)) * 0.5 - 0.5;
		q += gr * mix(0.20, 0.11, smoothstep(0.0, 0.6, y));
		cor = mix(pura, q, forca);
	}
	cor = mix(cor, vec3(0.42, 0.02, 0.01), dano * smoothstep(0.06, 0.42, r) * 0.75);

	float g = ruido(floor(FRAGCOORD.xy / 1.5) + floor(relogio * 24.0) * 17.0) - 0.5;
	cor += g * granulado * (0.033 + 0.024 * lento) * (1.0 - 0.5 * l);
	cor *= smoothstep(0.115 * faixa - 0.002, 0.115 * faixa, SCREEN_UV.y) * smoothstep(0.115 * faixa - 0.002, 0.115 * faixa, 1.0 - SCREEN_UV.y);
	COLOR = vec4(cor, 1.0);
}
