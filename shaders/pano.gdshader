shader_type spatial;
render_mode cull_disabled;
// Roupa no varal: pano molhado, com trama, listra ou xadrez, e um pouco da luz de tras passando
#include "res://shaders/sonda.gdshaderinc"
uniform vec3 tinta : source_color = vec3(0.6);
uniform int desenho = 0;          // 0 liso, 1 listra, 2 lencol de barra, 3 xadrez de colcha
uniform sampler2D mancha : repeat_enable, filter_linear_mipmap;
varying vec3 mundo;
varying vec3 frente;

void vertex() {
	mundo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	frente = normalize(mat3(MODEL_MATRIX) * NORMAL);
}

void fragment() {
	vec3 n = FRONT_FACING ? frente : -frente;
	NORMAL = normalize(mat3(VIEW_MATRIX) * n);
	float suja = texture(mancha, UV * vec2(0.7, 0.55)).r;
	vec3 c = tinta;
	if (desenho == 1) { c = mix(c, c * vec3(0.42, 0.50, 0.62), smoothstep(0.30, 0.36, abs(fract(UV.x * 7.0) - 0.5) + 0.02)); }
	if (desenho == 2) { c = mix(c, vec3(0.20, 0.27, 0.33), step(0.86, UV.y) * step(UV.y, 0.93)); }
	if (desenho == 3) { c *= 0.72 + 0.34 * step(0.5, fract(UV.x * 5.0)) + 0.30 * step(0.5, fract(UV.y * 5.0)); }
	c *= mix(0.62, 1.08, suja) * mix(1.0, 0.80, smoothstep(0.35, 1.0, UV.y));      // a barra pinga: mais escura embaixo
	ALBEDO = sem_cor(c);
	ROUGHNESS = mix(0.88, 0.62, UV.y);
	SPECULAR = 0.35;
	BACKLIGHT = c * 0.25;
	vec3 d;
	vec3 luz = luz_da_sonda(mundo, n, n, d);
	vec3 atras = luz_da_sonda(mundo, -n, -n, d);
	if (sonda_n.x > 0.5) { IRRADIANCE = vec4(luz + atras * 0.35, 1.0); }
}
