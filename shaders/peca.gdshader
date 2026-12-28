shader_type spatial;
// Coisa solta: mesma textura do cenario, com a luz do lugar vinda das sondas
#include "res://shaders/cenario.gdshaderinc"

void fragment() {
	TANGENT = eixo_bom(TANGENT, NORMAL); BINORMAL = eixo_bom(BINORMAL, TANGENT);
	vec2 uv = metros < 0.0 ? UV.yx / -metros : UV / metros;   // negativo: veio da madeira em pe
	vec3 a; float r; float m;
	acabar(texture(cor_tex, uv).rgb * tinta, aspereza * mix(0.7, 1.25, texture(aspereza_tex, uv).r), metal, verniz, COLOR.a, a, r, m);
	vec3 t = texture(normal_tex, uv).rgb * 2.0 - 1.0;
	t.xy *= relevo;
	vec3 np = normalize((INV_VIEW_MATRIX * vec4(TANGENT * t.x + BINORMAL * t.y + NORMAL * sqrt(max(1.0 - dot(t.xy, t.xy), 0.04)), 0.0)).xyz);
	if (any(isnan(np))) { np = frente; }
	ALBEDO = a; ROUGHNESS = r; METALLIC = m; SPECULAR = 0.45;
	NORMAL_MAP = texture(normal_tex, uv).rgb;
	NORMAL_MAP_DEPTH = relevo;
	CLEARCOAT = verniz * COLOR.a;
	CLEARCOAT_ROUGHNESS = 0.18;
	AO = COLOR.a; AO_LIGHT_AFFECT = 0.25;
	vec3 d;
	vec3 luz = luz_da_sonda(mundo, np, frente, d);
	if (sonda_n.x > 0.5) {
		IRRADIANCE = vec4(luz, 1.0);
		EMISSION = brilho_assado(luz, np, normalize(CAMERA_POSITION_WORLD - mundo), d, r, mix(vec3(0.036), a, m)) * COLOR.a;
	}
}
