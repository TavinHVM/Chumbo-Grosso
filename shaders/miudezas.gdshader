shader_type spatial;
// Um desenho por conjunto, inclusive para papel impresso e ferragem.
#include "res://shaders/sonda.gdshaderinc"
uniform sampler2D papel : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D mancha : filter_linear_mipmap, repeat_enable;
varying vec3 mundo;
varying vec3 local;

void vertex() {
	local = VERTEX;
	mundo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec3 d;
	vec3 luz = luz_da_sonda(mundo, n, n, d);
	vec2 p = vec2(local.x - 0.73 * local.z, local.y + 0.63 * local.z);
	float grao = texture(mancha, p * vec2(2.1, 0.58)).r;
	vec3 cor = COLOR.rgb;
	if (UV.x >= 0.0) {
		cor *= texture(papel, UV).rgb;
	}
	ALBEDO = sem_cor(cor * mix(0.62, 1.13, grao));
	ROUGHNESS = clamp(COLOR.a + 0.22 * (grao - 0.5), 0.2, 1.0);
	METALLIC = 1.0 - smoothstep(0.21, 0.40, COLOR.a);
	if (sonda_n.x > 0.5) {
		IRRADIANCE = vec4(luz * 1.13, 1.0);
		EMISSION = brilho_assado(luz, n, normalize(CAMERA_POSITION_WORLD - mundo), d, ROUGHNESS, mix(vec3(0.035), cor, METALLIC));
	}
	if (COLOR.a < 0.03) {
		EMISSION += cor * 2.65;
	}
}
