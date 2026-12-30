shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
// Chão: terra, erva, folhas e seixo misturados por ruído, pelo carácter da zona (no vértice) e pela pele do bloco; por cima, com a
// borda recortada pelo próprio relevo, uma segunda camada (calçada, laje ou lavoura). Com água nos fundos.
// Leituras por ponto: 5 em todo o lado, 6 dentro de poça; mais 1 quando há evento.
#include "comum.gdshaderinc"
uniform sampler2DArray peles : filter_linear, repeat_disable;
uniform vec3 ceu_na_agua = vec3(0.35, 0.36, 0.4);
varying flat float camada;
varying flat float pele_de;  // camada da pele + 1; 0 = bloco sem pele
varying float peso;
varying vec3 cor;
varying vec4 zona;   // erva, folha caída, cascalho (0,5 = o normal) e pisado
varying vec2 zona2;  // humidade, fundo de rio
varying vec2 onde;

const vec3 FUNDO[5] = vec3[](vec3(0.055, 0.042, 0.032), vec3(0.05, 0.048, 0.027), vec3(0.05, 0.031, 0.02), vec3(0.055, 0.048, 0.04), vec3(0.07, 0.069, 0.07));
const vec3 CIMA[5] = vec3[](vec3(0.345, 0.312, 0.272), vec3(0.56, 0.55, 0.33), vec3(0.36, 0.245, 0.16), vec3(0.28, 0.274, 0.262), vec3(0.235, 0.232, 0.232));

void vertex() {
	camada = UV2.x;
	pele_de = UV2.y;
	peso = COLOR.a;
	cor = COLOR.rgb * 2.0;
	zona = CUSTOM0;
	zona2 = CUSTOM1.xy;
	onde = VERTEX.xz;
}

