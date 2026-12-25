shader_type spatial;
render_mode diffuse_lambert, specular_disabled, cull_disabled;
// Folhas, capim e moitas: recortes. A árvore que tapa a câmera fica rala em vez de sumir.
#include "comum.gdshaderinc"
uniform sampler2D recorte : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D baixas : filter_nearest, repeat_disable;
varying vec3 cor;
varying vec2 onde;
varying float rala;
varying float alto;
varying flat float sorte;

void vertex() {
	int q = int(UV2.y + 0.5);
	rala = (q > 0 ? texelFetch(baixas, ivec2(q % 64, q / 64), 0).r : 0.0) * step(0.9, VERTEX.y);
	float vento = sin(TIME * 1.1 + VERTEX.x * 0.35 + VERTEX.z * 0.21) + 0.5 * sin(TIME * 2.7 + VERTEX.x);
	VERTEX.x += vento * 0.012 * min(VERTEX.y, 5.0);
	cor = COLOR.rgb;
	onde = VERTEX.xz;
	alto = VERTEX.y;
	sorte = fract(float(VERTEX_ID / 6) * 0.618034);  // um número por recorte
}

void fragment() {
	vec4 f = texture(recorte, UV);
	float trama = fract(52.98 * fract(dot(floor(FRAGCOORD.xy), vec2(0.0671, 0.00584))));
	vec4 m = texture(mancha, na_mancha(onde));
	float e = do_evento(m);
	if (f.a < 0.45 || rala * 0.86 > trama || alto > 1.3 && sorte < e * ev_mais.z) discard;
	float t = tomado(mancha_de(m, e), 0.5);
	vec3 c = cinzas(cor * f.rgb, vec3(0.4, 0.385, 0.36), t * 0.88);
	c = cinzas(c, ra_chao.rgb, m.a * ra_chao.a);
	ALBEDO = cinzas(c, ev_chao.rgb, e * ev_chao.a);
}
