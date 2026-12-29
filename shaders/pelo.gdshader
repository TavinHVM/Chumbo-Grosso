shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_disabled;
// Cabelo, sobrancelha e cilio: mesma coisa, recortado pelo mapa alfa.
#include "res://shaders/sonda.gdshaderinc"
uniform sampler2D foto : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D relevo_tex : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D grao : hint_default_white, repeat_enable, filter_linear_mipmap;
uniform vec3 tom : source_color = vec3(1.0);
uniform float relevo = 0.0;
uniform float aspereza = 0.7;
uniform float pele = 0.0;
uniform float verniz = 0.0;
uniform vec3 cor_contorno : source_color = vec3(0.45, 0.6, 0.85);
uniform float contorno = 0.14;
uniform float fio = 0.0;      // 1 = placa de fios: brilho corre atravessado na mecha
uniform float dor = 0.0;
uniform float sumico = 0.0;
uniform float perigo = 0.0;      // 1 = inimigo: fica vermelho na camera lenta

varying vec3 mundo;
void vertex() { mundo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

void fragment() {
	TANGENT = eixo_bom(TANGENT, NORMAL); BINORMAL = eixo_bom(BINORMAL, TANGENT);
	if (sumico > 0.01) {
		// peneira 4x4: fica meio transparente sem precisar ordenar nada
		ivec2 q = ivec2(FRAGCOORD.xy) % 4;
		int b = (q.x ^ q.y) * 2 % 4 * 4 + q.y % 2 * 2 + (q.x ^ q.y) / 2 % 2 * 4 + q.x / 2;
		if (float(b % 16) / 16.0 < sumico) { discard; }
	}
	// As duas faces dos fios dividem a iluminação. Uma placa de perfil
	// não deve devolver a luz inteira como uma lâmina polida.
	NORMAL = dot(NORMAL, VIEW) < 0.0 ? -NORMAL : NORMAL;
	if (!(dot(NORMAL, NORMAL) > 0.001)) { NORMAL = VIEW; }   // ponta de malha sem normal
	vec4 f = texture(foto, UV);
	float g = texture(grao, UV * 5.0).r;
	ALBEDO = f.rgb * tom;
	ROUGHNESS = clamp(aspereza + 0.2 + (g - 0.5) * 0.35, 0.05, 1.0);
	float angulo = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	NORMAL = normalize(NORMAL + VIEW * (0.32 * (1.0 - angulo)));
	SPECULAR = 0.12;
	NORMAL_MAP = texture(relevo_tex, UV).rgb;
	NORMAL_MAP_DEPTH = relevo;
	CLEARCOAT = verniz_ok(verniz, NORMAL, VIEW);
	CLEARCOAT_ROUGHNESS = 0.12;
	ALPHA = f.a;
	ALPHA_SCISSOR_THRESHOLD = 0.35;
	if (fio > 0.5) {
		// brilho de cabelo: uma faixa que corre atravessada na mecha, quebrada fio a fio
		float faixa = pow(clamp(1.0 - abs(dot(normalize(NORMAL + vec3(0.0, 0.35, 0.0)), VIEW) - 0.72) * 3.2, 0.0, 1.0), 2.0);
		ALBEDO *= 0.90 + faixa * (0.14 + 0.52 * g);
		ROUGHNESS = 0.84;
	}
	float borda = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.5);
	if (sonda_n.x > 0.5) {
		vec3 d, np = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
		IRRADIANCE = vec4(luz_da_sonda(mundo, np, np, d), 1.0);
	}
	EMISSION = (sonda_n.x > 0.5 ? 0.3 : 1.0) * cor_contorno * borda * contorno * 0.72 * (0.35 + 0.65 * clamp(NORMAL.y + 0.4, 0.0, 1.0)) + vec3(0.9, 0.12, 0.05) * dor * 0.025;
	float alvo = perigo * camera_lenta;
	if (alvo > 0.0) {
		// magenta puro e so um recado pro chumbo.gdshader: nada no cenario tem essa cor, entao o vermelho da chapa e dele e de mais ninguem
		vec3 pra_cima = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz;
		float volume = 0.06 + 0.17 * clamp(pra_cima.y * 0.6 + 0.35 * dot(NORMAL, normalize(vec3(-0.5, 0.4, 0.75))) + 0.1, 0.0, 1.0) + 0.16 * dot(ALBEDO, vec3(0.3, 0.59, 0.11));
		volume += 0.25 * pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
		ALBEDO *= 1.0 - alvo;
		EMISSION = mix(EMISSION, vec3(1.0, 0.0, 0.75) * volume * 0.42, alvo);
		SPECULAR *= 1.0 - alvo;
		METALLIC *= 1.0 - alvo;
	} else {
		ALBEDO = sem_cor(ALBEDO);
	}
}
