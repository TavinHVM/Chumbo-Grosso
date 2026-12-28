shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_disabled;
// Cabelo, sobrancelha e cilio: mesma coisa, recortado pelo mapa alfa.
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

void fragment() {
	NORMAL = FRONT_FACING ? NORMAL : -NORMAL;
	vec4 f = texture(foto, UV);
	float g = texture(grao, UV * 5.0).r;
	ALBEDO = f.rgb * tom;
	ROUGHNESS = clamp(aspereza + 0.2 + (g - 0.5) * 0.35, 0.05, 1.0);
	SPECULAR = 0.22;
	NORMAL_MAP = texture(relevo_tex, UV).rgb;
	NORMAL_MAP_DEPTH = relevo;
	CLEARCOAT = verniz;
	CLEARCOAT_ROUGHNESS = 0.12;
	ALPHA = f.a;
	ALPHA_SCISSOR_THRESHOLD = 0.35;
	if (fio > 0.5) {
		// brilho de cabelo: uma faixa que corre atravessada na mecha, quebrada fio a fio
		float faixa = pow(clamp(1.0 - abs(dot(normalize(NORMAL + vec3(0.0, 0.35, 0.0)), VIEW) - 0.72) * 3.2, 0.0, 1.0), 2.0);
		ALBEDO *= 1.0 + faixa * (0.4 + 1.6 * g);
		ROUGHNESS = 0.78;
	}
	float borda = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.5);
	EMISSION = cor_contorno * borda * contorno * (0.35 + 0.65 * clamp(NORMAL.y + 0.4, 0.0, 1.0)) + vec3(0.9, 0.12, 0.05) * dor * 0.025;
}
