shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, blend_premul_alpha, fog_disabled;
// O golpe que varre. Quatro coisas numa passagem: o corpo escuro, que só tapa; o fio de luz na beira de fora; os riscos soltos; e, no chão,
// a marca. VERTEX = (ao longo, de dentro para fora, no chão). `idades` = há quanto tempo a lâmina passou em cada ponto (0 agora, 1 some,
// menos de zero ainda não passou). Ver `arco_do_golpe.gd`.
uniform sampler2D marcas : filter_linear_mipmap, repeat_enable;  // b = névoa
uniform vec4 cor_corpo = vec4(0.05, 0.05, 0.05, 1.0);
uniform vec4 cor_fio = vec4(1.0);
uniform vec4 cor_risco = vec4(0.7, 0.6, 0.5, 1.0);
uniform float brasa = 0.0;
uniform vec4 forcas = vec4(1.0);   // corpo, fio, riscos, mancha
uniform vec4 medidas = vec4(1.0);  // alcance, meia abertura, altura na beira, altura por dentro
uniform float dentro = 0.5;
uniform float sentido = 1.0;
uniform float semente = 0.0;
uniform float cabeca = 0.0;
uniform float clarao = 0.0;
uniform float no_chao = -1.0;
uniform float cai = 0.0;  // 1 = vem de cima e acaba no chão
uniform float idades[33];
varying vec2 p;
varying float idade;
varying flat float chao;

vec3 queda(float n) {
	float sobe = mix(1.75, -0.5, n);
	float lado = -0.3 * (1.0 - n) * sentido;
	float r = mix(0.6, 0.86, n) * medidas.x;
	return vec3(sin(lado) * cos(sobe) * r, 1.1 + sin(sobe) * r, cos(lado) * cos(sobe) * r);
}

void vertex() {
	p = VERTEX.xy;
	chao = VERTEX.z;
	float em = p.x * 32.0;
	int i = int(min(em, 31.0));
	float a = idades[i];
	float b = idades[i + 1];
	idade = a < 0.0 ? 0.0 : (b < 0.0 ? a * 0.5 : mix(a, b, em - float(i)));
	float ang = (p.x * 2.0 - 1.0) * medidas.y * sentido;
	float r = mix(chao > 0.5 ? 0.45 : dentro, 1.0, p.y) * medidas.x;
	float y = chao > 0.5 ? 0.05 : mix(medidas.w, medidas.z, p.y);
	VERTEX = vec3(sin(ang) * r, y, cos(ang) * r);
	if (cai > 0.5 && chao < 0.5) {  // uma fita que segue a ponta, de cima do ombro até ao chão à frente, sempre de face para a câmara
		vec3 aqui = queda(p.x);
		vec3 a_vista = (MODELVIEW_MATRIX * vec4(aqui, 1.0)).xyz;
		vec2 vai = (MODELVIEW_MATRIX * vec4(queda(p.x + 0.02) - aqui, 0.0)).xy;
		vec2 de_lado = normalize(vec2(-vai.y, vai.x) + vec2(0.0001));
		vec2 ombro = (MODELVIEW_MATRIX * vec4(0.0, 1.1, 0.0, 1.0)).xy - a_vista.xy;
		de_lado *= dot(de_lado, ombro) < 0.0 ? -1.0 : 1.0;
		vec2 passa = a_vista.xy + de_lado * (1.0 - p.y) * (1.0 - dentro) * medidas.x;
		VERTEX = (inverse(MODELVIEW_MATRIX) * vec4(passa, a_vista.z, 1.0)).xyz;
	}
	vec4 v = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	v.z += chao > 0.5 ? 0.13 : 0.0;
	POSITION = PROJECTION_MATRIX * v;
}

float nevoa(vec2 q) {
	return textureLod(marcas, q, 1.0).b;
}

float acaso(float n) {
	return fract(sin(n * 78.233 + semente * 37.7) * 43758.5453);
}

