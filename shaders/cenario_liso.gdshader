shader_type spatial;
render_mode cull_disabled;   // parede nunca e transparente por tras
// Cor chapada tirada da paleta: garrafa de molho, cano, fio, caneca...
#include "res://shaders/cenario.gdshaderinc"
uniform sampler2D paleta : source_color, repeat_disable, filter_nearest;
uniform sampler2D paleta_r : repeat_disable, filter_nearest;

void fragment() {
	NORMAL = de_frente(NORMAL, VIEW);
	vec3 p = texture(paleta_r, UV).rgb;
	float risco = texture(aspereza_tex, mundo.xy * 1.7 + mundo.zz * 0.9).r;
	vec3 d; float ao;
	vec3 luz = luz_assada(UV2, COLOR, d, ao);
	if (!FRONT_FACING) { luz = luz_da_sonda(mundo, -frente, -frente, d); ao = max(ao, 0.7); }
	vec3 a; float r; float m;
	acabar(texture(paleta, UV).rgb * mix(0.86, 1.08, risco), p.r * mix(0.75, 1.25, risco), p.g, p.b, ao, a, r, m);
	vec3 vista = normalize(CAMERA_POSITION_WORLD - mundo);
	vec3 np = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	if (UV2.x < -0.5) { vec3 lixo = luz_da_sonda(mundo, np, np, d); }
	ALBEDO = sem_cor(a); ROUGHNESS = r; METALLIC = m; SPECULAR = 0.45;
	CLEARCOAT = verniz_ok(p.b * ao, NORMAL, VIEW);
	CLEARCOAT_ROUGHNESS = 0.15;
	AO = ao; AO_LIGHT_AFFECT = 0.2;
	IRRADIANCE = vec4(luz, 1.0);
	EMISSION = brilho_assado(luz, np, vista, d, r, mix(vec3(0.036), a, m)) + brilho_assado(luz, np, vista, d, 0.2, vec3(0.04)) * p.b;
}
