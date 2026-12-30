shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
// Tudo o que é sólido no mundo: casas, muros, pedras, troncos. Imagens de relevo em camadas, cor no vértice, tudo num desenho por bloco.
// UV2.x = camada de `Relevo` + 20 (peça que já traz o escuro do pé no vértice) ou + 40 (o pé escurece aqui); 10 = luz de janela ou brasa.
// Leituras por ponto: 3.
#include "comum.gdshaderinc"
uniform sampler2D baixas : filter_nearest, repeat_disable;  // quanto cada peça alta está baixada
uniform float altura_baixa = 1.0;
varying flat float camada;
varying flat float pe;
varying flat float teto;
varying float cortada;
varying flat float apagada;
varying vec3 cor;
varying vec3 onde;
varying vec3 lado;  // para onde a face olha, no mundo

// quanto musgo (ou humidade, na cal) cada superfície agarra: rocha, alvenaria, madeira, casca, calçada, laje, cantaria, sulcos, telha, lousa, colmo, cal, pano
const float MUSGO[13] = float[](0.85, 0.85, 0.12, 0.6, 0.5, 0.6, 0.62, 0.0, 0.6, 0.6, 0.8, 0.45, 0.12);

void vertex() {
	int q = int(UV2.y + 0.5);
	vec2 casa = q > 0 ? texelFetch(baixas, ivec2(q % 64, q / 64), 0).rg : vec2(0.0);
	cortada = casa.r;
	apagada = casa.g;
	pe = step(39.5, UV2.x);
	camada = UV2.x - 20.0 - 20.0 * pe;
	teto = step(0.3, NORMAL.y) * step(altura_baixa + 0.05, VERTEX.y);
	if (VERTEX.y > altura_baixa) {
		VERTEX.y = mix(VERTEX.y, altura_baixa, cortada);
	}
	cor = COLOR.rgb;
	onde = VERTEX;
	lado = NORMAL;
}

void fragment() {
	vec4 m = texture(mancha, na_mancha(onde.xz));
	float e = do_evento(m);
	vec3 r = texture(misturas, vec2(onde.x + onde.y * 0.37, onde.z - onde.y * 0.61) * 0.16).rgb;
	float t = tomado(mancha_de(m, onde.xz), r.b);
	if (camada < 0.0) {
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
		if (cortada > 0.02 && teto < 0.5) uv.y = mix(uv.y, -onde.y / 2.2, step(0.5, cortada));
		vec3 s = texture(relevo, vec3(uv, camada)).rgb;
		vec2 n = (s.rb - 0.5) * 2.0;
		// base da imagem sobre a face, tirada do próprio desenho: a malha não precisa de a trazer
		vec3 px = dFdx(VERTEX);
		vec3 py = dFdy(VERTEX);
		vec2 ux = dFdx(UV);
		vec2 uy = dFdy(UV);
		vec3 a = cross(py, NORMAL);
		vec3 b = cross(NORMAL, px);
		vec3 ta = a * ux.x + b * uy.x;
		vec3 tb = a * ux.y + b * uy.y;
		float escala = inversesqrt(max(max(dot(ta, ta), dot(tb, tb)), 1e-12));
		NORMAL = normalize(NORMAL * sqrt(max(1.0 - dot(n, n), 0.05)) + (ta * n.x + tb * n.y) * escala);
		vec3 l = normalize(lado);
		vec3 c = cor * mix(vec3(0.13, 0.135, 0.16), vec3(1.5, 1.46, 1.38), s.g) * (0.72 + 0.56 * r.r);
		if (camada > 3.5) {
			float gosta = 0.17 * max(dot(l, vec3(0.72, 0.0, -0.69)), 0.0) + 0.13 * max(l.y, 0.0) + 0.12 * (1.0 - smoothstep(0.0, 0.6, onde.y));
			float musgo = smoothstep(0.65, 0.8, r.g * 0.6 + r.b * 0.32 + gosta + (s.g - 0.5) * 0.25);
			c = mix(c, vec3(0.12, 0.128, 0.062) * (0.35 + 1.5 * s.g) * (0.55 + dot(cor, vec3(1.0))), musgo * MUSGO[int(camada + 0.5) - 4]);
		}
		// o pé das paredes: escuro e húmido, com a beira incerta
		c *= mix(vec3(1.0), mix(vec3(0.48, 0.48, 0.52), vec3(1.0), smoothstep(-0.1, 0.95, onde.y + (r.g - 0.5) * 0.9)), pe * step(abs(l.y), 0.5));
		c = mix(c, vec3(0.036, 0.034, 0.036) + 0.55 * dot(c, vec3(0.3, 0.5, 0.2)), teto * smoothstep(0.35, 0.9, cortada));
		c = no_tom(c, onde.xz);
		c = cinzas(c, vec3(0.37, 0.385, 0.4), t * 0.62);
		c = cinzas(c, ra_chao.rgb, m.a * ra_chao.a * 0.5);
		ALBEDO = cinzas(c, ev_chao.rgb, e * ev_chao.a * 0.6);
	}
}
