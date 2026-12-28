// Cenario: textura com UV em metros e luz indireta assada nos vertices (COLOR.rgb = raiz da luz / 4, COLOR.a = oclusao).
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
global uniform float claridade;      // quanto a luz assada vale na cena
global uniform float rua_molhada;    // z a partir do qual pega chuva (999 = lugar fechado)

varying vec3 mundo;
varying vec3 frente;

void vertex() {
	mundo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	frente = normalize(mat3(MODEL_MATRIX) * NORMAL);
}

vec3 luz_assada(vec4 c) { return c.rgb * c.rgb * 4.0 * claridade; }

void acabar(vec3 cor, float asp, float met, float ver, vec4 v, inout vec3 albedo, inout float rough, inout float metalico) {
	float sujo = smoothstep(0.75, 0.15, v.a) * sujeira;
	float mancha = texture(mancha_tex, (mundo.xz + mundo.yy * vec2(0.7, 0.45)) * 0.17).r;
	cor *= mix(0.86, 1.06, mancha) * mix(1.0, 0.5, sujo);
	asp = mix(asp, 0.95, sujo * 0.5);
	float chuva = smoothstep(rua_molhada, rua_molhada + 0.25, mundo.z) * smoothstep(-0.35, 0.4, frente.y + 0.35) * (1.0 - met);
	cor *= mix(1.0, 0.62, chuva);
	asp = mix(asp, asp * 0.42, chuva);
	albedo = cor;
	rough = clamp(asp, 0.04, 1.0);
	metalico = met;
}
