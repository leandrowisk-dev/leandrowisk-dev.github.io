shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
// Tudo o que é sólido no mundo: casas, muros, pedras, troncos. Imagens de relevo em camadas, cor no vértice, tudo num desenho por bloco.
// UV2.x = camada de `Relevo` + 20 (peça que já traz o escuro do pé no vértice) ou + 40 (o pé escurece aqui); 10 = brasa, 12 = vidro de janela, 14 = rosácea.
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
		float brilho = 1.0;
		vec3 miolo = vec3(0.0);
		vec3 reflexo = vec3(0.0);
		if (camada > -9.0) {
			float s = fract(dot(cor, vec3(13.7, 91.3, 47.9)));  // um número por janela
			float calor;
			float chumbo;
			vec2 v = UV;
			if (camada > -7.0) {  // rosácea: oito pétalas de vidro entre nervuras de pedra
				float raio = length(v);
				float volta = atan(v.y, v.x) / TAU * 8.0;
				float petala = fract(sin(floor(volta) * 12.9 + s) * 437.5);
				float junta = min(abs(fract(volta) - 0.5) * 2.0, 1.0);
				chumbo = smoothstep(0.86, 0.7, junta + 0.12 * smoothstep(0.7, 1.0, raio)) * smoothstep(0.03, 0.08, abs(raio - 0.32)) * smoothstep(0.97, 0.88, raio);
				chumbo = max(chumbo, step(raio, 0.28));
				calor = exp(-raio * raio * 1.6) * (0.65 + 0.6 * petala);
			} else {
				vec2 onde_arde = vec2(0.24 + 0.5 * s, 0.16 + 0.16 * fract(s * 7.0));
				vec2 d = (v - onde_arde) * vec2(1.0, 0.85);
				vec2 folha = floor(v * 2.0);
				float vidraca = fract(sin(dot(folha, vec2(12.9, 78.2)) + s * 40.0) * 437.5);
				calor = exp(-dot(d, d) * 5.5) * (0.8 + 0.4 * vidraca);
				// losangos de chumbo; de longe desfazem-se em vez de cintilar
				vec2 q = vec2(v.x + v.y * 1.24, v.x - v.y * 1.24) * 2.6;
				vec2 w = fwidth(q);
				vec2 fio = smoothstep(vec2(0.05), vec2(0.05) + w * 1.4 + 0.02, abs(fract(q) - 0.5) );
				chumbo = mix(mix(0.42, 1.0, min(fio.x, fio.y)), 0.86, smoothstep(0.2, 0.55, max(w.x, w.y)));
				chumbo *= 0.6 + 0.4 * smoothstep(0.0, 0.14, min(min(v.x, 1.0 - v.x), min(v.y, 1.0 - v.y)));
				// uma cortina, um pano, um armário: metade das janelas tem um lado tapado
				chumbo *= s > 0.5 ? mix(0.42, 1.0, smoothstep(0.02, 0.1, abs(v.x - 1.0) - 0.22 - 0.06 * r.g)) : 1.0;
			}
			float arde = 0.93 + 0.07 * sin(TIME * 7.0 + s * 50.0) * sin(TIME * 4.3 + s * 23.0);
			brilho = (0.34 + 1.05 * calor) * (0.75 + 0.5 * r.g) * chumbo * arde;
			miolo = vec3(0.34, 0.27, 0.15) * smoothstep(0.45, 1.0, calor) * chumbo;
			// o céu no vidro, numa faixa de través
			reflexo = vec3(0.05, 0.066, 0.09) * smoothstep(0.16, 0.0, abs(fract(v.x * 0.6 + v.y * 0.75 + s) - 0.5)) * chumbo;
		}
		vec3 viva = mix(cor * brilho + miolo, vec3(0.012, 0.014, 0.02), apagada);
		// tomada, uma parte das janelas volta a acender, com o verde dele
		vec3 fria = vec3(0.2, 0.86, 0.66) * step(1.33, dot(cor, vec3(1.0)));
		ALBEDO = vec3(0.01);
		// janela a que devolveram o lume arde mais do que as outras
		viva *= (1.0 - m.g) * (1.0 - e * ev_mais.y);
		EMISSION = mix(viva, fria * 0.75 * (brilho + 0.6 * miolo.r) * (1.0 + e * ev_mais.w), t) + reflexo;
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
		vec4 d = luz_de_dentro(onde.xz);
		// na galeria, o topo da rocha e o alto das paredes ficam na noite
		if (galeria_janela.z > 0.0) d.rgb *= mix(1.0, 0.16, smoothstep(1.55, 2.75, onde.y) * (l.y > 0.5 ? 1.0 : 0.75));
		vec3 c = cor * mix(vec3(0.13, 0.135, 0.16), vec3(1.5, 1.46, 1.38), s.g) * (0.72 + 0.56 * r.r);
		if (camada > 3.5) {
			float gosta = 0.17 * max(dot(l, vec3(0.72, 0.0, -0.69)), 0.0) + 0.13 * max(l.y, 0.0) + 0.12 * (1.0 - smoothstep(0.0, 0.6, onde.y));
			float musgo = smoothstep(0.65, 0.8, r.g * 0.6 + r.b * 0.32 + gosta + (s.g - 0.5) * 0.25);
			c = mix(c, vec3(0.12, 0.128, 0.062) * (0.35 + 1.5 * s.g) * (0.55 + dot(cor, vec3(1.0))), musgo * MUSGO[int(camada + 0.5) - 4] * d.a);
		}
		// o pé das paredes: escuro e húmido, com a beira incerta
		c *= mix(vec3(1.0), mix(vec3(0.48, 0.48, 0.52), vec3(1.0), smoothstep(-0.1, 0.95, onde.y + (r.g - 0.5) * 0.9)), pe * step(abs(l.y), 0.5));
		c = mix(c, vec3(0.036, 0.034, 0.036) + 0.55 * dot(c, vec3(0.3, 0.5, 0.2)), teto * smoothstep(0.35, 0.9, cortada));
		c = no_tom_de(c, onde.xz, d.rgb);
		c = cinzas(c, vec3(0.37, 0.385, 0.4), t * 0.62);
		c = cinzas(c, ra_chao.rgb, m.a * ra_chao.a * 0.5);
		ALBEDO = cinzas(c, ev_chao.rgb, e * ev_chao.a * 0.6);
	}
}
