// Luz do lugar pra tudo que se mexe: uma grade de sondas no ar, cada uma sabendo quanta luz chega de cada um dos seis lados.
global uniform highp sampler3D sonda_tex : repeat_disable, filter_linear;
global uniform vec3 sonda_origem;
global uniform vec3 sonda_passo;
global uniform vec3 sonda_n;          // 0 = fase sem sonda
global uniform float claridade;       // quanto a luz assada vale na cena
global uniform float camera_lenta;    // 0 normal, 1 na camera lenta: o lugar perde a cor pra so o perigo sair vermelho

vec3 sem_cor(vec3 c) { return mix(c, vec3(dot(c, vec3(0.3, 0.59, 0.11))), camera_lenta * 0.92); }

// ponto invalido vira zero: um so ja estoura o clarao na tela inteira
vec3 limpo(vec3 v, float teto) { return (any(isnan(v)) || any(isinf(v))) ? vec3(0.0) : clamp(v, vec3(0.0), vec3(teto)); }

vec3 _face(vec3 g, float f) {
	return texture(sonda_tex, vec3((clamp(g.x, 0.0, sonda_n.x - 1.0) + 0.5 + f * sonda_n.x) / (6.0 * sonda_n.x), (g.y + 0.5) / sonda_n.y, (g.z + 0.5) / sonda_n.z)).rgb;
}
// p e n no mundo. Devolve a luz que chega e, em d, o lado de onde vem mais (o tamanho diz o quanto)
vec3 luz_da_sonda(vec3 p, vec3 n, vec3 malha, out vec3 d) {
	d = vec3(0.0);
	if (sonda_n.x < 1.0) { return vec3(0.0); }
	vec3 g = (p + malha * 0.22 - sonda_origem) / sonda_passo;
	vec3 xp = _face(g, 0.0), xm = _face(g, 1.0), yp = _face(g, 2.0), ym = _face(g, 3.0), zp = _face(g, 4.0), zm = _face(g, 5.0);
	vec3 q = n * n;
	vec3 c = q.x * (n.x > 0.0 ? xp : xm) + q.y * (n.y > 0.0 ? yp : ym) + q.z * (n.z > 0.0 ? zp : zm);
	vec3 k = vec3(0.3, 0.59, 0.11);
	vec3 dif = vec3(dot(xp - xm, k), dot(yp - ym, k), dot(zp - zm, k));
	d = dif / max(dot(xp + xm + yp + ym + zp + zm, k) * 0.34, 0.0001);
	return limpo(c, 60.0) * claridade;
}
// brilho da luz assada: uma lampada de mentira vindo do lado dominante
vec3 brilho_assado(vec3 luz, vec3 np, vec3 vista, vec3 d, float asp, vec3 f0) {
	float k = min(length(d), 1.0);
	if (k < 0.05) { return vec3(0.0); }
	vec3 l = d / length(d), h = normalize(l + vista);
	float a = max(asp * asp, 0.045), a2 = a * a;
	float nh = max(dot(np, h), 0.0), nl = clamp(dot(np, l), 0.0, 1.0), q = nh * nh * (a2 - 1.0) + 1.0;
	float fr = pow(1.0 - max(dot(vista, h), 0.0), 5.0);
	return limpo(luz * k * nl * min(a2 / (q * q), 14.0) * (f0 + (1.0 - f0) * fr) * 0.25 / max(0.35, mix(1.0, nl + 0.1, a)), 40.0);
}

// tangente de malha com UV esticado vem zerada; um ponto invalido vira um clarao na tela inteira
vec3 eixo_bom(vec3 t, vec3 n) { return dot(t, t) > 0.25 && dot(t, t) < 4.0 ? t : normalize(cross(n, abs(n.y) < 0.9 ? vec3(0.0, 1.0, 0.0) : vec3(1.0, 0.0, 0.0))); }

// Borda de peca redonda pode apontar pro lado de la da camera. O verniz do motor faz 1 - Fresnel com esse angulo, a cor sai
// negativa e o clarao estoura num ponto branco que pisca. Aqui a normal volta pro lado de ca e o verniz some na beirada.
vec3 de_frente(vec3 n, vec3 vista) { float k = dot(n, vista); return k < 0.03 ? normalize(n + vista * (0.03 - k)) : n; }
float verniz_ok(float v, vec3 n, vec3 vista) { return clamp(v, 0.0, 1.0) * smoothstep(0.02, 0.16, dot(n, vista)); }
