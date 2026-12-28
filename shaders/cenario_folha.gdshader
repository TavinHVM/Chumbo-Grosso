shader_type spatial;
render_mode cull_disabled;
#include "res://shaders/cenario.gdshaderinc"
uniform sampler2D folha_tex : source_color, repeat_disable, filter_linear_mipmap;

void fragment() {
	vec4 f = texture(folha_tex, UV);
	ALBEDO = f.rgb * tinta;
	ALPHA = f.a;
	ALPHA_SCISSOR_THRESHOLD = 0.42;
	ROUGHNESS = 0.45; SPECULAR = 0.4;
	BACKLIGHT = f.rgb * 0.35;
	IRRADIANCE = vec4(luz_assada(COLOR) * mix(0.6, 1.3, COLOR.a), 1.0);
}
