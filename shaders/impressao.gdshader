shader_type canvas_item;
render_mode unshaded;

// Retícula fixa no papel. O desenho pode se mover sem levar os pontos junto.
float grao(vec2 p) {
	vec3 t = fract(vec3(p.xyx) * 0.1031);
	t += dot(t, t.yzx + 33.33);
	return fract((t.x + t.y) * t.z);
}

void fragment() {
	vec2 p = FRAGCOORD.xy;
	vec3 cor = COLOR.rgb;
	float valor = dot(cor, vec3(0.299, 0.587, 0.114));
	float meio = 4.0 * valor * (1.0 - valor);
	float tela = smoothstep(700.0, 1050.0, 1.0 / SCREEN_PIXEL_SIZE.y);
	vec2 ponto = mat2(vec2(0.866, 0.5), vec2(-0.5, 0.866)) * p;
	float tinta = sin(ponto.x * 1.54) * sin(ponto.y * 1.54);
	float fibra = grao(floor(p)) - 0.5;
	float vinheta = dot(UV - 0.5, UV - 0.5);
	cor *= 1.0 - vinheta * 0.225;
	cor += (0.027 + 0.025 * meio) * fibra + 0.043 * meio * tinta * tela;
	cor = mix(vec3(0.037, 0.031, 0.027), cor, 0.98);
	COLOR.rgb = clamp(cor, 0.0, 1.0);
}
