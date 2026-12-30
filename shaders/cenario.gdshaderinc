// Cenario: textura com UV em metros e luz por radiosidade. Face grande le o mapa de luz (UV2); o miudo traz a luz no vertice.
#include "res://shaders/sonda.gdshaderinc"
uniform sampler2D cor_tex : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D normal_tex : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D aspereza_tex : hint_default_white, repeat_enable, filter_linear_mipmap;
uniform sampler2D mancha_tex : hint_default_white, repeat_enable, filter_linear_mipmap;
uniform vec3 tinta : source_color = vec3(1.0);
uniform float metros = 1.0;
uniform float aspereza = 0.8;
uniform float metal = 0.0;
uniform float verniz = 0.0;
uniform float relevo = 1.0;
uniform float sujeira = 1.0;
global uniform float rua_molhada;    // z a partir do qual pega chuva (999 = lugar fechado)
global uniform highp sampler2D mapa_luz : repeat_disable, filter_linear;
global uniform sampler2D mapa_dir : repeat_disable, filter_linear;

varying vec3 mundo;
varying vec3 frente;
varying vec3 local;
varying vec3 local_n;

#ifdef DOBRA
uniform highp sampler2D passos : repeat_disable, filter_nearest;      // posicao de cada ponto em cada quadro da simulacao
uniform sampler2D passos_n : repeat_disable, filter_nearest;
uniform float quando = 0.0;           // quadro, com fracao
uniform int faixa = 1;                // linhas da folha por quadro
uniform int quadros = 1;
#endif

void vertex() {
#ifdef DOBRA
	int q0 = clamp(int(floor(quando)), 0, quadros - 1);
	int q1 = min(q0 + 1, quadros - 1);
	ivec2 onde = ivec2(VERTEX_ID % 2048, VERTEX_ID / 2048);
	float meio = clamp(quando - float(q0), 0.0, 1.0);
	VERTEX = mix(texelFetch(passos, onde + ivec2(0, q0 * faixa), 0).xyz, texelFetch(passos, onde + ivec2(0, q1 * faixa), 0).xyz, meio);
	NORMAL = normalize(mix(texelFetch(passos_n, onde + ivec2(0, q0 * faixa), 0).xyz, texelFetch(passos_n, onde + ivec2(0, q1 * faixa), 0).xyz, meio) * 2.0 - 1.0);
#endif
	local = VERTEX; local_n = NORMAL;
	mundo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	frente = normalize(mat3(MODEL_MATRIX) * NORMAL);
	// Pano, chapa e disco finos tem duas faces no mesmo lugar, uma pra cada lado. A que esta de costas recua um nada
	// na linha do olho e perde a disputa, senao aparece em manchas pretas serrilhadas.
	vec4 no_olho = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	if (dot(mat3(VIEW_MATRIX) * frente, no_olho.xyz) > 0.0) { no_olho.xyz *= 1.0006; }
	POSITION = PROJECTION_MATRIX * no_olho;
	// a camera do reflexo fica embaixo do chao: sem isto a lampada do porao aparecia no piso do salao como um risco branco andando
	if ((CAMERA_VISIBLE_LAYERS & 2u) == 0u && CAMERA_POSITION_WORLD.y < 0.0 && mundo.y < -0.35) { POSITION = vec4(uintBitsToFloat(0x7fc00000u)); }
}

// luz, direcao dominante e oclusao deste ponto
vec3 luz_assada(vec2 uv2, vec4 c, out vec3 d, out float ao) {
	if (uv2.x < -0.5) {
		d = vec3(0.0); ao = c.a;
		return c.rgb * c.rgb * 4.0 * claridade;
	}
	vec4 q = texture(mapa_dir, uv2);
	d = q.rgb * 2.0 - 1.0; ao = q.a;
	return max(texture(mapa_luz, uv2).rgb, vec3(0.0)) * claridade;
}
// a textura em relevo responde a luz assada
vec3 no_relevo(vec3 luz, vec3 d, vec3 n, vec3 np) {
	float k = min(length(d), 1.0);
	if (k < 0.03) { return luz; }
	vec3 l = d / length(d);
	return luz * mix(1.0, clamp(max(dot(np, l), 0.0) / max(dot(n, l), 0.22), 0.0, 1.9), k * 0.9);
}

void acabar(vec3 cor, float asp, float met, float ver, float ao, inout vec3 albedo, inout float rough, inout float metalico) {
	float sujo = smoothstep(0.62, 0.12, ao) * sujeira;
	vec2 onde = abs(frente.y) > 0.7 ? mundo.xz : vec2(mundo.x * abs(frente.z) + mundo.z * abs(frente.x), mundo.y);
	float mancha = texture(mancha_tex, onde * 0.19).r * 0.6 + texture(mancha_tex, onde * 0.071 + 0.37).r * 0.4;
	cor *= mix(0.74, 1.10, mancha) * mix(1.0, 0.6, sujo * mix(1.0, 0.5, mancha));
	asp = mix(asp, 0.95, sujo * 0.5) * mix(1.12, 0.92, mancha);
	float chuva = smoothstep(rua_molhada, rua_molhada + 0.25, mundo.z) * smoothstep(-0.35, 0.4, frente.y + 0.35) * (1.0 - met);
	cor *= mix(1.0, 0.62, chuva);
	asp = mix(asp, asp * 0.42, chuva);
	albedo = cor;
	rough = clamp(asp, 0.04, 1.0);
	metalico = met;
}
