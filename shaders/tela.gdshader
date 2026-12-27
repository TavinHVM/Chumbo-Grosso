shader_type canvas_item;
// Acabamento da imagem: granulado de filme, vinheta, cor, e o clima da camera lenta e do dano.

uniform sampler2D tela : hint_screen_texture, repeat_disable, filter_linear;
uniform float lento : hint_range(0.0, 1.0) = 0.0;
uniform float dano : hint_range(0.0, 1.0) = 0.0;
uniform float morto : hint_range(0.0, 1.0) = 0.0;
uniform float relogio = 0.0;

float ruido(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

void fragment() {
	vec2 uv = SCREEN_UV;
	vec2 c = uv - 0.5;
	float r = dot(c, c);
	vec2 desvio = c * r * (0.004 + 0.022 * lento + 0.02 * dano);
	vec3 cor;
	cor.r = texture(tela, uv + desvio).r;
	cor.g = texture(tela, uv).g;
	cor.b = texture(tela, uv - desvio).b;

	float l = dot(cor, vec3(0.3, 0.59, 0.11));
	vec3 filme = mix(cor, mix(vec3(l) * vec3(0.86, 0.97, 1.1), cor, 0.72), 1.0);
	filme = mix(filme, filme * filme * (3.0 - 2.0 * filme), 0.12);
	vec3 frio = mix(vec3(l) * vec3(1.08, 0.98, 0.80), cor, 0.45);
	cor = mix(filme, frio * 1.06, lento);
	cor = mix(cor, vec3(l) * vec3(0.95, 0.3, 0.26), morto * 0.75);

	float v = smoothstep(0.75, 0.12, r * (1.25 + 0.55 * lento));
	cor *= mix(0.6, 1.0, v);
	cor = mix(cor, vec3(0.42, 0.02, 0.01), dano * smoothstep(0.06, 0.42, r) * 0.75);

	float g = ruido(floor(FRAGCOORD.xy / 1.5) + floor(relogio * 24.0) * 17.0) - 0.5;
	cor += g * (0.038 + 0.03 * lento) * (1.0 - 0.5 * l);
	COLOR = vec4(cor, 1.0);
}
