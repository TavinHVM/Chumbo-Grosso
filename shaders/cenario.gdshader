shader_type spatial;
render_mode cull_disabled;   // parede nunca e transparente por tras
#include "res://shaders/cenario.gdshaderinc"

uniform float reboco = 0.0;

// A agua desce junto a cantos, se acumula na base e escurece a argamassa.
vec3 umidade(vec3 cor, float ao) {
	vec2 p = vec2(dot(mundo.xz, abs(frente.zx)), mundo.y);
	float parede = 1.0 - smoothstep(0.35, 0.75, abs(frente.y));
	float mancha = texture(mancha_tex, p * vec2(0.38, 0.33)).r;
	float veio = texture(mancha_tex, p * vec2(2.6, 0.16) + mancha * 0.02).r;
	float sal = texture(mancha_tex, p * 2.1 + 0.26).r;
	float onde = smoothstep(0.40, 0.74, texture(mancha_tex, p * vec2(0.085, 0.06) + 0.37).r);   // goteira nao cai na cidade inteira
	float chao = mundo.y < -0.6 ? 0.45 : 1.0 - smoothstep(0.05, 0.98, mundo.y + (mancha - 0.5) * 1.2);
	float escorre = smoothstep(0.4, 0.72, veio * 0.5 + mancha * 0.36 + sal * 0.14) * mix(0.12, 1.0, onde);
	float limo = clamp(0.35 * (1.0 - ao) + chao * mix(0.34, 0.62, onde) + escorre * 0.52, 0.0, 1.0);
	vec3 tinta_velha = mix(vec3(0.96, 0.97, 0.94), vec3(0.36, 0.33, 0.26), limo);
	return cor * mix(vec3(0.95), tinta_velha, parede);
}

void fragment() {
	NORMAL = de_frente(NORMAL, VIEW);
	TANGENT = eixo_bom(TANGENT, NORMAL); BINORMAL = eixo_bom(BINORMAL, TANGENT);
	vec2 uv = UV / metros;
	vec3 d; float ao;
	vec3 luz = luz_assada(UV2, COLOR, d, ao);
	if (!FRONT_FACING) { luz = luz_da_sonda(mundo, -frente, -frente, d); ao = max(ao, 0.7); }
	vec3 a; float r; float m;
	acabar(texture(cor_tex, uv).rgb * tinta, aspereza * mix(0.7, 1.25, texture(aspereza_tex, uv).r), metal, verniz, ao, a, r, m);
	if (reboco > 0.5) {
		a = umidade(a, ao);
		r = max(r, 0.49);
	}
	vec3 t = texture(normal_tex, uv).rgb * 2.0 - 1.0;
	t.xy *= relevo;
	vec3 np = normalize((INV_VIEW_MATRIX * vec4(TANGENT * t.x + BINORMAL * t.y + NORMAL * sqrt(max(1.0 - dot(t.xy, t.xy), 0.04)), 0.0)).xyz);
	if (any(isnan(np))) { np = frente; }
	vec3 vista = normalize(CAMERA_POSITION_WORLD - mundo);
	ALBEDO = sem_cor(a); ROUGHNESS = r; METALLIC = m; SPECULAR = 0.45;
	NORMAL_MAP = texture(normal_tex, uv).rgb;
	NORMAL_MAP_DEPTH = relevo;
	CLEARCOAT = verniz_ok(verniz * ao, NORMAL, VIEW);
	CLEARCOAT_ROUGHNESS = 0.18;
	AO = ao; AO_LIGHT_AFFECT = 0.2;
	luz = no_relevo(luz, d, frente, np);
	IRRADIANCE = vec4(luz, 1.0);
	EMISSION = brilho_assado(luz, np, vista, d, r, mix(vec3(0.036), a, m)) + brilho_assado(luz, frente, vista, d, 0.22, vec3(0.04)) * verniz;
}
