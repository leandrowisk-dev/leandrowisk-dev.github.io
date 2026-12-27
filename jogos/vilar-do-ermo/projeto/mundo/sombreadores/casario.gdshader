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
varying vec3 lado;  // para onde a face olha, no mundo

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
	lado = NORMAL;
}

// Pedra e madeira com relevo (camadas de 20 para cima, de `Relevo`): nódoas, musgo do lado da sombra, a cor própria do lugar.
vec3 com_relevo(vec2 uv, vec3 ruido, inout vec3 normal, vec3 ponto) {
	vec3 s = texture(relevo, vec3(uv, camada - 20.0)).rgb;
	vec2 n = (s.rb - 0.5) * 2.0;
	// base da imagem sobre a face, tirada do próprio desenho: a malha não precisa de a trazer
	vec3 px = dFdx(ponto);
	vec3 py = dFdy(ponto);
	vec2 ux = dFdx(uv);
	vec2 uy = dFdy(uv);
	vec3 a = cross(py, normal);
	vec3 b = cross(normal, px);
	vec3 t = a * ux.x + b * uy.x;
	vec3 q = a * ux.y + b * uy.y;
	float escala = inversesqrt(max(max(dot(t, t), dot(q, q)), 1e-12));
	normal = normalize(normal * sqrt(max(1.0 - dot(n, n), 0.05)) + (t * n.x + q * n.y) * escala);
	vec3 c = cor * mix(vec3(0.13, 0.135, 0.16), vec3(1.5, 1.46, 1.38), s.g) * (0.72 + 0.56 * ruido.r);
	if (camada > 23.5 && camada < 25.5) {
		vec3 l = normalize(lado);
		float gosta = 0.17 * max(dot(l, vec3(0.72, 0.0, -0.69)), 0.0) + 0.13 * max(l.y, 0.0) + 0.12 * (1.0 - smoothstep(0.0, 0.6, onde.y));
		float musgo = smoothstep(0.65, 0.8, ruido.g * 0.6 + ruido.b * 0.32 + gosta + (s.g - 0.5) * 0.25);
		c = mix(c, vec3(0.13, 0.145, 0.055) * (0.35 + 1.5 * s.g) * (0.55 + dot(cor, vec3(1.0))), musgo * 0.85);
	}
	return no_tom(c);
}

void fragment() {
	vec4 m = texture(mancha, na_mancha(onde.xz));
	float e = do_evento(m);
	if (camada > 19.5) {
		vec3 r = texture(misturas, vec2(onde.x + onde.y * 0.37, onde.z - onde.y * 0.61) * 0.16).rgb;
		vec3 n = NORMAL;
		vec3 c = com_relevo(UV, r, n, VERTEX);
		NORMAL = n;
		float t = tomado(max(mancha_de(m, e), e_novo(onde.xz) * lugar_tomado), r.b);
		c = cinzas(c, vec3(0.36, 0.385, 0.41), t * 0.7);
		c = cinzas(c, ra_chao.rgb, m.a * ra_chao.a * 0.5);
		ALBEDO = cinzas(c, ev_chao.rgb, e * ev_chao.a * 0.6);
	} else {
		float grao = texture(camadas, vec3(onde.xz * 0.13 + onde.y * 0.09, 0.0)).r;
		float t = tomado(mancha_de(m, e), grao);
		if (camada > 9.5) {
			vec3 viva = mix(cor, vec3(0.012, 0.014, 0.02), apagada);
			// tomada, uma parte das janelas volta a acender, com o verde dele
			vec3 fria = vec3(0.2, 0.86, 0.66) * step(1.33, dot(cor, vec3(1.0)));
			ALBEDO = vec3(0.01);
			// janela a que devolveram o lume arde mais do que as outras
			viva *= (1.0 - m.g) * (1.0 - e * ev_mais.y);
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
}
