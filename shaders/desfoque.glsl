#[compute]
#version 450
layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;
layout(set = 0, binding = 0) uniform sampler2D cor;
layout(set = 0, binding = 1) uniform sampler2D velocidade;
layout(set = 0, binding = 2) uniform sampler2D fundo;
layout(rgba16f, set = 0, binding = 3) uniform restrict writeonly image2D saida;
layout(push_constant, std430) uniform P { vec2 tamanho; float forca; float copiar; } p;

float acaso(vec2 v) { return fract(52.9829189 * fract(dot(v, vec2(0.06711056, 0.00583715)))); }

// um unico pixel invalido se espalha pelo brilho e pinta a tela de preto, entao tudo passa por aqui
vec4 limpo(vec4 c) {
	return (any(isnan(c)) || any(isinf(c))) ? vec4(0.0, 0.0, 0.0, 1.0) : min(c, vec4(200.0));
}

vec2 vel(vec2 uv) {
	vec2 v = textureLod(velocidade, uv, 0.0).xy;
	if (any(isnan(v)) || any(isinf(v))) return vec2(0.0);
	return (abs(v.x) > 0.45 || abs(v.y) > 0.45) ? vec2(0.0) : v;
}

void main() {
	ivec2 px = ivec2(gl_GlobalInvocationID.xy);
	if (px.x >= int(p.tamanho.x) || px.y >= int(p.tamanho.y)) return;
	vec2 uv = (vec2(px) + 0.5) / p.tamanho;
	vec4 centro = limpo(textureLod(cor, uv, 0.0));
	if (p.copiar > 0.5) { imageStore(saida, px, centro); return; }

	// pega a maior velocidade por perto pra borda de coisa rapida tambem borrar
	vec2 v0 = vel(uv);
	vec2 v = v0;
	vec2 passo = 14.0 / p.tamanho;
	for (int i = 0; i < 8; i++) {
		float a = float(i) * 0.7853982;
		vec2 u = vel(uv + vec2(cos(a), sin(a)) * passo);
		if (dot(u, u) > dot(v, v)) v = u;
	}
	v *= p.forca;
	float tam = length(v * p.tamanho);
	if (tam < 1.0) { imageStore(saida, px, centro); return; }
	v *= min(1.0, 42.0 / tam);
	float d0 = textureLod(fundo, uv, 0.0).r;
	vec4 soma = centro;
	float peso = 1.0;
	float j = acaso(vec2(px)) - 0.5;
	for (int i = 0; i < 12; i++) {
		float t = (float(i) + 0.5 + j) / 12.0 - 0.5;
		vec2 s = uv + v * t;
		if (s.x < 0.0 || s.y < 0.0 || s.x > 1.0 || s.y > 1.0) continue;
		vec2 vs = vel(s) * p.forca;
		float ds = textureLod(fundo, s, 0.0).r;
		// coisa parada na frente nao espalha cor em cima do fundo que se move
		float junto = smoothstep(0.0, 0.5, length(vs) / max(length(v), 1e-6));
		float atras = ds <= d0 * 1.02 ? 1.0 : 0.0;
		float w = max(junto, atras * step(length(v0) * 0.25, length(v0) - 1e-6));
		soma += limpo(textureLod(cor, s, 0.0)) * w;
		peso += w;
	}
	imageStore(saida, px, soma / peso);
}
