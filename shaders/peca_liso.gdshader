shader_type spatial;
#include "res://shaders/cenario.gdshaderinc"
uniform sampler2D paleta : source_color, repeat_disable, filter_nearest;
uniform sampler2D paleta_r : repeat_disable, filter_nearest;

uniform sampler2D marcas : repeat_enable, filter_linear_mipmap_anisotropic;
uniform bool gravar = false;
uniform sampler2D cunhos : hint_default_black, repeat_disable, filter_linear_mipmap_anisotropic;
uniform int selo = -1;
uniform vec4 quadro = vec4(0., 0., 1., 1.);

void fragment() {
	NORMAL = de_frente(NORMAL, VIEW);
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
				vec2 numero = vec2((local.x - 1.09) / 0.73, (0.515 - local.y) / 0.215);
				if (local.z < 0.0) { numero.x = 1.0 - numero.x; }
				if (all(greaterThanEqual(numero, vec2(0.0))) && all(lessThanEqual(numero, vec2(1.0)))) {
					float fundo = texture(marcas, numero).b;
					float borda = texture(marcas, numero + vec2(0.003, 0.006)).b;
					a = mix(a, vec3(0.007), fundo) + vec3(0.33, 0.30, 0.24) * max(borda - fundo, 0.0);
					r = mix(r, 0.61, fundo);
				}
			}
		} else {
			a = mix(a, a * 1.9 + 0.012, gasto * 0.55); r = mix(r, r * 0.75, gasto); m = p.g;
			// Textura fosca da borracha. O relevo some na distância.
			float perto = 1.0 - smoothstep(0.003, 0.024, length(fwidth(face)));
			float casca = texture(marcas, face * vec2(6.0, 0.62)).r;
			r = mix(r, 0.65 + casca * 0.23, perto * 0.53);
			a *= mix(1.0, 0.69 + casca * 0.56, perto);
		}
		if (selo >= 0 && q.z > 0.69) {
			vec2 pos = (local.xy - quadro.xy) / (quadro.zw * vec2(1., -1.));
			if (local.z < 0.0) { pos.x = 1.0 - pos.x; }
			if (all(greaterThanEqual(pos, vec2(0.0))) && all(lessThanEqual(pos, vec2(1.0)))) {
				vec2 uv_c = (vec2(float(selo % 2), floor(float(selo)*0.5)) + pos) / vec2(2.,6.);
				float miolo = texture(cunhos, uv_c).r;
				float rebarba = texture(cunhos, uv_c+vec2(0.002, 0.0014)).r;
				float tinta_clara = (selo == 8 || selo == 4) ? 1.0 : 0.0;
				a = mix(a, mix(vec3(0.006,0.004,0.003), vec3(0.59,0.49,0.29), tinta_clara), miolo * (0.52 + 0.46*mao));
				a += vec3(0.47,0.413,0.31) * max(rebarba-miolo,0.0) * (1.0-tinta_clara);
				r = mix(r, 0.69, miolo);
			}
		}
	}
	ALBEDO = a; ROUGHNESS = r; METALLIC = m; SPECULAR = 0.45;
	CLEARCOAT = verniz_ok(p.b * COLOR.a, NORMAL, VIEW);
	CLEARCOAT_ROUGHNESS = 0.15;
	AO = COLOR.a; AO_LIGHT_AFFECT = 0.25;
	vec3 np = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz), d;
	vec3 luz = luz_da_sonda(mundo, np, frente, d);
	if (sonda_n.x > 0.5) {
		IRRADIANCE = vec4(luz, 1.0);
		EMISSION = brilho_assado(luz, np, normalize(CAMERA_POSITION_WORLD - mundo), d, r, mix(vec3(0.036), a, m)) * COLOR.a;
	}
}
