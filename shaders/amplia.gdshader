shader_type canvas_item;
render_mode unshaded, blend_disabled;
// Estica a imagem pequena pintada no canto. Cada ponto fica do mesmo tamanho em qualquer monitor, com a beirada limpa.
uniform sampler2D pintada : hint_screen_texture, repeat_disable, filter_linear;
uniform vec2 tamanho = vec2(1920.0, 1080.0);
uniform vec2 grade = vec2(960.0, 540.0);

void fragment() {
	vec2 p = FRAGCOORD.xy * grade / tamanho;
	vec2 passo = grade / tamanho;
	vec2 k = floor(p);
	vec2 f = p - k - 0.5;
	// so mistura com o vizinho quem cai em cima da linha
	vec2 t = sign(f) * clamp((abs(f) - 0.5) / passo + 0.5, vec2(0.0), vec2(1.0));
	vec2 q = clamp(k + 0.5 + t, vec2(0.5), grade - 0.5);
	COLOR = vec4(textureLod(pintada, q / tamanho, 0.0).rgb, 1.0);
}
