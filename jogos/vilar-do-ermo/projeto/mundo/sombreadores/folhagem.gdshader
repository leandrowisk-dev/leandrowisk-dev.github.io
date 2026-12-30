shader_type spatial;
render_mode diffuse_lambert, specular_disabled, cull_disabled;
// Folhas, capim e moitas: recortes, com luz a atravessar. A árvore que tapa a câmera fica rala em vez de sumir.
#include "comum.gdshaderinc"
uniform sampler2D recorte : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D mato : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D baixas : filter_nearest, repeat_disable;
varying vec3 cor;
varying vec2 onde;
varying float rala;
varying float alto;
varying flat float sorte;
varying flat float novo;  // 1 = recorte de `mato`; 0 = folha de copa ou moita (`recorte`)

void vertex() {
	int q = int(UV2.y + 0.5);
	rala = (q > 0 ? texelFetch(baixas, ivec2(q % 64, q / 64), 0).r : 0.0) * step(0.9, VERTEX.y);
	float vento = sin(TIME * 1.1 + VERTEX.x * 0.35 + VERTEX.z * 0.21) + 0.5 * sin(TIME * 2.7 + VERTEX.x);
	novo = UV2.x;
	VERTEX.x += vento * (novo > 0.5 ? 0.05 * COLOR.a : 0.012) * min(VERTEX.y, 5.0);
	cor = COLOR.rgb;
	onde = VERTEX.xz;
	alto = VERTEX.y;
	sorte = fract(float(VERTEX_ID / 6) * 0.618034);  // um número por recorte
}

void fragment() {
	vec4 f = novo > 0.5 ? texture(mato, UV) : texture(recorte, UV);
	float trama = fract(52.98 * fract(dot(floor(FRAGCOORD.xy), vec2(0.0671, 0.00584))));
	vec4 m = texture(mancha, na_mancha(onde));
	float e = do_evento(m);
	if (f.a < 0.45 || rala * 0.86 > trama || alto > 1.3 && sorte < e * ev_mais.z) discard;
	vec3 c = no_tom(cor * f.rgb * (novo > 0.5 ? 1.0 : 0.95 - 0.3 * smoothstep(1.4, 0.0, alto)), onde);
	c = cinzas(c, vec3(0.4, 0.385, 0.36), tomado(mancha_de(m, onde), 0.5) * 0.8);
	c = cinzas(c, ra_chao.rgb, m.a * ra_chao.a);
	ALBEDO = cinzas(c, ev_chao.rgb, e * ev_chao.a);
}

// Lambert, e a luz que bate do outro lado da folha também passa, mais amarela.
void light() {
	float n = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	DIFFUSE_LIGHT += (vec3(n * 0.75) + vec3(0.42, 0.36, 0.16) * (novo > 0.5 ? 1.0 : 0.62)) * ATTENUATION * LIGHT_COLOR / PI;
}
