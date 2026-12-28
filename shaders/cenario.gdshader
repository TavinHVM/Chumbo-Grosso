shader_type spatial;
#include "res://shaders/cenario.gdshaderinc"

void fragment() {
	TANGENT = eixo_bom(TANGENT, NORMAL); BINORMAL = eixo_bom(BINORMAL, TANGENT);
	vec2 uv = UV / metros;
	vec3 d; float ao;
	vec3 luz = luz_assada(UV2, COLOR, d, ao);
	vec3 a; float r; float m;
	acabar(texture(cor_tex, uv).rgb * tinta, aspereza * mix(0.7, 1.25, texture(aspereza_tex, uv).r), metal, verniz, ao, a, r, m);
	vec3 t = texture(normal_tex, uv).rgb * 2.0 - 1.0;
	t.xy *= relevo;
	vec3 np = normalize((INV_VIEW_MATRIX * vec4(TANGENT * t.x + BINORMAL * t.y + NORMAL * sqrt(max(1.0 - dot(t.xy, t.xy), 0.04)), 0.0)).xyz);
	if (any(isnan(np))) { np = frente; }
	vec3 vista = normalize(CAMERA_POSITION_WORLD - mundo);
	ALBEDO = a; ROUGHNESS = r; METALLIC = m; SPECULAR = 0.45;
	NORMAL_MAP = texture(normal_tex, uv).rgb;
	NORMAL_MAP_DEPTH = relevo;
	CLEARCOAT = verniz * ao;
	CLEARCOAT_ROUGHNESS = 0.18;
	AO = ao; AO_LIGHT_AFFECT = 0.2;
	luz = no_relevo(luz, d, frente, np);
	IRRADIANCE = vec4(luz, 1.0);
	EMISSION = brilho_assado(luz, np, vista, d, r, mix(vec3(0.036), a, m)) + brilho_assado(luz, frente, vista, d, 0.22, vec3(0.04)) * verniz;
}
