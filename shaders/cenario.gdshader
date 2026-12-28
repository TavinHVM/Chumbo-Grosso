shader_type spatial;
#include "res://shaders/cenario.gdshaderinc"

void fragment() {
	vec2 uv = UV / metros;
	vec3 a; float r; float m;
	acabar(texture(cor_tex, uv).rgb * tinta, aspereza * mix(0.7, 1.25, texture(aspereza_tex, uv).r), metal, verniz, COLOR, a, r, m);
	ALBEDO = a; ROUGHNESS = r; METALLIC = m; SPECULAR = 0.45;
	NORMAL_MAP = texture(normal_tex, uv).rgb;
	NORMAL_MAP_DEPTH = relevo;
	CLEARCOAT = verniz * COLOR.a;
	CLEARCOAT_ROUGHNESS = 0.18;
	AO = COLOR.a; AO_LIGHT_AFFECT = 0.25;
	IRRADIANCE = vec4(luz_assada(COLOR), 1.0);
}
