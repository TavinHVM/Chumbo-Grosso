shader_type spatial;
// Galeria do Botafogo. A corrente corta o reflexo das arandelas e leva espuma pela parede.
render_mode depth_draw_always, diffuse_burley, specular_schlick_ggx;
#include "res://shaders/sonda.gdshaderinc"
uniform sampler2D ruido : repeat_enable, filter_linear_mipmap;
uniform sampler2D espuma : repeat_enable, filter_linear_mipmap;
uniform vec3 cor : source_color = vec3(0.036, 0.058, 0.057);
uniform float correnteza = 0.03;
uniform float opaca : hint_range(0.0, 1.0) = 0.81;
varying vec3 mundo;

void vertex() {
	mundo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

// Uma faixa especular para cada luz proxima, inclusive as que estao no mapa assado.
float reflexo(vec3 p, vec3 n, vec3 v) {
	vec3 delta = p - mundo;
	float distancia = length(delta);
	vec3 h = normalize(v + delta / max(0.01, distancia));
	float incidencia = max(dot(n, h), 0.0);
	return (0.13 * pow(incidencia, 32.0) + 0.88 * pow(incidencia, 265.0)) / (1.0 + 0.065 * distancia * distancia);
}

void fragment() {
	vec2 u = mundo.xz * vec2(0.19, 0.33);
	float t = TIME * correnteza;
	vec2 a = texture(ruido, u + vec2(0.0, t * 0.59)).xy * 2.0 - 1.0;
	vec2 b = texture(ruido, u.yx * 1.83 - vec2(t * 0.47, t * 0.13)).yx * 2.0 - 1.0;
	float crosta = texture(espuma, mundo.xz * vec2(0.56, 0.21) + a * 0.023 + vec2(0.0, t * 0.27)).r;
	vec2 onda = a * 0.17 + b * 0.087;
	onda.y += sin(mundo.z * 23.0 + t * 18.0 + crosta * 7.0) * 0.029;
	vec3 n = normalize(vec3(onda.x, 1.0, onda.y));
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	vec3 v = normalize(CAMERA_POSITION_WORLD - mundo);
	float f = pow(1.0 - clamp(dot(n, v), 0.0, 1.0), 3.0);
	vec3 luz = vec3(0.0);
	float orla = 0.0;
	if (mundo.z > -28.1) {
		luz = vec3(1.0, 0.47, 0.13) * (reflexo(vec3(1.9, 2.1, -7.0), n, v) + reflexo(vec3(1.9, 2.1, -19.0), n, v));
		luz += vec3(0.35, 0.57, 0.93) * reflexo(vec3(0.0, 2.4, -13.0), n, v);
		orla = smoothstep(1.65, 2.30, abs(mundo.x) + 0.35 * crosta);
	} else if (mundo.z > -67.0) {
		luz = vec3(1.0, 0.085, 0.024) * (reflexo(vec3(1.4, 3.2, -31.0), n, v) + reflexo(vec3(1.4, 3.2, -46.5), n, v) + reflexo(vec3(1.4, 3.2, -58.5), n, v));
		luz += vec3(0.33, 0.68, 1.0) * (reflexo(vec3(-3.0, 2.8, -38.0), n, v) + reflexo(vec3(-3.0, 2.8, -52.0), n, v));
		orla = smoothstep(3.45, 4.0, abs(mundo.x) + 0.3 * crosta);
	} else if (mundo.z > -96.0) {
		luz = vec3(0.36, 0.62, 0.87) * reflexo(vec3(0.0, 7.9, -79.0), n, v);
		orla = smoothstep(9.45, 10.75, length(mundo.xz + vec2(0, 79)) + crosta);
	} else if (mundo.z < -131.0) {
		luz = vec3(1.0, 0.59, 0.31) * reflexo(vec3(0.0, 2.4, -135.0), n, v);
		luz += vec3(0.32, 0.57, 0.91) * reflexo(vec3(0.0, 2.2, -143.0), n, v);
	}
	// nata fina e rala: bolha miuda que se desfaz, nunca uma mancha chapada de borda dura
	float miudo = texture(espuma, mundo.xz * 1.9 + a * 0.05 + vec2(0.0, t * 0.4)).r;
	float fio = texture(espuma, mundo.xz * vec2(4.7, 3.1) - vec2(t * 0.2, 0.0)).r;
	float nata = orla * smoothstep(0.30, 0.95, crosta * 0.62 + miudo * 0.38) * mix(0.25, 1.0, smoothstep(0.32, 0.68, fio));
	ALBEDO = cor + vec3(0.040, 0.043, 0.031) * nata;
	vec3 d;
	vec3 teto = luz_da_sonda(mundo, n, vec3(0.0, 1.0, 0.0), d);
	EMISSION = limpo(luz * (0.18 + 0.49 * f) + teto * (0.011 + 0.04 * f) * (0.35 + crosta), 0.95);
	ROUGHNESS = 0.095 + crosta * 0.12 + nata * 0.30;
	SPECULAR = 0.52;
	ALPHA = mix(opaca, 1.0, f);
}
