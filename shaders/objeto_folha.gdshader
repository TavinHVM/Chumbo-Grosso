shader_type spatial;
render_mode cull_disabled;
// Peca com textura propria (arma, movel, cacareco): cor, relevo e aspereza de uma imagem so, com a luz do lugar vinda das sondas
#include "res://shaders/sonda.gdshaderinc"
uniform sampler2D cor_tex : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D normal_tex : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D orm_tex : hint_default_white, repeat_enable, filter_linear_mipmap_anisotropic;
uniform vec3 tinta : source_color = vec3(1.0);
uniform float brilho = 1.0;            // multiplica a aspereza
uniform float relevo = 1.0;
uniform float recorte = 0.0;           // folha, pano rasgado: corta pelo alfa
global uniform float rua_molhada;

varying vec3 mundo;
varying vec3 frente;

void vertex() {
	mundo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	frente = normalize(mat3(MODEL_MATRIX) * NORMAL);
}

void fragment() {
	TANGENT = eixo_bom(TANGENT, NORMAL); BINORMAL = eixo_bom(BINORMAL, TANGENT);
	vec4 c = texture(cor_tex, UV);
	if (recorte > 0.0 && c.a < recorte) { discard; }
	vec3 a = c.rgb * tinta;
	vec3 orm = texture(orm_tex, UV).rgb;
	float r = clamp(orm.g * brilho, 0.05, 1.0), m = orm.b;
	vec3 t = texture(normal_tex, UV).rgb * 2.0 - 1.0;
	t.xy *= relevo;
	vec3 geo = FRONT_FACING ? NORMAL : -NORMAL;
	vec3 np = normalize((INV_VIEW_MATRIX * vec4(TANGENT * t.x + BINORMAL * t.y + geo * sqrt(max(1.0 - dot(t.xy, t.xy), 0.04)), 0.0)).xyz);
	if (any(isnan(np))) { np = frente; }
	float chuva = smoothstep(rua_molhada, rua_molhada + 0.25, mundo.z) * smoothstep(-0.2, 0.5, np.y) * (1.0 - m);
	a *= mix(1.0, 0.66, chuva);
	r = mix(r, r * 0.45, chuva);
	ALBEDO = a; ROUGHNESS = r; METALLIC = m; SPECULAR = 0.5;
	NORMAL_MAP = vec3(t.xy * 0.5 + 0.5, 1.0);
	NORMAL_MAP_DEPTH = 1.0;
	AO = orm.r; AO_LIGHT_AFFECT = 0.35;
	vec3 d;
	vec3 luz = luz_da_sonda(mundo, np, FRONT_FACING ? frente : -frente, d);
	if (sonda_n.x > 0.5) {
		IRRADIANCE = vec4(luz, 1.0);
		EMISSION = brilho_assado(luz, np, normalize(CAMERA_POSITION_WORLD - mundo), d, r, mix(vec3(0.04), a, m)) * orm.r;
	}
}
