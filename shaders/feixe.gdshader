shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;
// Feixe de luz falso, so pro modo leve (o modo bonito usa nevoa volumetrica de verdade).
uniform vec3 cor : source_color = vec3(1.0, 0.8, 0.5);
uniform float forca = 0.12;
void fragment() {
	float lado = pow(abs(dot(NORMAL, VIEW)), 2.2);
	float desce = pow(1.0 - UV.y * 2.0, 1.6);
	ALBEDO = cor;
	ALPHA = clamp(lado * desce * forca, 0.0, 1.0);
}
