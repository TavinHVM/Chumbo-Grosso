shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled, depth_draw_never;
// Segunda demao em quem atira, so na camera lenta. A tinta de baixo sumia no nevoeiro e de longe: esta nao pega neblina,
// e o corpo engrossa um fio com a distancia pra continuar aparecendo.
global uniform float camera_lenta;
varying float longe;

void vertex() {
	longe = length((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz);
	VERTEX += NORMAL * (0.0015 + clamp(longe - 9.0, 0.0, 60.0) * 0.0009);
}

void fragment() {
	vec3 pra_cima = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz;
	float volume = 0.09 + 0.17 * clamp(pra_cima.y * 0.6 + 0.35 * dot(NORMAL, normalize(vec3(-0.5, 0.4, 0.75))) + 0.1, 0.0, 1.0);
	volume += 0.25 * pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	volume *= 1.0 + 1.1 * smoothstep(9.0, 40.0, longe);
	ALBEDO = vec3(1.0, 0.0, 0.75) * volume * 0.26;
	// de perto a roupa de baixo ja vem vermelha e com detalhe; esta demao so toma conta quando a distancia ou a neblina apagam ela
	ALPHA = camera_lenta * smoothstep(7.0, 20.0, longe);
}
