shader_type spatial;
#include "res://shaders/cenario.gdshaderinc"
uniform sampler2D paleta : source_color, repeat_disable, filter_nearest;
uniform sampler2D paleta_r : repeat_disable, filter_nearest;

uniform sampler2D marcas : repeat_enable, filter_linear_mipmap_anisotropic;
uniform bool gravar = false;

void fragment() {
	vec3 p = texture(paleta_r, UV).rgb;
	float risco = texture(aspereza_tex, mundo.xy * 1.7 + mundo.zz * 0.9).r;
	vec3 a; float r; float m;
	acabar(texture(paleta, UV).rgb, p.r * mix(0.75, 1.2, risco), p.g, p.b, COLOR.a, a, r, m);
	if (COLOR.g > 0.5) {
		// arma: risco fino do uso, mao suja, e a oxidacao comida na quina ate aparecer o aco
		vec3 q = abs(local_n);
		vec2 face = q.z > 0.6 ? local.xy : (q.y > 0.6 ? local.xz : local.zy);
		float fino = texture(aspereza_tex, face * vec2(0.55, 0.9)).r, mao = texture(mancha_tex, face * 0.33 + 0.2).r;
		float risca = texture(aspereza_tex, face * vec2(0.12, 2.3) + 0.4).r;
		a = texture(paleta, UV).rgb * mix(0.78, 1.18, mao) * mix(0.75, 1.0, COLOR.a);
		r = clamp(p.r * mix(0.72, 1.45, fino * 0.6 + mao * 0.4), 0.08, 1.0);
		float gasto = max(COLOR.r * smoothstep(0.30, 0.58, 0.18 + fino * 0.4 + mao * 0.35), smoothstep(0.70, 0.86, risca) * 0.22 * step(0.4, p.g));
		if (p.g > 0.4) {
			vec2 uso = texture(marcas, face * vec2(0.79, 2.55)).rg;
			float luz = dot(a, vec3(0.30, 0.59, 0.11));
			a = mix(a * 0.66, a * vec3(1.21, 1.30, 1.39) + vec3(0.014, 0.017, 0.022), 1.0 - smoothstep(0.07, 0.35, luz));
			a *= mix(0.67, 1.38, uso.r);
			r = clamp(0.215 + r * 0.53 + (uso.r - 0.5) * 0.17, 0.19, 0.64);
			gasto = clamp(gasto * 0.78 + uso.g * 0.58, 0.0, 1.0);
			a = mix(a, max(a, vec3(0.40, 0.385, 0.36)), gasto * 0.85); r = mix(r, 0.27, gasto * 0.8); m = mix(p.g, 0.95, gasto);
			// Letras e frisos acompanham a peca movel em todo o recuo.
			if (gravar && q.z > 0.85) {
				vec2 selo = vec2((local.x - 1.09) / 0.73, (0.515 - local.y) / 0.215);
				if (local.z < 0.0) { selo.x = 1.0 - selo.x; }
				if (all(greaterThanEqual(selo, vec2(0.0))) && all(lessThanEqual(selo, vec2(1.0)))) {
					float fundo = texture(marcas, selo).b;
					float borda = texture(marcas, selo + vec2(0.003, 0.006)).b;
					a = mix(a, vec3(0.007), fundo) + vec3(0.33, 0.30, 0.24) * max(borda - fundo, 0.0);
					r = mix(r, 0.61, fundo);
				}
			}
		} else {
			a = mix(a, a * 1.9 + 0.012, gasto * 0.55); r = mix(r, r * 0.75, gasto); m = p.g;
		}
	}
	ALBEDO = a; ROUGHNESS = r; METALLIC = m; SPECULAR = 0.45;
	CLEARCOAT = p.b * COLOR.a;
	CLEARCOAT_ROUGHNESS = 0.15;
	AO = COLOR.a; AO_LIGHT_AFFECT = 0.25;
	vec3 np = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz), d;
	vec3 luz = luz_da_sonda(mundo, np, frente, d);
	if (sonda_n.x > 0.5) {
		IRRADIANCE = vec4(luz, 1.0);
		EMISSION = brilho_assado(luz, np, normalize(CAMERA_POSITION_WORLD - mundo), d, r, mix(vec3(0.036), a, m)) * COLOR.a;
	}
}
