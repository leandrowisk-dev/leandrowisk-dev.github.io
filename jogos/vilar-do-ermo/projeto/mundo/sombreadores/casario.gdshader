shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
// Tudo o que é sólido no mundo: casas, muros, pedras, troncos. Uma textura com camadas, cor no vértice.
#include "comum.gdshaderinc"
uniform sampler2DArray camadas : filter_linear_mipmap, repeat_enable;
uniform sampler2D baixas : filter_nearest, repeat_disable;  // quanto cada peça alta está baixada
uniform float altura_baixa = 1.0;
varying flat float camada;
varying flat float teto;
varying float cortada;
varying flat float apagada;
varying vec3 cor;
varying vec3 onde;

void vertex() {
	int q = int(UV2.y + 0.5);
	vec2 casa = q > 0 ? texelFetch(baixas, ivec2(q % 64, q / 64), 0).rg : vec2(0.0);
	cortada = casa.r;
	apagada = casa.g;
	camada = UV2.x;
	teto = step(0.3, NORMAL.y) * step(altura_baixa + 0.05, VERTEX.y);
	if (VERTEX.y > altura_baixa) {
		VERTEX.y = mix(VERTEX.y, altura_baixa, cortada);
	}
	cor = COLOR.rgb;
	onde = VERTEX;
}

void fragment() {
	vec4 m = texture(mancha, na_mancha(onde.xz));
	float e = do_evento(m);
	float grao = texture(camadas, vec3(onde.xz * 0.13 + onde.y * 0.09, 0.0)).r;
	float t = tomado(mancha_de(m, e), grao);
	if (camada > 9.5) {
		vec3 viva = mix(cor, vec3(0.012, 0.014, 0.02), apagada);
		// tomada, uma parte das janelas volta a acender, com o verde dele
		vec3 fria = vec3(0.2, 0.86, 0.66) * step(1.33, dot(cor, vec3(1.0)));
		ALBEDO = vec3(0.01);
		// janela a que devolveram o lume arde mais do que as outras
		viva *= (1.0 - m.g * (1.0 - e * ev_mais.x)) * (1.0 - e * ev_mais.y) * (1.0 + e * ev_mais.x);
		EMISSION = mix(viva, fria * 0.75 * (1.0 + e * ev_mais.w), t);
	} else {
		vec2 uv = UV;
		// casa baixada: a parede encolheu, mas a pedra não
		if (cortada > 0.02 && teto < 0.5) uv.y = mix(uv.y, -onde.y / 2.4, step(0.5, cortada));
		float g = texture(camadas, vec3(uv, camada)).r;
		vec3 c = cor * g * 0.88;
		c = mix(c, vec3(0.09, 0.08, 0.078) + 0.06 * texture(camadas, vec3(onde.xz * 0.5, 3.0)).r, teto * smoothstep(0.35, 0.9, cortada));
		c = cinzas(c, vec3(0.40, 0.42, 0.44), t * 0.7);
		c = cinzas(c, ra_chao.rgb, m.a * ra_chao.a * 0.5);
		ALBEDO = cinzas(c, ev_chao.rgb, e * ev_chao.a * 0.6);
	}
}