void fragment() {
	vec3 r = texture(misturas, onde / 17.0).rgb;
	vec4 pele = vec4(1.0, 0.0, 0.0, 0.35);
	if (pele_de > 0.5) {
		vec2 dentro = vec2(onde.x, -onde.y) / 20.0;
		dentro -= floor(dentro);
		pele = textureLod(peles, vec3((dentro * 95.0 + 0.5) / 96.0 + (r.gb - 0.5) * 0.022, pele_de - 1.0), 0.0);
	}
	float pisado = smoothstep(0.3, 0.66, max(pele.g, zona.a) + (r.b - 0.5) * 0.75);
	float verde = (1.0 - pisado) * smoothstep(0.26, 0.48, r.r * 0.62 + r.g * 0.38 + (r.b - 0.5) * 0.35 + (zona.r - 0.5) * 0.7);
	float caida = smoothstep(0.6, 0.8, pele.a * 0.62 + r.g * 0.5 + (r.b - 0.5) * 0.5 + (zona.g - 0.5) * 0.6) * (1.0 - 0.75 * pisado);
	float cascalho = smoothstep(0.55, 0.75, r.g * 0.55 + r.b * 0.5 + 0.1 * pisado + (zona.b - 0.5) * 0.5) * (0.3 + 0.2 * pisado + 1.6 * max(zona.b - 0.5, 0.0));
	float w[5] = float[](0.42 + 0.5 * pisado, verde, caida * 1.15, cascalho * 0.85, smoothstep(0.28, 0.62, peso + (r.b - 0.5) * 0.5) * 1.7);
	// só as duas maiores se leem; tirar-lhes a terceira faz a troca sem degrau
	int a = 0;
	int b = 1;
	if (w[1] > w[0]) { a = 1; b = 0; }
	float terceira = 0.0;
	for (int i = 2; i < 5; i++) {
		if (w[i] > w[a]) { terceira = w[b]; b = a; a = i; }
		else if (w[i] > w[b]) { terceira = w[b]; b = i; }
		else { terceira = max(terceira, w[i]); }
	}
	vec2 uv = onde / 2.7 + vec2(r.r, -r.r) * 0.16;  // só a mancha larga entorta: a miúda faria redemoinhos
	vec3 sa = textureGrad(relevo, a == 4 ? vec3(UV, camada) : vec3(uv, float(a)), dFdx(onde) / 2.7, dFdy(onde) / 2.7).rgb;
	vec3 sb = textureGrad(relevo, b == 4 ? vec3(UV, camada) : vec3(uv, float(b)), dFdx(onde) / 2.7, dFdy(onde) / 2.7).rgb;
	float k = (w[b] - terceira) / max(w[a] + w[b] - 2.0 * terceira, 0.001);
	k = smoothstep(0.34, 0.66, k + (sb.g - sa.g) * 0.55);  // a que está mais alta passa por cima
	const float TINTA[5] = float[](0.62, 1.0, 0.45, 0.5, 0.35);  // quanto cada uma aceita a cor da zona
	// a laje quer mais luz do que a calçada: as praças é que têm multidão em cima
	float da_laje = camada > 8.5 && camada < 9.5 ? 1.35 : 1.0;
	vec3 ca = mix(FUNDO[a], CIMA[a], sa.g * sa.g * 0.55 + sa.g * 0.45) * mix(vec3(1.0), cor, TINTA[a]) * (a == 4 ? da_laje : 1.0);
	vec3 cb = mix(FUNDO[b], CIMA[b], sb.g * sb.g * 0.55 + sb.g * 0.45) * mix(vec3(1.0), cor, TINTA[b]) * (b == 4 ? da_laje : 1.0);
	vec3 c = mix(ca, cb, k);
	float alto = mix(sa.g, sb.g, k);
	vec2 n = (mix(sa.rb, sb.rb, k) - 0.5) * 2.0;
	c *= (0.7 + 0.64 * r.r) * (1.0 + 0.3 * zona.a * pisado);
	// água: primeiro a terra escurece, depois os fundos enchem
	float molhado = pele.b + zona2.x * 0.62 + (r.g - 0.5) * 0.5;
	float humido = smoothstep(0.2, 0.62, molhado);
	float agua = smoothstep(0.62, 0.76, molhado - (alto - 0.45) * 0.42) * (1.0 - zona2.y);
	c *= mix(1.0, 0.56, humido) * mix(1.0, 0.45, agua);
	n *= (1.0 - 0.95 * agua) * (1.0 - 0.35 * pisado);  // o caminho está calcado: menos relevo debaixo da luta
	c *= mix(vec3(0.42, 0.44, 0.49), vec3(1.0), pele.r);
	agua = max(agua, humido * 0.09 * smoothstep(0.3, 0.6, alto)) * (0.3 + 0.7 * pele.r);
	float fino = r.b;
	c = no_tom(c, onde);

	vec4 m = texture(mancha, na_mancha(onde));
	float e = tomado(do_evento(m), fino);
	float t = tomado(mancha_de(m, onde), fino);
	c = cinzas(c, vec3(0.3, 0.3, 0.31), t * 0.8);
	c = cinzas(c, ra_chao.rgb, tomado(m.a, fino) * ra_chao.a);
	c = cinzas(c, ev_chao.rgb, e * ev_chao.a);
	ALBEDO = c;
	NORMAL = normalize((VIEW_MATRIX * vec4(n.x, sqrt(max(1.0 - dot(n, n), 0.05)), n.y, 0.0)).xyz);
	// a frente da mancha brilha de leve: é ali que ela ainda está comendo
	EMISSION = vec3(0.03, 0.42, 0.27) * t * (1.0 - t) * 1.1;
	// e deixa um fio de verde nos veios mais fundos
	EMISSION += vec3(0.02, 0.2, 0.14) * t * smoothstep(0.42, 0.25, r.r) * smoothstep(0.62, 0.45, fino);
	if (agua > 0.01) {
		float nuvem = agua > 0.2 ? textureLod(misturas, onde * 0.045 + n * 0.3 + vec2(TIME * 0.006, 0.0), 0.0).r : 0.5;
		EMISSION += ceu_na_agua * agua * (0.25 + 1.1 * smoothstep(0.35, 0.75, nuvem)) * (1.0 - 0.5 * e);
	}
	// evento: veios finos por cima de tudo, e o brilho corre por eles
	if (ev_brilho.a > 0.0) {
		float fundo = textureLod(misturas, onde * 0.021 + 0.3, 1.0).g;
		float veio = 1.0 - smoothstep(0.0, 0.15, abs(abs(fundo - 0.5) / 0.16 + (fino - 0.5) * 0.5));
		EMISSION += ev_brilho.rgb * e * veio * (0.5 + 0.4 * sin(TIME * ev_brilho.a + r.r * 15.0 + onde.x * 0.12));
	}
}
