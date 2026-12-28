shader_type spatial;
// agua parada de galeria: escura, com onda miuda e brilho das lampadas
render_mode depth_draw_always, diffuse_burley, specular_schlick_ggx;
uniform sampler2D ruido : repeat_enable, filter_linear_mipmap;
uniform vec3 cor : source_color = vec3(0.018, 0.026, 0.026);
uniform float correnteza = 0.03;
uniform float opaca : hint_range(0.0, 1.0) = 0.86;
varying vec3 mundo;
void vertex() {
	mundo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	vec2 u = mundo.xz * 0.32;
	vec3 a = texture(ruido, u + vec2(0.0, TIME * correnteza)).rgb * 2.0 - 1.0;
	vec3 b = texture(ruido, u * 1.9 - vec2(TIME * correnteza * 0.7, 0.03 * TIME)).rgb * 2.0 - 1.0;
	vec3 n = normalize(vec3(a.x + b.x, 5.5, a.y + b.y));
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 4.0);
	ALBEDO = cor;
	ROUGHNESS = 0.07;
	SPECULAR = 0.6;
	METALLIC = 0.0;
	ALPHA = mix(opaca, 1.0, f);
}
