shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
// Chão. O de sempre: terra tingida pela cor do vértice, e por cima uma segunda camada (calçada, lavoura ou laje) com a borda
// recortada pelo próprio grão. O novo (`e_novo`): terra, erva, folhas e seixo misturados por ruído e pela pele do bloco, com relevo e água.
// Leituras por ponto: 5 no de sempre (6 com segunda camada), 5 no novo (6 dentro de poça); mais 1 quando há evento.
#include "comum.gdshaderinc"
uniform sampler2DArray camadas : filter_linear_mipmap, repeat_enable;
uniform sampler2DArray peles : filter_linear, repeat_disable;
uniform vec3 ceu_na_agua = vec3(0.35, 0.36, 0.4);
varying flat float camada;
varying flat float pele_de;  // camada da pele + 1; 0 = bloco sem pele
varying float peso;
varying float novo;
varying vec3 cor;
varying vec2 onde;

const vec3 FUNDO[4] = vec3[](vec3(0.05, 0.037, 0.028), vec3(0.045, 0.044, 0.024), vec3(0.045, 0.028, 0.018), vec3(0.05, 0.043, 0.036));
const vec3 CIMA[4] = vec3[](vec3(0.37, 0.31, 0.25), vec3(0.53, 0.52, 0.31), vec3(0.46, 0.29, 0.17), vec3(0.33, 0.315, 0.3));

void vertex() {
	camada = UV2.x;
	pele_de = UV2.y;
	peso = COLOR.a;
	cor = COLOR.rgb;
	onde = VERTEX.xz;
	novo = UV2.y > 0.5 ? e_novo(VERTEX.xz) : 0.0;
}

vec3 de_sempre(vec2 uv, out float fino, out float largo) {
	float grao = texture(camadas, vec3(onde / 3.2, 0.0)).r;
	largo = texture(camadas, vec3(onde * 0.041 + 0.3, 0.0)).r;
	float miudo = texture(camadas, vec3(onde / 1.13 + 0.37, 0.0)).r;
	fino = texture(camadas, vec3(onde * 0.13, 0.0)).r;
	vec3 c = cor * grao * (0.28 + 0.62 * miudo) * (0.62 + 0.7 * largo) * 0.86;
	if (peso > 0.01) {
		float cima = texture(camadas, vec3(uv, camada)).r;
		vec3 tinta = camada < 1.5 ? vec3(0.5, 0.485, 0.46) : (camada < 8.5 ? vec3(0.42, 0.355, 0.3) : vec3(0.48, 0.47, 0.45));
		float k = smoothstep(0.38, 0.62, peso + (cima - 0.62) * 0.55);
		c = mix(c, tinta * cima * (0.4 + 0.42 * largo), k);
	}
	return c;
}

