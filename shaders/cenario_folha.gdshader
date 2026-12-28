shader_type spatial;
render_mode cull_disabled;
#include "res://shaders/cenario.gdshaderinc"
uniform sampler2D folha_tex : source_color, repeat_disable, filter_linear_mipmap;

void fragment() {
	vec4 f = texture(folha_tex, UV);
	ALBEDO = f.rgb * tinta;
	ALPHA = f.a;
	ALPHA_SCISSOR_THRESHOLD = 0.42;
	ROUGHNESS = 0.8; SPECULAR = 0.12;
	BACKLIGHT = f.rgb * 0.35;
	// folha solta que calhou de assar do lado da lampada nao pode virar um caco aceso
	vec3 l = luz_assada(COLOR);
	l *= 0.32 / max(0.32, max(l.r, max(l.g, l.b)));
	IRRADIANCE = vec4(l * mix(0.6, 1.3, COLOR.a), 1.0);
}
