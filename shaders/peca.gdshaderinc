// O acabamento das coisas soltas: mesma textura do cenario, com a luz do lugar vinda das sondas
#include "res://shaders/cenario.gdshaderinc"

void fragment() {
	NORMAL = de_frente(NORMAL, VIEW);
	TANGENT = eixo_bom(TANGENT, NORMAL); BINORMAL = eixo_bom(BINORMAL, TANGENT);
	vec2 uv = metros < 0.0 ? UV.yx / -metros : UV / metros;   // negativo: veio da madeira em pe
	vec3 a; float r; float m;
	acabar(texture(cor_tex, uv).rgb * tinta, aspereza * mix(0.7, 1.25, texture(aspereza_tex, uv).r), metal, verniz, COLOR.a, a, r, m);
	vec3 t = texture(normal_tex, uv).rgb * 2.0 - 1.0;
	t.xy *= relevo;
	if (COLOR.g > 0.5) {
		// Óleo, veio fino e desgaste das quinas nas coronhas.
		float veio_fino = texture(mancha_tex, uv * vec2(0.37, 5.3)).r;
		a *= vec3(0.79, 0.83, 0.82) * mix(0.62, 1.48, veio_fino);
		a = mix(a, vec3(0.44,0.246,0.109), COLOR.r * 0.28);
		r = clamp(r * 0.65 + 0.17 + 0.19 * veio_fino, 0.31, 0.79);
	}
	if (COLOR.g > 0.5 && metros < 0.0 && abs(local_n.z) > 0.68) {
		// Xadrez entalhado no miolo de madeira. A borda do punho fica lisa.
		vec2 p = vec2(local.x - 0.27 * local.y + 0.044, local.y + 0.306);
		float miolo = 1.0 - smoothstep(0.80, 1.0, length(p * vec2(5.85, 2.75)));
		vec2 malha = vec2(p.x + p.y * 0.65, p.x - p.y * 0.65) * 36.0;
		vec2 corte = abs(fract(malha) - 0.5);
		float veio = smoothstep(0.19, 0.49, max(corte.x, corte.y));
		miolo *= 1.0 - smoothstep(0.16, 0.71, fwidth(malha.x));
		a *= vec3(0.72, 0.74, 0.69) * mix(1.0, 0.98 - veio * 0.68, miolo);
		r = mix(r, 0.49 + veio * 0.26, miolo);
		t.xy += sin(malha * 6.28318) * miolo * 0.14;
	}
	vec3 np = normalize((INV_VIEW_MATRIX * vec4(TANGENT * t.x + BINORMAL * t.y + NORMAL * sqrt(max(1.0 - dot(t.xy, t.xy), 0.04)), 0.0)).xyz);
	if (any(isnan(np))) { np = frente; }
	ALBEDO = sem_cor(a); ROUGHNESS = r; METALLIC = m; SPECULAR = 0.45;
	NORMAL_MAP = vec3(t.xy * 0.5 + 0.5, 1.0);
	NORMAL_MAP_DEPTH = 1.0;
	CLEARCOAT = verniz_ok(verniz * COLOR.a, NORMAL, VIEW);
	CLEARCOAT_ROUGHNESS = 0.18;
	AO = COLOR.a; AO_LIGHT_AFFECT = 0.25;
	vec3 d;
	vec3 luz = luz_da_sonda(mundo, np, frente, d);
	if (sonda_n.x > 0.5) {
		IRRADIANCE = vec4(luz, 1.0);
		EMISSION = brilho_assado(luz, np, normalize(CAMERA_POSITION_WORLD - mundo), d, r, mix(vec3(0.036), a, m)) * COLOR.a;
	}
}
