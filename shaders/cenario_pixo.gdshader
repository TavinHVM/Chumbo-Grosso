shader_type spatial;
render_mode blend_mix, depth_draw_never;
// Tinta de spray em cima da parede: pega a luz da parede e some onde ela esta gasta
#include "res://shaders/cenario.gdshaderinc"
uniform float vivo = 1.0;        // letra de placa e mais clara que pichacao
uniform sampler2D spray : source_color, repeat_disable, filter_linear_mipmap_anisotropic;

void fragment() {
	vec4 f = texture(spray, UV);
	vec3 d; float ao;
	vec3 luz = luz_assada(UV2, COLOR, d, ao);
	vec2 onde = vec2(mundo.x * abs(frente.z) + mundo.z * abs(frente.x), mundo.y);
	float gasto = texture(mancha_tex, onde * 0.6).r;
	ALBEDO = sem_cor(f.rgb * mix(0.20, 0.42, gasto) * vivo);   // tinta velha: branco puro na parede escura parecia neon
	ALPHA = f.a * mix(0.62, 0.97, smoothstep(0.05, 0.5, gasto));
	ROUGHNESS = 0.62; SPECULAR = 0.35;
	IRRADIANCE = vec4(luz, 1.0);
}
