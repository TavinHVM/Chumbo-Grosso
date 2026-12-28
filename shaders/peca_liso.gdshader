shader_type spatial;
#include "res://shaders/cenario.gdshaderinc"
uniform sampler2D paleta : source_color, repeat_disable, filter_nearest;
uniform sampler2D paleta_r : repeat_disable, filter_nearest;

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
			a = mix(a, max(a, vec3(0.40, 0.385, 0.36)), gasto * 0.85); r = mix(r, 0.27, gasto * 0.8); m = mix(p.g, 0.95, gasto);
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
