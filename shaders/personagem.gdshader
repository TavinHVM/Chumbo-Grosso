shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
// Gente: foto na pele e na roupa, relevo, pele com luz por dentro e um contorno frio discreto.
uniform sampler2D foto : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D relevo_tex : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D grao : hint_default_white, repeat_enable, filter_linear_mipmap;
uniform sampler2D orm : hint_default_white, repeat_enable, filter_linear_mipmap_anisotropic;   // oclusao, aspereza, metal
uniform float usa_orm = 0.0;
uniform vec3 tom : source_color = vec3(1.0);
uniform float relevo = 0.0;
uniform float aspereza = 0.7;
uniform float pele = 0.0;
uniform float verniz = 0.0;
uniform vec3 cor_contorno : source_color = vec3(0.45, 0.6, 0.85);
uniform float contorno = 0.14;
uniform float dor = 0.0;

void fragment() {
	vec4 f = texture(foto, UV);
	float g = texture(grao, UV * 5.0).r;
	ALBEDO = f.rgb * tom;
	ROUGHNESS = clamp(aspereza + (g - 0.5) * 0.35, 0.05, 1.0);
	vec3 o = texture(orm, UV).rgb;
	ROUGHNESS = mix(ROUGHNESS, clamp(o.g + (g - 0.5) * 0.12, 0.05, 1.0), usa_orm);
	METALLIC = o.b * usa_orm;
	AO = mix(1.0, o.r, usa_orm);
	AO_LIGHT_AFFECT = 0.35;
	SPECULAR = 0.45;
	NORMAL_MAP = texture(relevo_tex, UV).rgb;
	NORMAL_MAP_DEPTH = relevo;
	CLEARCOAT = verniz;
	CLEARCOAT_ROUGHNESS = 0.12;
#if CURRENT_RENDERER == RENDERER_FORWARD_PLUS
	SSS_STRENGTH = pele;
#endif
	float borda = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.5);
	EMISSION = cor_contorno * borda * contorno * (0.35 + 0.65 * clamp(NORMAL.y + 0.4, 0.0, 1.0)) + vec3(0.9, 0.12, 0.05) * dor * 0.025;
}
