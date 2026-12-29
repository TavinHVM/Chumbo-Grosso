shader_type spatial;
render_mode cull_disabled;
#include "res://shaders/cenario.gdshaderinc"
uniform sampler2D folha_tex : source_color, repeat_disable, filter_linear_mipmap;

void fragment() {
	vec4 f = texture(folha_tex, UV);
	ALBEDO = sem_cor(f.rgb * tinta);
	ALPHA = f.a;
	ALPHA_SCISSOR_THRESHOLD = 0.42;
	ROUGHNESS = 0.7; SPECULAR = 0.2;
	BACKLIGHT = f.rgb * 0.5;
	// a luz assada ja atravessou a copa; a sonda so ajuda perto do chao
	vec3 v = COLOR.rgb * COLOR.rgb * 4.0 * claridade;
	v *= 1.6 / max(1.6, max(v.r, max(v.g, v.b)));
#if CURRENT_RENDERER == RENDERER_FORWARD_PLUS
	v *= 2.1;   // sem isto a copa vira recorte preto contra o ceu
#endif
	IRRADIANCE = vec4(sonda_n.x > 0.5 ? v * mix(0.75, 1.1, f.g * 3.0) : v * mix(0.6, 1.3, COLOR.a), 1.0);
}
