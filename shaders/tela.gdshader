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

float ruido(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

void fragment() {
	vec2 uv = SCREEN_UV;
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
	cor = mix(cor, vec3(0.42, 0.02, 0.01), dano * smoothstep(0.06, 0.42, r) * 0.75);

	float g = ruido(floor(FRAGCOORD.xy / 1.5) + floor(relogio * 24.0) * 17.0) - 0.5;
	cor += g * granulado * (0.033 + 0.024 * lento) * (1.0 - 0.5 * l);
	cor *= smoothstep(0.115 * faixa - 0.002, 0.115 * faixa, SCREEN_UV.y) * smoothstep(0.115 * faixa - 0.002, 0.115 * faixa, 1.0 - SCREEN_UV.y);
	COLOR = vec4(cor, 1.0);
}
