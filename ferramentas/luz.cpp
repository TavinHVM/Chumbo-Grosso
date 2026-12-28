// Assa a luz do cenario por radiosidade: luz direta com sombra macia, varios rebotes, oclusao e direcao dominante.
// g++ -O3 -march=native -ffast-math luz.cpp -lembree4 -lpthread -o luz      uso: luz entrada.bin saida.bin raios
// Unidade: L = irradiancia / pi (o mesmo que o "diffuse" do Blender). Coordenadas do Blender (Z pra cima).
#include <embree4/rtcore.h>
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <thread>
#include <atomic>
#include <algorithm>
#include <chrono>
#include <cstring>
using namespace std;
struct V { float x, y, z; };
static inline V operator+(V a, V b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
static inline V operator-(V a, V b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
static inline V operator*(V a, float k) { return {a.x * k, a.y * k, a.z * k}; }
static inline V operator*(V a, V b) { return {a.x * b.x, a.y * b.y, a.z * b.z}; }
static inline float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline V cross(V a, V b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
static inline V norma(V a) { float l = sqrtf(dot(a, a)); return l > 1e-12f ? a * (1 / l) : V{0, 0, 1}; }
static inline float lum(V a) { return .3f * a.x + .59f * a.y + .11f * a.z; }
struct Rng { uint32_t s; inline float operator()() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return (s & 0xffffff) * (1.f / 16777216.f); } };
struct Lamp { V p, c, d; float raio, cosi, coso, viva; };   // c = intensidade / pi (L a 1 m); cosi/coso = miolo e beira do cone, coso < -1 = pra todo lado
int nv, nt, nm, nl, W, H, CW, CH, nq; float area[4]; V ceu;
vector<V> P, N, alb, qp, qn; vector<int> T, mat; vector<float> uv; vector<Lamp> lamp; vector<char> precisa;
RTCScene cena;
struct Amostra { V luz{0, 0, 0}, viva{0, 0, 0}, dir{0, 0, 0}, reb{0, 0, 0}; float ao = 1, peso = 0, avesso = 0; };
vector<V> Rm, Rc, Rv;   // radiosidade: mapa, chao, vertice

// folhagem fica numa geometria a parte e so segura metade dos raios: a luz atravessa a copa
vector<char> folha; thread_local Rng sorte{(uint32_t)(size_t)&sorte | 1}; static inline uint32_t ve() { return sorte() < .5f ? 3u : 1u; }
static inline bool tapado(V o, V d, float t) {
	RTCRay r; r.org_x = o.x; r.org_y = o.y; r.org_z = o.z; r.dir_x = d.x; r.dir_y = d.y; r.dir_z = d.z; r.tnear = 0; r.tfar = t; r.mask = ve(); r.flags = 0; r.time = 0; rtcOccluded1(cena, &r); return r.tfar < 0;
}
// luz direta. Escolhe as lampadas que mais pesam e tira a sombra so delas; o resto vai com a sombra media
static void direta(V p, V n, Amostra &a, Rng &g, int vezes, float k) {
	thread_local vector<pair<float, int>> l; l.clear(); float tot = 0;
	for (int i = 0; i < nl; i++) {
		V d = lamp[i].p - p; float r2 = dot(d, d); float c = dot(d, n); if (c <= 0 || r2 > 1600) continue; float r = sqrtf(r2); c /= r;
		float f = c / max(r2, .0025f);
		if (lamp[i].coso > -1) { float q = -dot(d, lamp[i].d) / r; if (q <= lamp[i].coso) continue; float t = min(1.f, (q - lamp[i].coso) / max(lamp[i].cosi - lamp[i].coso, 1e-4f)); f *= t * t * (3 - 2 * t); }
		float e = lum(lamp[i].c) * f; if (e < 1e-6f) continue; l.push_back({e, i}); tot += e;
	}
	if (l.empty()) return; size_t m = min(l.size(), (size_t)20); partial_sort(l.begin(), l.begin() + m, l.end(), [](auto &x, auto &y) { return x.first > y.first; });
	float soma = 0, visto = 0; V o = p + n * .006f;
	for (size_t q = 0; q < l.size(); q++) {
		auto &L = lamp[l[q].second]; float e = l[q].first, vis;
		if (q < m && soma < tot * .985f) {
			int s = e > tot * .2f ? vezes : 1, ok = 0;
			for (int j = 0; j < s; j++) {
				V u = {g() * 2 - 1, g() * 2 - 1, g() * 2 - 1}; V d = L.p + norma(u) * (L.raio * sqrtf(g())) - o; float r = sqrtf(dot(d, d)); d = d * (1 / r); if (dot(d, n) <= 0) { continue; }
				ok += !tapado(o, d, r - L.raio * 1.2f - .03f);
			}
			vis = ok / (float)s; soma += e; visto += e * vis;
		} else vis = soma > 0 ? visto / soma : 0;
		if (vis <= 0) continue; float f = e / lum(L.c) * vis * k; V c = L.c * f;
		if (L.viva > .5f) a.viva = a.viva + c; else { a.luz = a.luz + c; a.dir = a.dir + norma(L.p - p) * (e * vis * k); }
	}
}
static inline V pega(const vector<V> &R, int w, int h, float u, float v) {
	int x = min(w - 1, max(0, (int)u)), y = min(h - 1, max(0, (int)v)); return R[(size_t)y * w + x];
}
// rebote: raios na meia esfera, lendo a radiosidade de onde batem
static void rebote(V p, V n, Amostra &a, Rng &g, int raios) {
	V t = fabsf(n.x) > .5f ? V{0, 1, 0} : V{1, 0, 0}; V b = norma(cross(n, t)); t = cross(b, n); V o = p + n * .006f; float ao = 0, av = 0; V s{0, 0, 0}, dd{0, 0, 0}; int lado = max(1, (int)sqrtf(raios)); int tot = lado * lado; float gira = g();
	for (int i = 0; i < tot; i++) {
		float r2 = ((i / lado) + g()) / lado, f = 6.2831853f * (((i % lado) + g()) / lado + gira), r = sqrtf(r2); V d = t * (r * cosf(f)) + b * (r * sinf(f)) + n * sqrtf(max(0.f, 1 - r2));
		RTCRayHit h; h.ray.org_x = o.x; h.ray.org_y = o.y; h.ray.org_z = o.z; h.ray.dir_x = d.x; h.ray.dir_y = d.y; h.ray.dir_z = d.z; h.ray.tnear = 0; h.ray.tfar = 90; h.ray.mask = ve(); h.ray.flags = 0; h.ray.time = 0; h.hit.geomID = RTC_INVALID_GEOMETRY_ID; rtcIntersect1(cena, &h);
		V L;
		if (h.hit.geomID == RTC_INVALID_GEOMETRY_ID) { L = ceu; ao += 1; }
		else {
			int k = h.hit.primID; float u = h.hit.u, v = h.hit.v, w = 1 - u - v; ao += min(1.f, h.ray.tfar / .9f);
			V ng = {h.hit.Ng_x, h.hit.Ng_y, h.hit.Ng_z};
			if (dot(ng, d) > 0 && h.hit.geomID == 0) { av += 1; continue; }
			const float *q = &uv[k * 6];
			if (q[0] > -1.5f && q[0] < -.5f) L = Rv[T[k * 3]] * w + Rv[T[k * 3 + 1]] * u + Rv[T[k * 3 + 2]] * v;
			else if (q[0] < -1.5f) { V x = o + d * h.ray.tfar; float cu = (x.x - area[0]) / area[2], cv = (-x.y - area[1]) / area[3]; L = (cu < 0 || cv < 0 || cu > 1 || cv > 1) ? ceu * V{.05f, .05f, .05f} : pega(Rc, CW, CH, cu * CW, cv * CH) ; L = L * alb[mat[k]]; }
			else L = pega(Rm, W, H, (q[0] * w + q[2] * u + q[4] * v) * W, (q[1] * w + q[3] * u + q[5] * v) * H);
		}
		s = s + L; dd = dd + d * lum(L);
	}
	float k = 1.f / tot; a.reb = s * k; a.dir = a.dir + dd * k; a.ao = ao * k; a.avesso = av * k;
}
template <class F> static void divide(size_t n, F f) {
	int nth = max(1u, thread::hardware_concurrency()); atomic<size_t> prox{0}; vector<thread> v; const size_t B = 4096;
	for (int t = 0; t < nth; t++) v.emplace_back([&, t] { Rng g{(uint32_t)(t * 7919 + 13)}; for (;;) { size_t i = prox.fetch_add(B); if (i >= n) break; g.s = (uint32_t)(i * 2654435761u) | 1; for (size_t j = i; j < min(n, i + B); j++) f(j, g); } });
	for (auto &x : v) x.join();
}
template <class X> static void le(FILE *f, vector<X> &v, size_t n) { v.resize(n); if (n && fread(v.data(), sizeof(X), n, f) != n) { puts("entrada cortada"); exit(1); } }
int main(int argc, char **argv) {
	auto t0 = chrono::steady_clock::now(); auto seg = [&] { return chrono::duration<float>(chrono::steady_clock::now() - t0).count(); };
	FILE *f = fopen(argv[1], "rb"); int raios = atoi(argv[3]); int cab[9]; if (fread(cab, 4, 9, f) != 9) return 1; nv = cab[0]; nt = cab[1]; nm = cab[2]; nl = cab[3]; W = cab[4]; H = cab[5]; CW = cab[6]; CH = cab[7]; nq = cab[8]; if (fread(area, 4, 4, f) != 4) return 1; if (fread(&ceu, 4, 3, f) != 3) return 1;
	le(f, P, nv); le(f, N, nv); le(f, precisa, nv); le(f, T, nt * 3); le(f, mat, nt); le(f, uv, (size_t)nt * 6); le(f, alb, nm); le(f, lamp, nl); le(f, qp, nq); le(f, qn, nq); fclose(f);
	folha.assign(nv, 0); vector<char> mf(nm, 0); for (int i = 0; i < nm; i++) if (alb[i].x > 5) { mf[i] = 1; alb[i] = alb[i] - V{10, 10, 10}; } for (int k = 0; k < nt; k++) if (mf[mat[k]]) for (int j = 0; j < 3; j++) folha[T[k * 3 + j]] = 1;
	RTCDevice dev = rtcNewDevice(nullptr); cena = rtcNewScene(dev); RTCGeometry ge = rtcNewGeometry(dev, RTC_GEOMETRY_TYPE_TRIANGLE); void *b = rtcSetNewGeometryBuffer(ge, RTC_BUFFER_TYPE_VERTEX, 0, RTC_FORMAT_FLOAT3, 12, nv); memcpy(b, P.data(), 12 * (size_t)nv); b = rtcSetNewGeometryBuffer(ge, RTC_BUFFER_TYPE_INDEX, 0, RTC_FORMAT_UINT3, 12, nt); memcpy(b, T.data(), 12 * (size_t)nt); for (int k = 0; k < nt; k++) if (alb[mat[k]].x < 0 || mf[mat[k]]) { uint32_t *q = (uint32_t *)b + k * 3; q[1] = q[2] = q[0]; }   /* albedo negativo: recebe luz mas nao faz sombra (spray, carimbo) */ rtcSetGeometryMask(ge, 1); rtcCommitGeometry(ge); rtcAttachGeometryByID(cena, ge, 0); rtcReleaseGeometry(ge);
	ge = rtcNewGeometry(dev, RTC_GEOMETRY_TYPE_TRIANGLE); b = rtcSetNewGeometryBuffer(ge, RTC_BUFFER_TYPE_VERTEX, 0, RTC_FORMAT_FLOAT3, 12, nv); memcpy(b, P.data(), 12 * (size_t)nv); b = rtcSetNewGeometryBuffer(ge, RTC_BUFFER_TYPE_INDEX, 0, RTC_FORMAT_UINT3, 12, nt); memcpy(b, T.data(), 12 * (size_t)nt); for (int k = 0; k < nt; k++) if (!mf[mat[k]]) { uint32_t *q = (uint32_t *)b + k * 3; q[1] = q[2] = q[0]; } rtcSetGeometryMask(ge, 2); rtcCommitGeometry(ge); rtcAttachGeometryByID(cena, ge, 1); rtcReleaseGeometry(ge);
	rtcSetSceneFlags(cena, RTC_SCENE_FLAG_ROBUST); rtcCommitScene(cena);
	// lugar de cada texel
	struct Tx { int i; V p, n, du, dv; int m; }; vector<Tx> tx; vector<char> tem((size_t)W * H, 0);
	for (int k = 0; k < nt; k++) {
		float *q = &uv[(size_t)k * 6]; if (q[0] < -.5f) continue; float ax = q[0] * W - .5f, ay = q[1] * H - .5f, bx = q[2] * W - .5f, by = q[3] * H - .5f, cx = q[4] * W - .5f, cy = q[5] * H - .5f, den = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax); if (fabsf(den) < 1e-9f) continue;
		V A = P[T[k * 3]], E1 = P[T[k * 3 + 1]] - A, E2 = P[T[k * 3 + 2]] - A, n = norma(cross(E1, E2)); V du = E1 * ((cy - ay) / den) - E2 * ((by - ay) / den), dv = E2 * ((bx - ax) / den) - E1 * ((cx - ax) / den);
		int x0 = max(0, (int)floorf(min({ax, bx, cx}))), x1 = min(W - 1, (int)ceilf(max({ax, bx, cx}))), y0 = max(0, (int)floorf(min({ay, by, cy}))), y1 = min(H - 1, (int)ceilf(max({ay, by, cy})));
		for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) { float s = ((x - ax) * (cy - ay) - (y - ay) * (cx - ax)) / den, r = ((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / den; if (s < -.004f || r < -.004f || s + r > 1.004f) continue; size_t i = (size_t)y * W + x; if (tem[i]) continue; tem[i] = 1; tx.push_back({(int)i, A + E1 * s + E2 * r, n, du, dv, mat[k]}); }
	}
	size_t nc = (size_t)CW * CH; printf("texels %zu + chao %zu, lampadas %d, tris %d  %.0fs\n", tx.size(), nc, nl, nt, seg()); fflush(stdout);
	V cu = {area[2] / CW, 0, 0}, cv = {0, -area[3] / CH, 0}; auto chaop = [&](size_t i) { return V{area[0] + (i % CW + .5f) * area[2] / CW, -(area[1] + (i / CW + .5f) * area[3] / CH), .003f}; };
	vector<int> vi; for (int i = 0; i < nv; i++) if (precisa[i]) vi.push_back(i); vector<V> av(nv, V{.4f, .4f, .4f}); for (int k = 0; k < nt; k++) for (int j = 0; j < 3; j++) av[T[k * 3 + j]] = alb[mat[k]];
	vector<Amostra> am(tx.size()), ac(nc), avv(vi.size()), aq(nq);
	auto sub = [&](V p, V n, V du, V dv, Amostra &a, Rng &g, int k, int vezes) { for (int j = 0; j < k; j++) direta(p + du * (((j & 1) + g()) * .5f - .5f) * .9f + dv * (((j >> 1) + g()) * .5f - .5f) * .9f, n, a, g, vezes, 1.f / k); };
	divide(tx.size(), [&](size_t i, Rng &g) { sub(tx[i].p, tx[i].n, tx[i].du, tx[i].dv, am[i], g, 4, 2); });
	divide(nc, [&](size_t i, Rng &g) { sub(chaop(i), {0, 0, 1}, cu, cv, ac[i], g, 4, 2); });
	divide(vi.size(), [&](size_t i, Rng &g) {
		if (!folha[vi[i]]) { direta(P[vi[i]], N[vi[i]], avv[i], g, 6, 1); return; }
		for (int j = 0; j < 12; j++) direta(P[vi[i]], norma(V{g() * 2 - 1, g() * 2 - 1, g() * 2 - 1}), avv[i], g, 1, 2.f / 12); }); divide(nq, [&](size_t i, Rng &g) { direta(qp[i], qn[i], aq[i], g, 6, 1); });
	printf("direta %.0fs\n", seg()); fflush(stdout);
	Rm.assign((size_t)W * H, V{0, 0, 0}); Rc.assign(nc, V{0, 0, 0}); Rv.assign(nv, V{0, 0, 0});
	auto espalha = [&] { for (size_t i = 0; i < tx.size(); i++) Rm[tx[i].i] = alb[tx[i].m] * (am[i].luz + am[i].viva + am[i].reb); for (size_t i = 0; i < nc; i++) Rc[i] = ac[i].luz + ac[i].viva + ac[i].reb; for (size_t i = 0; i < vi.size(); i++) Rv[vi[i]] = av[vi[i]] * (avv[i].luz + avv[i].viva + avv[i].reb); };
	espalha();
	for (int q = 0; q < 4; q++) {
		bool fim = q == 3; int r = fim ? raios : 9; if (fim) { /* a direcao so soma a do ultimo rebote */ }
		auto um = [&](V p, V n, Amostra &a, Rng &g, int rr) { V d = a.dir; rebote(p, n, a, g, rr); if (!fim) a.dir = d; };
		divide(tx.size(), [&](size_t i, Rng &g) { um(tx[i].p, tx[i].n, am[i], g, r); }); divide(nc, [&](size_t i, Rng &g) { um(chaop(i), {0, 0, 1}, ac[i], g, r); }); divide(vi.size(), [&](size_t i, Rng &g) {
			if (!folha[vi[i]]) { um(P[vi[i]], N[vi[i]], avv[i], g, fim ? raios * 2 : 16); return; }
			V u = norma(V{g() * 2 - 1, g() * 2 - 1, g() * 2 - 1}); um(P[vi[i]], u, avv[i], g, fim ? raios : 9); V r0 = avv[i].reb; um(P[vi[i]], u * -1.f, avv[i], g, fim ? raios : 9); avv[i].reb = (avv[i].reb + r0) * .75f; avv[i].avesso = 0; });
		if (fim) divide(nq, [&](size_t i, Rng &g) { um(qp[i], qn[i], aq[i], g, raios * 2); });
		espalha(); printf("rebote %d  %.0fs\n", q + 1, seg()); fflush(stdout);
	}
	f = fopen(argv[2], "wb"); auto poe = [&](const Amostra &a, float ok) { V l = a.luz + a.reb; float k = 1 / max(lum(l), 1e-5f); float o[8] = {l.x, l.y, l.z, a.dir.x * k, a.dir.y * k, a.dir.z * k, a.ao, ok * (a.avesso > .45f ? 0.f : 1.f)}; fwrite(o, 4, 8, f); };
	vector<int> onde((size_t)W * H, -1); for (size_t i = 0; i < tx.size(); i++) onde[tx[i].i] = i; Amostra zero; zero.ao = 0; for (size_t i = 0; i < onde.size(); i++) onde[i] < 0 ? poe(zero, 0) : poe(am[onde[i]], 1);
	for (auto &a : ac) poe(a, 1); { vector<int> ov(nv, -1); for (size_t i = 0; i < vi.size(); i++) ov[vi[i]] = i; for (int i = 0; i < nv; i++) ov[i] < 0 ? poe(zero, 0) : poe(avv[ov[i]], 1); } for (auto &a : aq) poe(a, 1); fclose(f); printf("pronto %.0fs\n", seg()); return 0;
}
