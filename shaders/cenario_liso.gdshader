shader_type spatial;
// Cor chapada tirada da paleta: garrafa de molho, cano, fio, caneca...
#include "res://shaders/cenario.gdshaderinc"
uniform sampler2D paleta : source_color, repeat_disable, filter_nearest;
uniform sampler2D paleta_r : repeat_disable, filter_nearest;

void fragment() {
	vec3 p = texture(paleta_r, UV).rgb;
	float risco = texture(aspereza_tex, mundo.xy * 1.7 + mundo.zz * 0.9).r;
	vec3 a; float r; float m;
	acabar(texture(paleta, UV).rgb, p.r * mix(0.75, 1.2, risco), p.g, p.b, COLOR, a, r, m);
	ALBEDO = a; ROUGHNESS = r; METALLIC = m; SPECULAR = 0.45;
	CLEARCOAT = p.b * COLOR.a;
	CLEARCOAT_ROUGHNESS = 0.15;
	AO = COLOR.a; AO_LIGHT_AFFECT = 0.25;
	IRRADIANCE = vec4(luz_assada(COLOR), 1.0);
}