// `n` = inclinação, `agua` = quanto brilha de céu
vec3 do_novo(out vec2 n, out float agua, out float fino, out float largo) {
	vec3 r = texture(misturas, onde / 17.0).rgb;
	vec2 torto = r.gb - 0.5;
	vec2 dentro = vec2(onde.x, -onde.y) / 20.0;
	dentro -= floor(dentro);
	vec4 pele = texture(peles, vec3((dentro * 95.0 + 0.5) / 96.0 + torto * 0.022, pele_de - 1.0));
	float pisado = smoothstep(0.3, 0.66, pele.g + (r.b - 0.5) * 0.75);
	float verde = (1.0 - pisado) * smoothstep(0.26, 0.48, r.r * 0.62 + r.g * 0.38 + (r.b - 0.5) * 0.35);
	float caida = smoothstep(0.6, 0.8, pele.a * 0.62 + r.g * 0.5 + (r.b - 0.5) * 0.5) * (1.0 - 0.75 * pisado);
	float cascalho = smoothstep(0.55, 0.75, r.g * 0.55 + r.b * 0.5 + 0.1 * pisado) * (0.3 + 0.2 * pisado);
	vec4 w = vec4(0.42 + 0.5 * pisado, verde, caida * 1.15, cascalho * 0.85);
	// só as duas maiores se leem; tirar-lhes a terceira faz a troca sem degrau
	int a = 0;
	int b = 1;
	if (w.y > w.x) { a = 1; b = 0; }
	float terceira = 0.0;
	for (int i = 2; i < 4; i++) {
		if (w[i] > w[a]) { terceira = w[b]; b = a; a = i; }
		else if (w[i] > w[b]) { terceira = w[b]; b = i; }
		else { terceira = max(terceira, w[i]); }
	}
	vec2 uv = onde / 2.7 + vec2(r.r, -r.r) * 0.16;  // só a mancha larga entorta: a miúda faria redemoinhos
	vec3 sa = texture(relevo, vec3(uv, float(a))).rgb;
	vec3 sb = texture(relevo, vec3(uv, float(b))).rgb;
	float k = (w[b] - terceira) / max(w[a] + w[b] - 2.0 * terceira, 0.001);
	k = smoothstep(0.34, 0.66, k + (sb.g - sa.g) * 0.55);  // a que está mais alta passa por cima
	vec3 ca = mix(FUNDO[a], CIMA[a], sa.g * sa.g * 0.55 + sa.g * 0.45);
	vec3 cb = mix(FUNDO[b], CIMA[b], sb.g * sb.g * 0.55 + sb.g * 0.45);
	vec3 c = mix(ca, cb, k);
	float alto = mix(sa.g, sb.g, k);
	n = (mix(sa.rb, sb.rb, k) - 0.5) * 2.0;
	c *= mix(vec3(1.0), cor * 2.45, 0.28) * (0.68 + 0.68 * r.r);
	// água: primeiro a terra escurece, depois os fundos enchem
	float molhado = pele.b + (r.g - 0.5) * 0.5;
	float humido = smoothstep(0.2, 0.62, molhado);
	agua = smoothstep(0.62, 0.76, molhado - (alto - 0.45) * 0.42);
	c *= mix(1.0, 0.5, humido) * mix(1.0, 0.45, agua);
	n *= (1.0 - 0.95 * agua) * (1.0 - 0.4 * pisado);  // o caminho está calcado: menos relevo debaixo da luta
	c *= mix(vec3(0.24, 0.26, 0.33), vec3(1.0), pele.r);
	agua = max(agua, humido * 0.09 * smoothstep(0.3, 0.6, alto)) * (0.3 + 0.7 * pele.r);
	fino = r.b;
	largo = r.r * 0.6 + 0.35;
	return no_tom(c);
}

void fragment() {
	vec3 c;
	vec2 n = vec2(0.0);
	float agua = 0.0;
	float fino;
	float largo;
	if (novo > 0.99) {
		c = do_novo(n, agua, fino, largo);
	} else {
		c = de_sempre(UV, fino, largo);
		if (novo > 0.01) {
			float f2;
			float l2;
			vec3 c2 = do_novo(n, agua, f2, l2);
			float k = smoothstep(0.2, 0.8, novo + (f2 - 0.5) * 0.9);
			c = mix(c, c2, k);
			n *= k;
			agua *= k;
		}
	}
	vec4 m = texture(mancha, na_mancha(onde));
	float e = tomado(do_evento(m), fino);
	float t = tomado(max(mancha_de(m, e), novo * lugar_tomado), fino);
	c = cinzas(c, vec3(0.29, 0.295, 0.315), t * 0.9);
	c = cinzas(c, ra_chao.rgb, tomado(m.a, fino) * ra_chao.a);
	c = cinzas(c, ev_chao.rgb, e * ev_chao.a);
	ALBEDO = c;
	if (novo > 0.01) {
		NORMAL = normalize((VIEW_MATRIX * vec4(n.x, sqrt(max(1.0 - dot(n, n), 0.05)), n.y, 0.0)).xyz);
	}
	// a frente da mancha brilha de leve: é ali que ela ainda está comendo
	EMISSION = vec3(0.03, 0.42, 0.27) * t * (1.0 - t) * 1.1;
	// e deixa um fio de verde nos veios mais fundos
	EMISSION += vec3(0.02, 0.2, 0.14) * t * smoothstep(0.5, 0.36, largo) * smoothstep(0.62, 0.45, fino);
	if (agua > 0.01) {
		float nuvem = agua > 0.2 ? texture(misturas, onde * 0.045 + n * 0.3 + vec2(TIME * 0.006, 0.0)).r : 0.5;
		EMISSION += ceu_na_agua * agua * (0.25 + 1.1 * smoothstep(0.35, 0.75, nuvem)) * (1.0 - 0.5 * e);
	}
	// evento: veios finos por cima de tudo, e o brilho corre por eles (0,78 é o meio da textura da terra)
	if (ev_brilho.a > 0.0) {
		float fundo = textureLod(camadas, vec3(onde * 0.03 + 0.3, 0.0), 2.0).r;
		float veio = 1.0 - smoothstep(0.0, 0.15, abs(abs(fundo - 0.782) / 0.035 + (fino - 0.785) * 1.4));
		EMISSION += ev_brilho.rgb * e * veio * (0.5 + 0.4 * sin(TIME * ev_brilho.a + largo * 24.0 + onde.x * 0.12));
	}
}
