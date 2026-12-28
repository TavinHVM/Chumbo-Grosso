shader_type canvas_item;
render_mode unshaded;

// Silhuetas da cidade e chuva no vidro, sem carregar os recursos das fases.
float ruido(vec2 p) {
	vec3 a = fract(vec3(p.xyx) * 0.1031);
	a += dot(a, a.yzx + 33.33);
	return fract((a.x + a.y) * a.z);
}

float chuva(vec2 p, float velocidade, float densidade) {
	vec2 g = vec2(p.x + 0.092 * p.y, p.y - TIME * velocidade);
	g *= vec2(densidade, 5.5);
	vec2 casa = floor(g);
	vec2 gota = fract(g);
	float r = ruido(casa);
	float fio = 1.0 - smoothstep(0.012, 0.16, abs(gota.x - mix(0.18, 0.82, r)));
	return fio * max(0.0, 1.0 - abs(gota.y - 0.52) * 3.0) * step(0.65, r);
}

vec3 predios(vec3 cor, vec2 p, float distancia, float semente) {
	vec2 q = vec2(p.x, 1.0 - p.y) * distancia;
	float bloco = floor(q.x);
	float altura = 0.38 + 2.2 * ruido(vec2(bloco, semente));
	float margem = abs(fract(q.x) - 0.5);
	float silhueta = (1.0 - smoothstep(altura, altura + 0.012, q.y)) * (1.0 - smoothstep(0.46, 0.472, margem));
	vec2 janela = q * vec2(8.0, 11.0);
	float luz = ruido(floor(janela) + semente);
	float brilho = 1.0 - smoothstep(0.19, 0.4, length((fract(janela) - 0.5) * vec2(1.0, 1.7)));
	vec3 luzes = vec3(0.73, 0.53, 0.32) * brilho * smoothstep(0.885, 1.0, luz);
	vec3 parede = vec3(0.028, 0.037, 0.048) + 0.04 * ruido(vec2(bloco, semente + 2.6));
	return mix(cor, parede + luzes, silhueta);
}

void fragment() {
	vec2 p = UV;
	p.x *= SCREEN_PIXEL_SIZE.y / SCREEN_PIXEL_SIZE.x;
	vec2 centro = vec2(SCREEN_PIXEL_SIZE.y / SCREEN_PIXEL_SIZE.x * 0.5, 0.5);
	float leste = exp(-4.4 * distance(p, centro + vec2(0.58, 0.19)));
	vec3 ceu = mix(vec3(0.013, 0.019, 0.023), vec3(0.118, 0.145, 0.179), smoothstep(0.0, 0.83, UV.y));
	ceu += vec3(0.36, 0.135, 0.053) * leste;
	ceu = predios(ceu, p, 6.7, 12.0);
	ceu = predios(ceu, p, 8.3, 6.0) * 0.93;
	ceu *= 0.38 + 0.62 * smoothstep(0.18, 0.58, distance(p, centro));
	ceu += vec3(0.87, 0.91, 1.0) * (0.055 * chuva(p, 0.61, 346.0) + 0.086 * chuva(p + vec2(0.2), 0.88, 183.0));
	ceu *= 1.0 - 0.48 * dot(UV - 0.5, UV - 0.5);
	ceu += 0.029 * (ruido(floor(FRAGCOORD.xy)) - 0.5);
	COLOR = vec4(ceu, 1.0);
}