void fragment() {
	float metros = p.x * 2.0 * medidas.y * medidas.x;  // ao longo da beira
	vec3 luz = vec3(0.0);
	float tapa = 0.0;
	if (chao > 0.5) {
		if (no_chao < 0.0) discard;
		float pontas = smoothstep(0.0, 0.07, p.x) * smoothstep(1.0, 0.93, p.x);
		float n = nevoa(vec2(metros * 0.11, p.y * 0.55) + semente);
		float n2 = nevoa(vec2(metros * 0.45, p.y * 0.9) + semente * 3.0);
		float raspado = smoothstep(0.2, 0.9, p.y) * smoothstep(1.0, 0.9, p.y) * smoothstep(0.35, 0.8, n * 0.6 + n2 * 0.55);
		float sulco = smoothstep(0.045, 0.0, abs(p.y - 0.9 - (n2 - 0.5) * 0.02)) * smoothstep(0.15, 0.7, n);
		float fica = 1.0 - smoothstep(0.35, 1.0, no_chao);
		tapa = clamp(raspado * 0.95 + sulco * 0.8, 0.0, 0.9) * pontas * fica * forcas.w;
		luz = vec3(0.02, 0.016, 0.012) * tapa;
		float quente = sulco * max(0.0, 1.0 - no_chao * (brasa > 0.5 ? 2.2 : 7.0)) * pontas;
		luz += cor_risco.rgb * quente * (0.35 + 0.25 * brasa) * n2;
		// a pancada diz no chão até onde feriu: no ar não há beira que o diga
		float beira = smoothstep(0.93, 0.975, p.y) * smoothstep(1.0, 0.985, p.y) * clarao * cai * pontas * 0.6;
		luz += cor_fio.rgb * beira;
		tapa = max(tapa, beira * 0.7);
	} else {
		float passou = smoothstep(cabeca + 0.004, cabeca - 0.012, p.x);
		float a = clamp(idade, 0.0, 1.0);
		// a meia-lua: acaba em bico dos dois lados, e recolhe-se para a beira de fora enquanto envelhece
		float pontas = smoothstep(0.0, 0.3, p.x);
		float largura = pontas * smoothstep(0.0, 0.2, cabeca - p.x) * (1.0 - 0.75 * a * a);
		float n = nevoa(vec2(metros * 0.05 + semente, p.y * 0.8 + semente * 5.0));
		float n2 = nevoa(vec2(metros * 0.13 - semente * 2.0, p.y * 2.3));
		float fibra = n * 0.5 + n2 * 0.5;
		float q = (p.y - 1.0 + largura) / max(largura, 0.02);  // 0 na beira de dentro da meia-lua, 1 na de fora
		float corpo = smoothstep(0.0, 0.75, q + (fibra - 0.5) * 0.55);
		corpo *= smoothstep(a * 1.25 - 0.55, a * 1.25 + 0.05, fibra) * (1.0 - a * a * a) * smoothstep(1.0, 0.985, p.y) * passou * smoothstep(0.0, 0.1, largura);
		tapa = corpo * forcas.x;
		luz = cor_corpo.rgb * tapa * (0.7 + 0.9 * n2);
		luz += cor_risco.rgb * corpo * brasa * 0.5 * pow(fibra, 2.0) * (1.0 - a);
		// riscos: fios soltos em raios à sorte, que se apagam antes do corpo
		float faixa = p.y * 14.0;
		float k = floor(faixa);
		float meio = fract(faixa) - 0.5 + (acaso(k) - 0.5) * 0.5;
		float fino = smoothstep(max(0.17, 1.3 * fwidth(p.y * 14.0)), 0.0, abs(meio)) * step(0.3, acaso(k + 9.0));
		float tem = smoothstep(0.42, 0.66, nevoa(vec2(metros * 0.06 + acaso(k + 3.0) * 7.0, acaso(k + 5.0))));
		float risco = fino * tem * passou * pontas * smoothstep(0.2, 0.5, p.y) * smoothstep(0.0, 0.15, cabeca - p.x) * max(0.0, 1.0 - a * (1.3 + acaso(k + 1.0)));
		// o fio: só na beira de fora, mais grosso ao pé da lâmina
		float grosso = mix(0.06, 0.016, smoothstep(0.0, 0.6, a)) * mix(0.35, 1.0, smoothstep(0.0, 0.08, cabeca - p.x));
		float d = 0.985 - p.y;
		float vivo = 0.45 + 0.75 * smoothstep(0.3, 0.75, n);  // a luz da beira não é um anel: falha e engrossa
		grosso *= vivo * (1.0 + 1.6 * cai);  // a fita da pancada é estreita
		float fio = smoothstep(-0.012, 0.0, d) * smoothstep(grosso, 0.0, d) * passou * pow(max(0.0, 1.0 - a * 1.25), 1.3) * pontas;
		float halo = smoothstep(0.22, 0.0, d) * step(0.0, d) * passou * pow(max(0.0, 1.0 - a * 1.8), 2.0) * 0.16 * pontas;
		// no quadro do dano acende-se a beira toda, mesmo onde a lâmina ainda não chegou: é até ali que fere
		float toda = smoothstep(-0.012, 0.0, d) * smoothstep(0.1 * vivo, 0.0, d) * clarao * min(vivo + 0.25, 1.0) * smoothstep(0.0, 0.14, p.x) * smoothstep(1.0, 0.86, p.x);
		fio = max(fio, toda);
		luz += cor_risco.rgb * risco * forcas.z + cor_fio.rgb * fio * forcas.y + mix(cor_risco.rgb, cor_fio.rgb, 0.4) * (halo + clarao * 0.3 * smoothstep(0.45, 0.0, d) * step(0.0, d) * pontas);
		tapa = max(tapa, max(fio * 0.85 * forcas.y, risco * 0.5 * forcas.z));
	}
	// A mistura faz-se depois de a cor passar a sRGB: as contas de cima são nas cores da tela, e aqui desfaz-se a passagem.
	ALBEDO = pow(max(luz, vec3(0.0)), vec3(2.2));
	ALPHA = clamp(tapa, 0.0, 1.0);
}
