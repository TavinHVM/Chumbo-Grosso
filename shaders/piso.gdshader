shader_type spatial;
// Chao com reflexo planar: caquinho encerado dentro do bar, asfalto com poca e pingo de chuva fora.

#include "res://shaders/sonda.gdshaderinc"
global uniform highp sampler2D chao_luz : repeat_disable, filter_linear;
global uniform sampler2D chao_dir : repeat_disable, filter_linear;
global uniform vec4 chao_area;      // x, z, largura, fundo; largura 0 = fase sem mapa
global uniform sampler2D espelho : repeat_disable, filter_linear;
global uniform float espelho_forca;

uniform sampler2D cor_tex : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D normal_tex : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D aspereza_tex : repeat_enable, filter_linear_mipmap;
uniform sampler2D pocas_tex : repeat_enable, filter_linear_mipmap;
uniform vec3 tinta : source_color = vec3(1.0);
uniform float metros = 2.6;
uniform float relevo = 1.0;
uniform float molhado : hint_range(0.0, 1.0) = 0.0;   // 0 encerado, 1 rua com chuva
uniform float reflexo : hint_range(0.0, 1.0) = 0.5;
uniform bool espelho_srgb = false;

varying vec3 mundo;

void vertex() {
	mundo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	TANGENT = vec3(1.0, 0.0, 0.0);
	BINORMAL = vec3(0.0, 0.0, 1.0);
}

vec2 acaso2(vec2 p) {
	return fract(sin(vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)))) * 43758.5453);
}

// aneis de pingo batendo na poca
vec2 pingos(vec2 p, float t) {
	vec2 soma = vec2(0.0);
	for (int k = 0; k < 2; k++) {
		vec2 q = p * (3.1 + float(k) * 1.7) + float(k) * 7.3;
		vec2 c = floor(q);
		vec2 r = acaso2(c + float(k) * 19.0);
		float fase = fract(t * (0.9 + r.x * 0.5) + r.y);
		vec2 d = fract(q) - 0.5 - (r - 0.5) * 0.4;
		float dist = length(d);
		float onda = sin((dist - fase * 0.42) * 52.0) * smoothstep(0.07, 0.0, abs(dist - fase * 0.42)) * (1.0 - fase);
		soma += d / max(dist, 0.001) * onda;
	}
	return soma;
}

void fragment() {
	TANGENT = eixo_bom(TANGENT, NORMAL); BINORMAL = eixo_bom(BINORMAL, TANGENT);
	vec2 uv = mundo.xz / metros;
	vec3 c = texture(cor_tex, uv).rgb * tinta;
	vec3 n = texture(normal_tex, uv).rgb;
	float r = texture(aspereza_tex, uv).r;
	float agua = texture(pocas_tex, mundo.xz / 7.5).r;
	float remendo = texture(pocas_tex, mundo.xz * 0.29 + 0.18).r;
	float poca = smoothstep(0.29, 0.76, agua * 0.7 + remendo * 0.3) * molhado;
	// Cera velha entre os caquinhos, asfalto rachado entre as laminas de agua.
	c = mix(vec3(dot(c, vec3(0.30, 0.59, 0.11))), c, mix(0.38, 0.91, molhado));
	c *= mix(0.62, 1.15, remendo);
	vec2 torto = (n.xy * 2.0 - 1.0) * relevo;
	torto = mix(torto, torto * 0.18, poca);
	if (molhado > 0.0) {
		torto += pingos(mundo.xz, TIME) * 0.35 * (0.25 + poca);
	}
	c *= mix(1.0, 0.45, molhado * (0.55 + 0.45 * poca));
	float asp = mix(r, 0.05, poca);
	asp = mix(asp, asp * 0.73, molhado);

	vec3 vista = normalize(CAMERA_POSITION_WORLD - mundo);
	float fres = 0.05 + 0.95 * pow(1.0 - clamp(vista.y, 0.0, 1.0), 4.0);
	vec2 tela = vec2(SCREEN_UV.x, 1.0 - SCREEN_UV.y);
	float longe = clamp(length(CAMERA_POSITION_WORLD - mundo) * 0.12, 0.25, 1.0);
	vec2 d = torto * 0.047 / longe;
	vec3 refl = vec3(0.0);
	float borra = 0.0012 + 0.011 * asp;
	for (int i = 0; i < 6; i++) {
		float a = float(i) * 1.0472 + 0.4;
		vec3 s = texture(espelho, tela + d + vec2(cos(a) * 0.6, sin(a) * 1.4) * borra * (0.5 + 0.5 * float(i % 2))).rgb;
		// no recomeco o espelho ainda nao foi desenhado e a memoria dele vem com lixo
		if (any(isnan(s)) || any(isinf(s))) { s = vec3(0.0); }
		s = clamp(s, vec3(0.0), vec3(30.0));
		refl += espelho_srgb ? pow(s, vec3(2.2)) : s;
	}
	refl /= espelho_srgb ? 3.0 : 6.0;   // no modo leve o espelho vem mais escuro
	float quanto = mix(0.77, 1.0, poca) * reflexo * espelho_forca * mix(1.0 - asp * 0.9, 1.0, poca) * mix(fres, 0.25 + 0.75 * fres, 0.35);

	vec3 luz = vec3(0.0), dl = vec3(0.0), np = normalize(vec3(torto.x, 1.0, torto.y));
	float ao = 1.0;
	if (chao_area.z > 0.5) {
		vec2 m = (mundo.xz - chao_area.xy) / chao_area.zw;
		luz = max(texture(chao_luz, m).rgb, vec3(0.0)) * claridade;
		vec4 q = texture(chao_dir, m);
		dl = q.rgb * 2.0 - 1.0; ao = q.a;
		float k = min(length(dl), 1.0);
		vec3 l = dl / max(length(dl), 0.001);
		luz *= mix(1.0, clamp(max(dot(np, l), 0.0) / max(l.y, 0.22), 0.0, 1.9), k * 0.9);
		float mancha = texture(pocas_tex, mundo.xz * 0.061 + 0.3).r;
		c *= mix(0.55, 1.0, smoothstep(0.1, 0.75, ao)) * mix(0.82, 1.06, mancha);
		quanto *= mix(0.35, 1.0, smoothstep(0.0, 0.6, ao));
		IRRADIANCE = vec4(luz, 1.0);
		AO = ao; AO_LIGHT_AFFECT = 0.25;
	}
	ALBEDO = sem_cor(c * (1.0 - quanto * 0.6));
	ROUGHNESS = clamp(asp, 0.04, 1.0);
	SPECULAR = mix(0.5, 0.35, espelho_forca);
	NORMAL_MAP = vec3(torto * 0.5 + 0.5, 1.0);
	NORMAL_MAP_DEPTH = 1.0;
	EMISSION = refl * quanto + brilho_assado(luz, np, vista, dl, asp, vec3(0.04)) * (1.0 - quanto * 0.7);
}
