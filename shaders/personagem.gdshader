shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
// Gente: foto na pele e na roupa, relevo, pele com luz por dentro e um contorno frio discreto.
#include "res://shaders/sonda.gdshaderinc"
uniform sampler2D foto : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D relevo_tex : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D grao : hint_default_white, repeat_enable, filter_linear_mipmap;
uniform sampler2D orm : hint_default_white, repeat_enable, filter_linear_mipmap_anisotropic;   // oclusao, aspereza, metal
uniform float usa_orm = 0.0;
uniform vec3 tom : source_color = vec3(1.0);
uniform float relevo = 0.0;
uniform float aspereza = 0.7;
uniform float pele = 0.0;
uniform float verniz = 0.0;
uniform vec3 cor_contorno : source_color = vec3(0.45, 0.6, 0.85);
uniform float contorno = 0.14;
uniform bool sobretudo = false;
uniform bool rosto = false;
uniform float dor = 0.0;
uniform float sumico = 0.0;

varying vec3 mundo;
void vertex() { mundo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

// Costas do sobretudo no molde da roupa. As pregas se abrem abaixo da pala.
vec3 couro(vec2 uv, float poro) {
	vec2 p = vec2(uv.x - 0.5, uv.y);
	float eixo = abs(p.x);
	float largura = 0.118 - 0.041 * smoothstep(0.24, 0.39, p.y);
	float costas = (1.0 - smoothstep(largura, largura + 0.012, eixo)) * (1.0 - smoothstep(0.392, 0.443, p.y));
	float pala = p.y - 0.192 - 1.17 * p.x * p.x;
	float dobra = sin(175.0 * p.x + 1.7 * sin(11.0 * p.y + p.x * 41.0) + 0.4 * sin(33.0 * p.y));
	dobra += 0.45 * sin(318.0 * p.x - 4.0 * cos(18.0 * p.y + p.x * 22.0));
	dobra *= 0.5 + 0.5 * smoothstep(0.02, 0.1, abs(pala));
	float corte = min(eixo, abs(pala));
	float linha = (1.0 - smoothstep(0.0008, 0.0027, corte)) * 0.52;
	float pesponto = (1.0 - smoothstep(0.0, 0.0014, abs(corte - 0.004))) * (0.6 + 0.4 * sin(880.0 * (p.y + eixo)));
	float luz = 1.26 + dobra * 0.32 - linha + pesponto * 0.92 + (poro - 0.5) * 0.43;
	return vec3(mix(1.08, luz, costas), dobra * costas, costas);
}

void fragment() {
	TANGENT = eixo_bom(TANGENT, NORMAL); BINORMAL = eixo_bom(BINORMAL, TANGENT);
	if (sumico > 0.01) {
		// peneira 4x4: fica meio transparente sem precisar ordenar nada
		ivec2 q = ivec2(FRAGCOORD.xy) % 4;
		int b = (q.x ^ q.y) * 2 % 4 * 4 + q.y % 2 * 2 + (q.x ^ q.y) / 2 % 2 * 4 + q.x / 2;
		if (float(b % 16) / 16.0 < sumico) { discard; }
	}
	if (!(dot(NORMAL, NORMAL) > 0.001)) { NORMAL = VIEW; }   // ponta de malha sem normal
	vec4 f = texture(foto, UV);
	float g = texture(grao, UV * 5.0).r;
	ALBEDO = f.rgb * tom;
	ROUGHNESS = clamp(aspereza + (g - 0.5) * 0.35, 0.05, 1.0);
	vec3 o = texture(orm, UV).rgb;
	ROUGHNESS = mix(ROUGHNESS, clamp(o.g + (g - 0.5) * 0.12, 0.05, 1.0), usa_orm);
	METALLIC = o.b * usa_orm;
	AO = mix(1.0, o.r, usa_orm);
	AO_LIGHT_AFFECT = 0.35;
	SPECULAR = 0.45;
	NORMAL_MAP = texture(relevo_tex, UV).rgb;
	NORMAL_MAP_DEPTH = relevo;
	if (sobretudo) {
		vec3 pano = couro(UV, g);
		ALBEDO *= pano.x;
		NORMAL_MAP.xy = clamp(NORMAL_MAP.xy + vec2(pano.y * 0.102, 0.018 * (g - 0.5)), vec2(0.02), vec2(0.98));
		ROUGHNESS = mix(ROUGHNESS, 0.51 + 0.13 * g + 0.052 * pano.y, pano.z);
	}
	if (rosto) {
		ALBEDO *= mix(0.87, 1.09, g);
		ROUGHNESS = clamp(ROUGHNESS + (g - 0.5) * 0.23, 0.42, 0.78);
		SPECULAR = 0.32;
	}
	CLEARCOAT = verniz;
	CLEARCOAT_ROUGHNESS = 0.12;
#if CURRENT_RENDERER == RENDERER_FORWARD_PLUS
	SSS_STRENGTH = pele;
#endif
	float borda = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.5);
	vec3 t = NORMAL_MAP * 2.0 - 1.0;
	t.xy *= relevo;
	vec3 nm = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec3 np = relevo > 0.0 ? normalize((INV_VIEW_MATRIX * vec4(TANGENT * t.x + BINORMAL * t.y + NORMAL * sqrt(max(1.0 - dot(t.xy, t.xy), 0.04)), 0.0)).xyz) : nm;
	if (any(isnan(np))) { np = nm; }
	vec3 d, luz = luz_da_sonda(mundo, np, nm, d);
	EMISSION = vec3(0.9, 0.12, 0.05) * dor * 0.025;
	if (sonda_n.x > 0.5) {
		IRRADIANCE = vec4(luz * (rosto ? 1.42 : 1.16), 1.0);
		// Um rebatedor baixo preserva dobras e tom de pele contra a luz.
		float cima = smoothstep(-0.6, 0.88, np.y);
		float rebote = clamp(dot(luz, vec3(0.25, 0.64, 0.11)), 0.0, 0.26);
		EMISSION += ALBEDO * (rosto ? 0.14 : 0.055) * (0.54 + cima) * (0.38 + 2.2 * rebote);
		if (sobretudo) {
			vec3 lado = normalize((INV_VIEW_MATRIX * vec4(-0.56, 0.84, 0.22, 0.0)).xyz);
			float vinco = pow(max(0.0, dot(lado, np)), 3.0);
			EMISSION += vec3(0.70, 0.77, 0.85) * (0.012 * vinco + 0.003 * cima) * (0.48 + 3.0 * rebote);
		}
		vec3 vista = normalize(CAMERA_POSITION_WORLD - mundo);
		EMISSION += brilho_assado(luz, np, vista, d, ROUGHNESS, mix(vec3(0.038), ALBEDO, METALLIC)) * AO;
		// contraluz: a beirada do corpo acende com a luz que vem de tras, na cor do lugar
		EMISSION += luz_da_sonda(mundo, normalize(-vista + nm * 0.6 + vec3(0.0, 0.35, 0.0)), nm, d) * borda * 0.42 * (0.4 + ALBEDO);
	} else {
		EMISSION += cor_contorno * borda * contorno * (0.35 + 0.65 * clamp(NORMAL.y + 0.4, 0.0, 1.0));
	}
}
