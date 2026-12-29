shader_type spatial;
// Ceu de temporal sobre a cidade: duas camadas de nuvem andando, claras embaixo por causa das lampadas da rua,
// a lua tentando passar, e a volta inteira de Goiania pintada na linha do horizonte.
render_mode unshaded, cull_front, shadows_disabled, fog_disabled, depth_draw_never;

uniform sampler2D horizonte : source_color, repeat_enable, filter_linear_mipmap;
uniform sampler2D nuvem : repeat_enable, filter_linear_mipmap;
uniform vec3 lua = vec3(0.25, 0.42, 0.87);
uniform float giro = 0.0;           // vira a cidade em volta da fase
uniform float brilho = 1.7;
uniform float chao_fundo = 0.6;     // quanto o chao de longe fica abaixo do zero da fase
uniform float raio = 0.0;           // clarao de relampago, 0 a 1

varying vec3 v_dir;

void vertex() {
	v_dir = normalize(VERTEX);
	// a cupula fica atras dos predios de fundo (com 135 m ela cortava o topo deles) e anda junto com a camera: ninguem chega perto do ceu
	POSITION = PROJECTION_MATRIX * vec4(mat3(VIEW_MATRIX) * (v_dir * 245.0), 1.0);
}

void fragment() {
	vec3 d = normalize(v_dir);
	float alto = max(d.y, 0.0);
	vec2 p = d.xz / (alto + 0.16);
	vec2 torce = (texture(nuvem, p * 0.035 + TIME * 0.0011).bg - 0.5) * 0.10;
	float g = texture(nuvem, p * 0.050 + torce + vec2(TIME * 0.0019, TIME * 0.0007)).r;
	float f = texture(nuvem, p * 0.145 + torce * 2.0 + vec2(TIME * 0.0034, -TIME * 0.0009)).g;
	float fio = texture(nuvem, p * 0.36 - torce).b;
	float dens = smoothstep(0.22, 0.86, g * 0.68 + f * 0.36 + fio * 0.07);
	// relevo falso: compara com um passo na direcao da lua
	float g2 = texture(nuvem, p * 0.050 + torce + vec2(TIME * 0.0019, TIME * 0.0007) + lua.xz * 0.014).r;
	float f2 = texture(nuvem, p * 0.145 + torce * 2.0 + vec2(TIME * 0.0034, -TIME * 0.0009) + lua.xz * 0.020).g;
	float relevo = clamp((g - g2) * 2.4 + (f - f2) * 1.2 + 0.5, 0.0, 1.0);
	float perto_lua = max(dot(d, normalize(lua)), 0.0);
	vec3 fundo = mix(vec3(0.010, 0.014, 0.026), vec3(0.030, 0.032, 0.042), pow(1.0 - alto, 3.0));
	float disco = smoothstep(0.99955, 0.99972, perto_lua);
	fundo += vec3(0.75, 0.80, 0.92) * disco * 0.35 + vec3(0.20, 0.23, 0.30) * pow(perto_lua, 90.0) * 0.35;
	// a cidade ilumina a barriga da nuvem; a lua, a beirada
	float cidade = pow(1.0 - alto, 2.6);
	vec3 corpo = mix(vec3(0.018, 0.021, 0.030), vec3(0.075, 0.064, 0.055), cidade);
	corpo *= 0.35 + relevo * 1.30;
	corpo += vec3(0.30, 0.34, 0.44) * (pow(perto_lua, 14.0) * 0.38 + pow(perto_lua, 120.0) * 0.4) * (1.0 - dens * 0.82) * (0.4 + relevo);
	corpo += vec3(0.55, 0.62, 0.85) * raio * (0.25 + relevo) * (0.35 + g);
	vec3 c = mix(fundo, corpo, dens * 0.96);
	// no horizonte a chuva apaga tudo
	vec3 bruma = vec3(0.058, 0.052, 0.049) + vec3(0.10, 0.11, 0.15) * raio;
	c = mix(c, bruma, exp(-alto * 9.0) * 0.85);
	float grau = degrees(asin(clamp(d.y, -1.0, 1.0)));
	vec2 uv = vec2(atan(d.x, d.z) / TAU + giro, (25.0 - grau / 1.8) / 30.0);   // a cidade cresce um pouco pra passar por cima dos muros
	vec2 dx = dFdx(uv);
	vec2 dy = dFdy(uv);
	dx.x -= round(dx.x);            // a emenda da volta nao pode virar um risco
	dy.x -= round(dy.x);
	vec4 h = textureGrad(horizonte, vec2(uv.x, clamp(uv.y, 0.002, 0.998)), dx, dy);
	h.a *= step(0.0, uv.y);
	// embaixo do horizonte: telhado e quintal escuro ate sumir na bruma, pra nunca se ver o vazio por cima de um muro
	if (d.y < -0.004) {
		vec2 q = CAMERA_POSITION_WORLD.xz + d.xz * ((CAMERA_POSITION_WORLD.y + chao_fundo) / -d.y);
		float longe = length(q - CAMERA_POSITION_WORLD.xz);
		vec2 lote = floor(q / vec2(9.0, 14.0));
		vec2 dentro = fract(q / vec2(9.0, 14.0));
		float sorte = fract(sin(dot(lote, vec2(12.9898, 78.233))) * 43758.5453);
		float telha = 0.75 + 0.25 * sin(dentro.x * 9.0 * 26.0) * smoothstep(26.0, 6.0, longe);
		float cumeeira = mix(0.72, 1.15, step(0.5, dentro.y));
		float beira = step(0.05, dentro.x) * step(dentro.x, 0.95) * step(0.12, dentro.y) * step(dentro.y, 0.9);
		float gasto = texture(nuvem, q * 0.045).r * 0.8 + texture(nuvem, q * 0.21).g * 0.5;
		vec3 solo = mix(vec3(0.016, 0.017, 0.018), mix(vec3(0.034, 0.024, 0.019), vec3(0.028, 0.028, 0.029), step(0.62, sorte)) * telha * cumeeira, beira) * (0.45 + gasto);
		// perto da camera e so terra e mato baixo; telhado comeca mais longe
		solo = mix(vec3(0.021, 0.021, 0.019) * (0.35 + gasto), solo, smoothstep(13.0, 24.0, longe));
		c = mix(solo, vec3(0.040, 0.037, 0.037), 1.0 - exp(-longe * 0.022)) + vec3(0.05, 0.055, 0.075) * raio;
	}
	c = mix(c * brilho, h.rgb * (0.42 + 1.2 * smoothstep(0.12, 0.45, h.r)) + vec3(0.05, 0.06, 0.09) * raio, h.a);
	ALBEDO = c;
}
