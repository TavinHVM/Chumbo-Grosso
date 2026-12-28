// Comprime os mapas de luz pro formato que a placa le direto: BC6H (cor HDR) e BC7 modo 6 (direcao + oclusao).
// uso: blocos hdr|rgba larg alt entrada.f32 saida.bin   (entrada: 3 ou 4 floats por ponto). Saida: 3 ints (tipo, larg, alt) + blocos
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <cstdint>
#include <vector>
#include <algorithm>
#include <thread>
using namespace std;
static const int PESO[16] = {0, 4, 9, 13, 17, 21, 26, 30, 34, 38, 43, 47, 51, 55, 60, 64};
struct Bits { uint8_t b[16]{}; int n = 0; void poe(uint32_t v, int k) { for (int i = 0; i < k; i++, n++) if (v >> i & 1) b[n >> 3] |= 1 << (n & 7); } };
static int meia(float f) { if (!(f > 0)) return 0; f = min(f, 60000.f); int e; float m = frexpf(f, &e); e += 14; if (e <= 0) return (int)(ldexpf(f, 24) + .5f); return min(0x7bff, (e << 10) + (int)((m * 2 - 1) * 1024 + .5f)); }
// ajusta uma reta aos 16 pontos: eixo principal, extremos, e um passo de minimos quadrados
template <int C> static void reta(const float p[16][C], float a[C], float b[C], int idx[16], float maxv) {
	float m[C] = {}; for (int i = 0; i < 16; i++) for (int c = 0; c < C; c++) m[c] += p[i][c] / 16; float cov[C][C] = {}; for (int i = 0; i < 16; i++) for (int c = 0; c < C; c++) for (int d = 0; d < C; d++) cov[c][d] += (p[i][c] - m[c]) * (p[i][d] - m[d]);
	float e[C]; for (int c = 0; c < C; c++) e[c] = sqrtf(cov[c][c]) + 1e-3f; for (int k = 0; k < 8; k++) { float q[C] = {}, l = 0; for (int c = 0; c < C; c++) { for (int d = 0; d < C; d++) q[c] += cov[c][d] * e[d]; l += q[c] * q[c]; } l = sqrtf(l); if (l < 1e-9f) break; for (int c = 0; c < C; c++) e[c] = q[c] / l; }
	float l = 0; for (int c = 0; c < C; c++) l += e[c] * e[c]; l = sqrtf(l) + 1e-12f; for (int c = 0; c < C; c++) e[c] /= l; float t0 = 1e9, t1 = -1e9; for (int i = 0; i < 16; i++) { float t = 0; for (int c = 0; c < C; c++) t += (p[i][c] - m[c]) * e[c]; t0 = min(t0, t); t1 = max(t1, t); }
	for (int c = 0; c < C; c++) { a[c] = min(maxv, max(0.f, m[c] + e[c] * t0)); b[c] = min(maxv, max(0.f, m[c] + e[c] * t1)); }
	for (int volta = 0; volta < 2; volta++) {
		float d[C], dd = 0; for (int c = 0; c < C; c++) { d[c] = b[c] - a[c]; dd += d[c] * d[c]; }
		for (int i = 0; i < 16; i++) { float t = 0; for (int c = 0; c < C; c++) t += (p[i][c] - a[c]) * d[c]; t = dd > 0 ? t / dd * 64 : 0; int q = 0; while (q < 15 && fabsf(PESO[q + 1] - t) <= fabsf(PESO[q] - t)) q++; idx[i] = q; }
		if (volta) break; float aa = 0, bb = 0, ab = 0, xa[C] = {}, xb[C] = {}; for (int i = 0; i < 16; i++) { float w = PESO[idx[i]] / 64.f, v = 1 - w; aa += v * v; bb += w * w; ab += v * w; for (int c = 0; c < C; c++) { xa[c] += v * p[i][c]; xb[c] += w * p[i][c]; } } float de = aa * bb - ab * ab; if (fabsf(de) < 1e-6f) continue;
		for (int c = 0; c < C; c++) { a[c] = min(maxv, max(0.f, (xa[c] * bb - xb[c] * ab) / de)); b[c] = min(maxv, max(0.f, (xb[c] * aa - xa[c] * ab) / de)); }
	}
}
int main(int, char **v) {
	bool hdr = !strcmp(v[1], "hdr"); int W = atoi(v[2]), H = atoi(v[3]), C = hdr ? 3 : 4; vector<float> p((size_t)W * H * C); FILE *f = fopen(v[4], "rb"); if (fread(p.data(), 4, p.size(), f) != p.size()) return 1; fclose(f); int bw = W / 4, bh = H / 4; vector<Bits> out((size_t)bw * bh);
	auto faz = [&](int y0, int y1) { for (int y = y0; y < y1; y++) for (int x = 0; x < bw; x++) {
		Bits B; int id[16];
		if (hdr) {
			float q[16][3], a[3], b[3]; for (int i = 0; i < 16; i++) for (int c = 0; c < 3; c++) q[i][c] = meia(p[((size_t)(y * 4 + i / 4) * W + x * 4 + i % 4) * 3 + c]); reta<3>(q, a, b, id, 0x7bff); int A[3], Z[3]; for (int c = 0; c < 3; c++) { A[c] = min(1023, (int)(a[c] * (64.f / 31.f) / 64.f)); Z[c] = min(1023, (int)(b[c] * (64.f / 31.f) / 64.f)); }
			if (id[0] > 7) { for (int c = 0; c < 3; c++) swap(A[c], Z[c]); for (int i = 0; i < 16; i++) id[i] = 15 - id[i]; }
			B.poe(3, 5); for (int c = 0; c < 3; c++) B.poe(A[c], 10); for (int c = 0; c < 3; c++) B.poe(Z[c], 10);
		} else {
			float q[16][4], a[4], b[4]; for (int i = 0; i < 16; i++) for (int c = 0; c < 4; c++) q[i][c] = min(1.f, max(0.f, p[((size_t)(y * 4 + i / 4) * W + x * 4 + i % 4) * 4 + c])) * 255; reta<4>(q, a, b, id, 255); int A[4], Z[4]; for (int c = 0; c < 4; c++) { A[c] = min(127, (int)(a[c] / 2)); Z[c] = min(127, (int)(b[c] / 2)); }
			if (id[0] > 7) { for (int c = 0; c < 4; c++) swap(A[c], Z[c]); for (int i = 0; i < 16; i++) id[i] = 15 - id[i]; }
			B.poe(64, 7); for (int c = 0; c < 4; c++) { B.poe(A[c], 7); B.poe(Z[c], 7); } B.poe(1, 1); B.poe(1, 1);
		}
		B.poe(id[0], 3); for (int i = 1; i < 16; i++) B.poe(id[i], 4); out[(size_t)y * bw + x] = B;
	} };
	thread t(faz, 0, bh / 2); faz(bh / 2, bh); t.join(); f = fopen(v[5], "wb"); int cab[3] = {hdr ? 1 : 2, W, H}; fwrite(cab, 4, 3, f); for (auto &b : out) fwrite(b.b, 1, 16, f); fclose(f); return 0;
}
