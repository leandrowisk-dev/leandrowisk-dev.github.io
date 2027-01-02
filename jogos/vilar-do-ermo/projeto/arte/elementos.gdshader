shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, blend_premul_alpha, fog_disabled;
// Todos os efeitos de luta num desenho só. INSTANCE_CUSTOM = (forma, fase, força, mais). As formas estão em `ElementosAVista`.
// Cada uma diz três coisas: a cor, quanto dela se soma (`soma`) e quanto tapa do que está atrás (`tapa`). Soma sem tapar = luz; as duas
// iguais = fumo ou gelo. As imagens são de `arte_efeitos.py`.
uniform sampler2D fogo : filter_linear_mipmap, repeat_enable;     // r = chama, g = fumo, b = rebentamento
uniform sampler2D marcas : filter_linear_mipmap, repeat_enable;   // r = corpo em chamas, g = geada, rachas, queimado, veios, b = névoa
varying flat vec4 qual;
varying flat vec2 mede;  // metade do lado e a altura, em metros: uma beira tem a mesma grossura em qualquer tamanho

bool deitada(float f) {
	return (f > 2.5 && f < 5.5) || (f > 10.5 && f < 11.5) || (f > 17.5 && f < 19.5) || (f > 22.5 && f < 24.5) || (f > 28.5 && f < 29.5);
}

bool fita(float f) {  // vai de um ponto a outro: o lugar e o rumo vêm feitos na matriz
	return (f > 13.5 && f < 14.5) || (f > 24.5 && f < 25.5) || f > 29.5;
}

void vertex() {
	qual = INSTANCE_CUSTOM;
	mede = vec2(length(MODEL_MATRIX[0].xyz) * 0.5, length(deitada(qual.x) ? MODEL_MATRIX[2].xyz : MODEL_MATRIX[1].xyz));
	if (fita(qual.x)) {
		MODELVIEW_MATRIX = VIEW_MATRIX * MODEL_MATRIX;
		MODELVIEW_MATRIX[3].z += qual.x < 15.0 ? 0.3 : -0.12;  // o rasto fica por trás do que o deixa
	} else if (deitada(qual.x)) {
		VERTEX = vec3(VERTEX.x, 0.0, VERTEX.y - 0.5);
		MODELVIEW_MATRIX = VIEW_MATRIX * MODEL_MATRIX;
		MODELVIEW_MATRIX[3].z += 0.12 + 0.03 * clamp(qual.x - 3.0, 0.0, 3.0) - (qual.x > 28.5 ? 0.06 : 0.0);
	} else {
		if ((qual.x > 9.5 && qual.x < 10.5) || (qual.x > 20.5 && qual.x < 21.5)) {  // riscos: tombados
			vec2 g = (VERTEX.xy - vec2(0.0, 0.5)) * vec2(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz));
			VERTEX.xy = vec2(cos(qual.y) * g.x - sin(qual.y) * g.y, sin(qual.y) * g.x + cos(qual.y) * g.y);
			MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
		} else {
			mat4 vira = mat4(INV_VIEW_MATRIX[0], vec4(0.0, 1.0, 0.0, 0.0), INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
			if ((qual.x > 15.5 && qual.x < 20.5) || (qual.x > 25.5 && qual.x < 26.5)) {  // redondas: viradas de frente para a câmara
				vira[1] = INV_VIEW_MATRIX[1];
			}
			vira[0] *= length(MODEL_MATRIX[0].xyz);
			vira[1] *= length(MODEL_MATRIX[1].xyz);
			MODELVIEW_MATRIX = VIEW_MATRIX * vira;
		}
		MODELVIEW_MATRIX[3].z += (qual.x > 21.5 && qual.x < 22.5) ? -0.3 : ((qual.x > 1.5 && qual.x < 2.5) ? 0.05 : 0.45);
	}
	if ((qual.x > 12.5 && qual.x < 13.5) || (qual.x > 15.5 && qual.x < 17.5) || (qual.x > 19.5 && qual.x < 20.5)) {
		// Fumo, rebentamento, névoa e clarão entram pelo chão adentro: a metade de baixo conta como mais perto, senão o chão corta-os a direito.
		vec4 vista = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
		vec4 onde = PROJECTION_MATRIX * vista;
		vista.z += 0.85 * length(MODEL_MATRIX[1].xyz) * max(0.0, 0.75 - VERTEX.y);
		vec4 perto = PROJECTION_MATRIX * vista;
		POSITION = vec4(onde.xy, perto.z / perto.w * onde.w, onde.w);
	} else {
		POSITION = PROJECTION_MATRIX * (MODELVIEW_MATRIX * vec4(VERTEX, 1.0));
	}
}

// Dois quadros vizinhos da folha, fundidos. `n` = colunas e linhas.
float quadro(sampler2D t, vec2 uv, float q, vec2 n, int canal, vec2 dx, vec2 dy) {
	uv = clamp(uv, vec2(0.012), vec2(0.988));
	float total = n.x * n.y;
	float a = mod(floor(q), total);
	float b = mod(a + 1.0, total);
	vec2 ua = (vec2(mod(a, n.x), floor(a / n.x)) + uv) / n;
	vec2 ub = (vec2(mod(b, n.x), floor(b / n.x)) + uv) / n;
	return mix(textureGrad(t, ua, dx / n, dy / n)[canal], textureGrad(t, ub, dx / n, dy / n)[canal], fract(q));
}

// As quatro marcas do chão: 0 geada, 1 rachas, 2 queimado, 3 veios.
float marca(vec2 uv, float qual_delas, vec2 dx, vec2 dy) {
	uv = clamp(uv, vec2(0.004), vec2(0.996));
	return textureGrad(marcas, (uv + vec2(mod(qual_delas, 2.0), floor(qual_delas / 2.0))) * 0.5, dx * 0.5, dy * 0.5).g;
}

float nevoa(vec2 p) {
	return textureLod(marcas, p, 1.0).b;
}

vec3 brasa(float t) {  // do vermelho fundo ao quase branco
	vec3 c = mix(vec3(0.42, 0.018, 0.0), vec3(1.0, 0.15, 0.008), smoothstep(0.1, 0.38, t));
	c = mix(c, vec3(1.0, 0.46, 0.06), smoothstep(0.36, 0.64, t));
	return mix(c, vec3(1.0, 0.82, 0.42), smoothstep(0.64, 0.95, t));
}

vec3 paleta(float w, float t) {  // 0 brasa, 1 frio, 2 alma, 3 osso, 4 terra, 5 aço
	if (w < 0.5) return brasa(t);
	if (w < 1.5) return mix(vec3(0.05, 0.22, 0.62), vec3(0.72, 0.92, 1.0), t);
	if (w < 2.5) return mix(vec3(0.0, 0.24, 0.17), vec3(0.45, 1.0, 0.74), t);
	if (w < 3.5) return mix(vec3(0.30, 0.22, 0.13), vec3(1.0, 0.90, 0.66), t);
	if (w < 4.5) return mix(vec3(0.055, 0.042, 0.032), vec3(0.24, 0.19, 0.14), t);
	if (w < 5.5) return mix(vec3(0.42, 0.39, 0.35), vec3(1.0, 0.97, 0.92), t);
	return mix(vec3(0.20, 0.07, 0.85), vec3(0.93, 0.88, 1.0), t);  // 6 raio
}

// O corpo escuro de cada matéria: tapa o chão claro, e a beira clara recorta-o no chão escuro.
vec3 escuro(float w) {
	if (w < 0.5) return vec3(0.020, 0.0045, 0.0018);
	if (w < 1.5) return vec3(0.0035, 0.013, 0.032);
	if (w < 2.5) return vec3(0.0015, 0.014, 0.0095);
	if (w < 3.5) return vec3(0.014, 0.0095, 0.0055);
	if (w < 5.5) return vec3(0.0095, 0.008, 0.0065);
	return vec3(0.0075, 0.0025, 0.030);
}

vec3 claro(float w) {
	return mix(paleta(w, 1.0), vec3(1.0), 0.3);
}

float acaso(float n) {
	return fract(sin(n * 12.9898) * 43758.5453);
}

// Linha quebrada, de -0,5 a 0,5: um bico por cada inteiro de `e`.
float quebra(float e, float s) {
	float k = floor(e);
	return mix(acaso(k + s), acaso(k + 1.0 + s), fract(e)) - 0.5;
}

float por_onde(float y, float s) {
	return (quebra(y * mede.y * 1.25, s) * 1.15 + quebra(y * mede.y * 4.0, s + 31.0) * 0.4) * smoothstep(0.0, 0.14, y) * smoothstep(1.0, 0.86, y);
}

float ate(vec2 q, vec2 a, vec2 b, float r) {  // distância a um bastão redondo de `a` a `b`
	vec2 d = b - a;
	return length(q - a - d * clamp(dot(q - a, d) / dot(d, d), 0.0, 1.0)) - r;
}

// O esqueleto que corre: distância aos ossos da frente, aos de trás, ao crânio e ao pano. Tudo em alturas dele.
vec4 esqueleto(vec2 q, float n2, vec2 testa, float salto) {
	float passo = TIME * 17.0 + qual.y * 5.0;
	vec2 anca = vec2(-0.13, 0.50 + salto);
	vec2 peito = vec2(0.07, 0.73 + salto);
	q += (vec2(n2, nevoa(q * 0.3 + qual.y)) - 0.5) * 0.035;  // gasto, e não recortado à tesoura
	float cranio = min(length((q - testa) * vec2(0.84, 1.06)) - 0.070, max(length((q - testa - vec2(0.040, -0.052)) * vec2(0.95, 0.9)) - 0.050, q.x - testa.x - 0.078));
	cranio = min(cranio, ate(q, testa + vec2(-0.005, -0.075), testa + vec2(0.070, -0.118), 0.016));  // o queixo, caído
	float osso = min(ate(q, anca, peito, 0.020), ate(q, peito, testa, 0.018));
	osso = min(osso, ate(q, anca - vec2(0.035, 0.0), anca + vec2(0.04, 0.02), 0.036));  // a bacia
	for (float i = 0.0; i < 4.0; i++) {  // as costelas, do espinhaço para a frente
		vec2 de = mix(anca, peito, 0.50 + 0.17 * i);
		vec2 meio = de + vec2(0.085, -0.03);
		osso = min(osso, min(ate(q, de, meio, 0.013), ate(q, meio, de + vec2(0.10, -0.085), 0.010)));
	}
	float atras = 9.0;  // a perna e o braço do outro lado, mais escuros
	for (float i = 0.0; i < 2.0; i++) {
		float c = passo + i * 3.1416;
		float coxa = 0.25 + 0.95 * sin(c);
		float canela = coxa - 0.25 - 1.25 * max(cos(c), 0.0);
		vec2 joelho = anca + 0.235 * vec2(sin(coxa), -cos(coxa));
		vec2 pe = joelho + 0.25 * vec2(sin(canela), -cos(canela));
		float m = min(ate(q, anca, joelho, 0.027), min(ate(q, joelho, pe, 0.021), ate(q, pe, pe + 0.075 * vec2(cos(canela * 0.6), sin(canela * 0.6)), 0.017)));
		m = min(m, length(q - joelho) - 0.034);
		vec2 mao = peito + vec2(0.27 + 0.11 * sin(c), -0.06 - 0.10 * sin(c));
		vec2 cotovelo = mix(peito, mao, 0.45) + vec2(-0.01, -0.085);
		m = min(m, min(ate(q, peito, cotovelo, 0.021), ate(q, cotovelo, mao, 0.017)));
		m = min(m, min(ate(q, mao, mao + vec2(0.06, 0.03), 0.010), ate(q, mao, mao + vec2(0.06, -0.025), 0.010)));
		if (i < 0.5) osso = min(osso, m); else atras = m;
	}
	// o pano roto que lhe fica para trás
	float rabo = clamp((0.05 - q.x) / 0.55, 0.0, 1.0);
	float pano = abs(q.y - 0.66 - salto + 0.14 * rabo - 0.05 * sin(rabo * 7.0 - TIME * 16.0 + qual.y) * rabo) - 0.10 * (1.0 - rabo) + 0.42 * (n2 - 0.25) * rabo;
	pano = max(max(pano, q.x - 0.05), -0.56 - q.x);
	return vec4(osso, atras, cranio, pano);
}

void fragment() {
	vec2 dx = dFdx(UV);
	vec2 dy = dFdy(UV);
	vec2 p = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y);
	vec2 v = UV * 2.0 - 1.0;
	float r = length(v);
	vec3 cor = vec3(1.0);
	float soma = 0.0;
	float tapa = 0.0;
	float f = qual.x;
	if (f < 0.5 || (f > 5.5 && f < 6.5) || (f > 14.5 && f < 15.5) || (f > 21.5 && f < 22.5)) {  // chama, coluna de chamas, corpo a arder: a mesma tinta, folhas diferentes; 22 = a que arde por trás dele
		float q = TIME * 22.0 + qual.y * 7.3;
		vec2 uv = vec2(fract(qual.y * 0.37) > 0.5 ? UV.x : 1.0 - UV.x, UV.y);
		float t = f > 14.5 && f < 15.5 ? quadro(marcas, uv, q, vec2(8.0, 4.0), 0, dx, dy) : quadro(fogo, uv, q, vec2(8.0, 4.0), 0, dx, dy);
		t *= 0.78 + 0.6 * nevoa(vec2(p.x * 0.16 + qual.y * 0.37, p.y * 0.2 + TIME * 0.34));  // manchas que sobem dentro do lume
		t -= (1.0 - qual.z) * (0.5 + 0.55 * p.y);  // apaga-se de cima para baixo e por buracos
		t -= smoothstep(0.2, 0.0, p.y) * (0.12 + 1.3 * abs(p.x));  // o pé é redondo, e não um corte
		t *= f > 14.5 && f < 15.5 ? 1.3 : 1.12;
		cor = brasa(t);
		soma = smoothstep(0.03, 0.42, t);
		tapa = soma * 0.55;
		if (f > 5.5 && f < 6.5 && qual.w > 1.5) {  // lume negro: corpo de treva que sobe e se rasga, e uma beira larga e mole que arde
			vec2 g = vec2(p.x * mede.x, p.y * mede.y) / clamp(mede.y * 0.3, 0.3, 1.1);  // a pequena tem o desenho da grande
			float sobe = TIME * 0.11;
			float n = nevoa(vec2(g.x * 0.030 + qual.y * 0.37, g.y * 0.020 - sobe));
			float n2 = nevoa(vec2(g.x * 0.070 + qual.y * 0.71 + n * 0.06, g.y * 0.032 - sobe * 1.7));
			float x = p.x + (n - 0.5) * 1.25 * smoothstep(0.1, 0.9, p.y) + (n2 - 0.5) * 0.75 * smoothstep(0.0, 0.6, p.y);
			float largo = 0.52 * pow(max(1.0 - p.y, 0.0), 0.65) + 0.04;
			float e = 1.0 - abs(x) / largo;
			e -= smoothstep(0.15, 0.95, p.y) * (0.15 + 1.9 * max(n2 - 0.34, 0.0) * 1.6);  // rasga-se em línguas
			e -= (1.0 - qual.z) * (0.5 + 1.3 * p.y + 1.1 * n2);
			e -= smoothstep(0.17, 0.0, p.y - 0.05 * sin(p.x * 5.0 + qual.y)) * (2.0 + 1.2 * abs(p.x));  // o pé desfaz-se, sem corte a direito
			float preto = smoothstep(0.08, 0.64, e);
			float arde = smoothstep(-1.0, 0.16, e);
			arde *= arde;
			float veia = smoothstep(0.52, 0.72, n2) * (1.0 - p.y) * 0.5;
			vec3 lume = brasa(0.06 + 0.66 * smoothstep(-0.6, 0.22, e) * (0.45 + 0.95 * n2));
			cor = mix(lume, vec3(0.010, 0.004, 0.004) + vec3(0.30, 0.03, 0.0) * veia, preto);
			soma = max(arde * (1.0 - preto), preto * 0.95) * smoothstep(1.0, 0.8, abs(p.x));
			tapa = max(arde * arde * 0.6, preto * 0.94) * smoothstep(1.0, 0.8, abs(p.x));
		}
	} else if (f < 1.5) {  // brilho frio na ponta da arma: um floco de luz
		float raio = max(0.0, 1.0 - r) * max(0.0, 1.0 - r);
		cor = paleta(1.0, 0.35 + raio);
		soma = raio * qual.z * (0.8 + 0.2 * sin(TIME * 5.0 + qual.y));
		tapa = soma * 0.25;
	} else if (f < 2.5) {  // vela
		float cera = smoothstep(0.2, 0.17, abs(p.x)) * step(p.y, 0.46 + 0.02 * sin(p.x * 19.0 + qual.y));
		vec2 uv = vec2(p.x * 0.72 + 0.5, 1.0 - (p.y - 0.41) / 0.62);
		float t = uv.y > 0.0 && uv.y < 1.0 && abs(p.x) < 0.68 ? quadro(fogo, uv, TIME * 18.0 + qual.y * 9.0, vec2(8.0, 4.0), 0, dx, dy) * 1.12 - (1.0 - qual.z) * 0.9 : 0.0;
		float chama = smoothstep(0.05, 0.3, t);
		float halo = pow(max(0.0, 1.0 - length((p - vec2(0.0, 0.62)) * vec2(1.0, 1.7))), 2.0) * 0.5 * qual.z;
		float redonda = sqrt(max(0.0, 1.0 - p.x * p.x / 0.04));
		vec3 da_cera = vec3(0.42, 0.36, 0.27) * (0.25 + 0.75 * redonda) * (0.75 + 0.25 * nevoa(p * 0.4 + qual.y)) + vec3(1.0, 0.42, 0.1) * qual.z * smoothstep(0.1, 0.46, p.y) * 0.75;
		cor = mix(mix(vec3(1.0, 0.33, 0.06), da_cera, cera), brasa(t), chama);
		soma = max(max(cera, chama), halo);
		tapa = max(cera, chama * 0.6);
	} else if (f < 3.5) {  // poça de luz no chão, com a beira que diz até onde fere
		float n = nevoa(v * 0.22 + vec2(TIME * 0.05, qual.y));
		float treme = 0.86 + 0.14 * sin(TIME * 11.0 + qual.y) * sin(TIME * 7.3);
		float luz = pow(max(0.0, 1.0 - r), 1.6) * treme;
		float beira = smoothstep(0.85, 0.965, r) * smoothstep(1.0, 0.975, r) * (0.55 + 0.6 * n);
		cor = mix(vec3(1.0, 0.28, 0.045), vec3(1.0, 0.55, 0.16), clamp(beira + luz * 0.6, 0.0, 1.0));
		soma = clamp((luz * 0.5 + beira * 0.8) * qual.z, 0.0, 0.95);
		tapa = beira * 0.3 * qual.z;
	} else if (f < 4.5) {  // chão queimado: z = calor que ainda tem, w = quanto se vê
		float preto = marca(UV, 2.0, dx, dy);
		float n = nevoa(v * 0.3 + vec2(0.0, TIME * 0.05));
		float veio = marca(fract(v * 0.62 + 0.5), 3.0, dx * 1.24, dy * 1.24) * smoothstep(0.96, 0.7, r);
		float aceso = veio * (0.35 + 0.9 * n) * qual.z + smoothstep(0.35, 0.12, preto) * smoothstep(0.02, 0.12, preto) * 0.75 * qual.z * n;
		cor = mix(vec3(0.012, 0.009, 0.008), brasa(aceso * 0.95), smoothstep(0.08, 0.35, aceso));
		tapa = smoothstep(0.0, 0.95, preto) * 0.74 * qual.w;
		soma = max(tapa, smoothstep(0.08, 0.35, aceso) * qual.w);
	} else if (f < 5.5) {  // a onda: beira de lume que corre (w = 1), ou cinza que se recolhe (w = 0)
		float ang = atan(v.y, v.x);
		float n = nevoa(vec2(ang * 0.477, r * 0.5 - TIME * 0.55) + qual.y);
		float n2 = nevoa(vec2(ang * 0.955 + 0.3, r * 1.1 - TIME * 0.9));
		float frente = smoothstep(0.5, 0.93, r) * smoothstep(1.0, 0.94, r + (n - 0.5) * 0.05);
		float t = frente * (0.12 + 1.5 * n * n2 + 0.3 * smoothstep(0.84, 0.94, r) * n);
		float cinza = smoothstep(0.35, 0.8, r) * smoothstep(1.0, 0.78, r) * smoothstep(0.25, 0.75, n * 0.6 + n2 * 0.4);
		cor = mix(vec3(0.34, 0.34, 0.37) * (0.55 + 0.8 * n), brasa(t), qual.w);
		soma = mix(cinza * 0.7, smoothstep(0.08, 0.5, t), qual.w) * qual.z;
		tapa = soma * mix(1.0, 0.5, qual.w);
	} else if (f < 7.5) {  // brasa que sobe; com w, pingo de cera
		float miolo = smoothstep(0.42, 0.1, r);
		float halo = pow(max(0.0, 1.0 - r), 2.2);
		cor = mix(mix(vec3(1.0, 0.16, 0.012), vec3(1.0, 0.72, 0.28), miolo), vec3(1.0, 0.9, 0.7), qual.w);
		soma = clamp(miolo + halo * 0.7, 0.0, 1.0) * qual.z;
		tapa = miolo * qual.z * (0.3 + 0.6 * qual.w);
	} else if (f < 9.5) {  // sangra: farpas e pó de osso que lhe caem. z = quantas
		for (int i = 0; i < 7; i++) {
			float s = fract(sin(float(i) * 12.99 + qual.y) * 437.5);
			float s2 = fract(s * 91.7);
			if (s2 > qual.z) continue;
			float t = fract(TIME * (0.8 + 0.5 * s) + s * 7.0);
			vec2 g = p - vec2((s - 0.5) * (0.8 + 0.9 * t), 0.74 - 0.7 * t * t);
			float vira = s * 9.0 + TIME * (4.0 + 5.0 * s2);
			g = vec2(cos(vira) * g.x - sin(vira) * g.y * 1.6, sin(vira) * g.x + cos(vira) * g.y * 1.6);
			float lasca = smoothstep(0.0, 0.25, 1.0 - (abs(g.x) * 3.4 + abs(g.y)) / 0.13) * smoothstep(1.0, 0.8, t);
			if (lasca > soma) {
				soma = lasca;
				cor = g.x > 0.0 ? vec3(0.95, 0.86, 0.64) : vec3(0.42, 0.33, 0.21);
			}
		}
		float po = nevoa(vec2(p.x * 0.3 + qual.y * 0.13, p.y * 0.22 + TIME * 0.22)) * max(0.0, 1.0 - abs(p.x) * 1.5) * smoothstep(0.9, 0.3, p.y) * smoothstep(0.0, 0.12, p.y);
		po = smoothstep(0.25, 0.75, po) * 0.5 * qual.z;
		cor = mix(vec3(0.62, 0.53, 0.38), cor, soma / max(soma + po * (1.0 - soma), 0.001));
		soma = soma + po * (1.0 - soma);
		tapa = soma;
	} else if (f < 10.5) {  // o corte que abre a ferida
		float meia = 0.09 * (1.0 - pow(abs(v.y), 1.6));
		float q = 1.0 - abs(v.x) / max(meia, 0.001);
		float halo = max(0.0, 1.0 - abs(v.x) * 5.0) * max(0.0, 1.0 - abs(v.y));
		cor = mix(vec3(0.9, 0.5, 0.22), vec3(1.0, 0.97, 0.88), smoothstep(0.0, 0.5, q));
		soma = max(smoothstep(0.0, 0.35, q), halo * halo * 0.5) * qual.z;
		tapa = smoothstep(0.0, 0.35, q) * qual.z * 0.7;
	} else if (f < 11.5) {  // o sopro no chão. y = até onde já foi, z = quanto se vê (menos de zero: de brasa), w = cosseno da meia abertura
		vec2 u = vec2(p.x, p.y * 2.0 - 1.0);  // a frente dele (+Z) é u.y para cima
		float ang = atan(u.x, u.y);
		float n = nevoa(vec2(ang * 0.55, r * 0.6 - TIME * 1.1));
		float n2 = nevoa(u * 0.35 + 0.4);
		float a = u.y / max(r, 0.001) + (n2 - 0.5) * 0.12 * step(-1.0, qual.w);
		float cabe = smoothstep(qual.w - 0.02, qual.w + 0.05, a) * smoothstep(1.0, 0.93, r + (n2 - 0.5) * 0.08) * smoothstep(0.03, 0.2, r);
		float chegou = smoothstep(qual.y + 0.02, qual.y - 0.07, r + (n - 0.5) * 0.12);
		float ramo = marca((UV - 0.5) * 0.86 + 0.5, 0.0, dx, dy) * (0.22 + 0.62 * n2);
		float frente = smoothstep(qual.y - 0.28, qual.y - 0.04, r) * step(qual.y, 0.995);
		float corre = smoothstep(0.45, 0.85, n) * (1.0 - smoothstep(0.93, 1.0, qual.y));
		if (qual.z < 0.0) {
			float t = max(marca(UV, 1.0, dx, dy) * 0.9, max(frente, corre) * (0.3 + 0.6 * n));
			cor = brasa(t);
			soma = cabe * chegou * smoothstep(0.1, 0.5, t) * -qual.z;
			tapa = soma * 0.4;
		} else {
			float pele = smoothstep(0.1, 0.75, n2 * 0.55 + ramo * 0.4 + 0.3 * nevoa(u * 1.3));  // a geada fina entre os ramos
			float luz = clamp(ramo * 1.1 + frente * 0.7 + corre * 0.5, 0.0, 1.0);
			cor = mix(vec3(0.10, 0.20, 0.36), vec3(0.74, 0.92, 1.0), clamp(luz + pele * 0.42, 0.0, 1.0));
			soma = cabe * chegou * clamp(pele * 0.6 + luz, 0.0, 0.95) * qual.z;
			tapa = soma * 0.85;
		}
	} else if (f < 13.5) {  // rolo de fumo. z = quanto resta dele, w = escuro
		float g = quadro(fogo, UV, clamp((1.0 - qual.z) * 46.0 + 6.0 + 3.0 * fract(qual.y), 0.0, 62.0), vec2(8.0, 8.0), 1, dx, dy);
		cor = mix(vec3(0.36, 0.36, 0.39), vec3(0.13, 0.112, 0.10), qual.w) * (0.45 + 1.1 * g);
		soma = smoothstep(0.0, 0.75, g) * smoothstep(0.0, 0.3, qual.z) * mix(0.72, 0.5, qual.w);
		tapa = soma;
	} else if (f < 14.5) {  // raio, de um ponto a outro: miolo branco, clarão da cor, e um vulto escuro em volta que o recorta no chão claro. y = semente, w = cor
		float meio = por_onde(p.y, qual.y);
		float d = abs(p.x - meio) * mede.x;
		float miolo = smoothstep(0.085, 0.035, d);
		float luz = smoothstep(0.26, 0.05, d);
		float gordo = min(0.6, mede.x * 0.55);
		float vulto = smoothstep(gordo, gordo * 0.15, d + gordo * 0.5 * (nevoa(vec2(p.x * 0.3 + qual.y, p.y * mede.y * 0.14)) - 0.5));
		vulto *= smoothstep(0.0, 0.3, p.y * mede.y) * smoothstep(0.0, 0.3, (1.0 - p.y) * mede.y) * smoothstep(1.0, 0.75, abs(p.x)) * qual.z * qual.z;
		for (float i = 0.0; i < 4.0; i++) {  // galhos
			float de = 0.08 + 0.2 * i + 0.12 * acaso(qual.y + i * 3.0);
			float anda = (p.y - de) * mede.y;
			float comprido = 0.55 + 0.7 * acaso(qual.y + i * 5.0);
			if (anda < 0.0 || anda > comprido) continue;
			float lado = acaso(qual.y + i * 9.0) > 0.5 ? 1.0 : -1.0;
			float g = abs((p.x - por_onde(de, qual.y)) * mede.x - lado * anda * 0.75 - 0.3 * quebra(anda * 5.0, qual.y + i) * min(anda * 4.0, 1.0));
			float fino = 1.0 - anda / comprido;
			miolo = max(miolo, smoothstep(0.05 * fino + 0.012, 0.01, g));
			luz = max(luz, smoothstep(0.15, 0.03, g) * fino * 0.8);
		}
		float ponta = smoothstep(0.0, 0.03, p.y) * smoothstep(1.0, 0.97, p.y);
		cor = mix(mix(escuro(qual.w), paleta(qual.w, 0.12), luz), vec3(1.0), miolo);
		soma = max(max(miolo, luz * 0.85), vulto * 0.62) * qual.z * ponta;
		tapa = max(max(miolo, luz * 0.6), vulto * 0.62) * qual.z * ponta;
	} else if (f < 16.5) {  // rebentamento. z = quanto resta, w = cor
		float q = (1.0 - qual.z) * 60.0;
		float t = quadro(fogo, fract(qual.y * 0.37) > 0.5 ? UV : vec2(1.0 - UV.x, UV.y), clamp(q, 0.0, 62.0), vec2(8.0, 8.0), 2, dx, dy);
		t *= 1.12 - 0.3 * (1.0 - qual.z);
		t *= 0.7 + 0.6 * nevoa(v * 0.17 + vec2(qual.y * 0.3, TIME * 0.2));
		cor = paleta(qual.w, t);
		soma = smoothstep(0.03, 0.42, t) * (qual.w > 2.5 ? 0.76 : 1.0);  // o pó deixa ver quem lá está
		tapa = soma * (qual.w > 2.5 ? 0.95 : 0.6);
		if (qual.w > 2.5) {  // de osso não há lume: é pó, claro onde o apanha a luz
			cor = mix(vec3(0.12, 0.104, 0.085), vec3(0.66, 0.58, 0.44), t * (0.6 + 0.8 * nevoa(v * 0.3 + qual.y)));
			soma *= 0.8 * smoothstep(0.0, 0.5, qual.z);
			tapa = soma;
		}
		cor = mix(cor, vec3(0.03, 0.026, 0.024), (1.0 - smoothstep(0.1, 0.34, t)) * step(qual.w, 0.5) * 0.85);  // o que arrefeceu é fumo
	} else if (f < 17.5) {  // névoa: um farrapo mole. w = cor
		float n = nevoa(v * 0.2 + vec2(qual.y * 0.31, qual.y * 0.17 - TIME * 0.12));
		float n2 = nevoa(v * 0.42 + vec2(qual.y * 0.53 + TIME * 0.1, qual.y * 0.71));
		float g = smoothstep(0.3, 1.05, (1.0 - r) * 1.25 + (n - 0.5) * 0.9 + (n2 - 0.5) * 0.4) * smoothstep(1.0, 0.8, r);
		cor = paleta(qual.w, 0.42 + 0.75 * g * n2);
		soma = g * qual.z;
		tapa = soma * 0.8;
	} else if (f < 18.5) {  // geada em volta de um ponto. z = quanto se vê, w = até onde já foi
		float n = nevoa(v * 0.3 + qual.y);
		float ramo = marca(UV, 0.0, dx, dy) * (0.22 + 0.62 * n);
		float cabe = smoothstep(qual.w, qual.w - 0.2, r + (n - 0.5) * 0.3);
		cor = mix(vec3(0.12, 0.23, 0.38), vec3(0.74, 0.92, 1.0), clamp(ramo * 1.1 + 0.45 * n * nevoa(v * 0.9), 0.0, 1.0));
		soma = cabe * clamp(0.6 * n + ramo * 1.1, 0.0, 0.95) * qual.z;
		tapa = soma * 0.85;
	} else if (f < 19.5) {  // rachas no chão, com lume lá dentro. z = calor, y = quanto se vê, w = cor
		float racha = marca(UV, 1.0, dx, dy);
		cor = mix(vec3(0.008), paleta(qual.w, 0.35 + 0.65 * racha), clamp(qual.z * 1.3, 0.0, 1.0));
		soma = smoothstep(0.05, 0.4, racha) * qual.y;
		tapa = soma * (1.0 - 0.6 * qual.z);
		float pancada = smoothstep(0.55, 0.0, r) * nevoa(v * 0.4) * (1.0 - qual.z) * 0.35 * qual.y;  // a terra mexida no meio
		soma = max(soma, pancada);
		tapa = max(tapa, pancada);
		// o lábio da racha apanha a luz: é ele que se lê no chão escuro
		float labio = clamp(marca(UV + vec2(0.006, 0.011) * (1.4 / max(mede.x, 0.7)), 1.0, dx, dy) - racha, 0.0, 1.0) * qual.y * 0.95;
		cor = mix(cor, mix(vec3(0.62, 0.54, 0.43), paleta(qual.w, 0.9), clamp(qual.z, 0.0, 1.0)), smoothstep(0.1, 0.5, labio));
		soma = max(soma, labio);
		tapa = max(tapa, labio * 0.9);
	} else if (f < 20.5) {  // clarão. w = cor
		float halo = pow(max(0.0, 1.0 - r), 2.4);
		float ang = atan(v.y, v.x);
		float raios = pow(abs(sin(ang * 3.0 + qual.y) * sin(ang * 5.0 + qual.y * 2.0)), 3.0) * pow(max(0.0, 1.0 - r), 1.3);
		cor = paleta(qual.w, clamp(0.45 + halo * 1.2, 0.0, 1.0));
		soma = clamp(halo * 1.3 + raios * 0.2, 0.0, 1.0) * qual.z;
		tapa = halo * halo * 0.5 * qual.z;
	} else if (f > 29.5) {  // fio de lume que se estica (fita): preso atrás, a cabeça acelera, depois larga. y = semente, z = caminho de 0 a 1, w = cor
		float cabeca = min(pow(qual.z * 1.3, 2.3), 1.0);
		float cauda = pow(max((qual.z - 0.42) / 0.58, 0.0), 1.9);
		float curva = (acaso(qual.y) > 0.5 ? 1.0 : -1.0) * (0.25 + 0.4 * acaso(qual.y + 3.0));
		float solta = 0.07 * sin(p.y * mede.y * 2.1 + qual.y - TIME * 13.0) + 0.035 * sin(p.y * mede.y * 5.3 + qual.y * 2.0 - TIME * 21.0);
		float meio = (curva * sin(p.y * 3.1416) + solta) * smoothstep(0.0, 0.15, p.y) * smoothstep(1.0, 0.85, p.y);
		float u = (p.y - cauda) / max(cabeca - cauda, 0.02);
		float ha = step(0.0, u) * step(u, 1.0);
		float n = 0.5 + 0.5 * sin(p.y * mede.y * 4.0 + qual.y * 3.0 - TIME * 26.0);
		float barriga = smoothstep(0.0, 0.7, u) * smoothstep(1.0, 0.7, u);  // acaba em ponta dos dois lados, e o curto é mais fino
		float grosso = (0.012 + 0.058 * barriga + 0.016 * n * u) * smoothstep(0.0, 0.08, u) * smoothstep(1.0, 0.86, u) * clamp((cabeca - cauda) * mede.y * 0.9, 0.35, 1.0) + 0.001;
		float d = abs(p.x - meio) * mede.x;
		float miolo = smoothstep(grosso, grosso * 0.25, d) * ha;
		float halo = smoothstep(grosso * 3.0 + 0.035, 0.0, d) * ha * smoothstep(1.0, 0.9, u);
		cor = mix(mix(escuro(qual.w), paleta(qual.w, 0.3), halo), mix(paleta(qual.w, 0.55), claro(qual.w), smoothstep(0.35, 1.0, u)), miolo);
		soma = max(miolo, halo * 0.8);
		tapa = max(miolo * 0.9, halo * 0.5);
	} else if (f > 28.5) {  // poço: o chão que se abre e roda para dentro. y = volta, z = quanto se vê, w = cor
		float ang = atan(v.y, v.x);
		float fundo = log(max(r, 0.02));
		float n = nevoa(vec2(ang * 0.477 + fundo * 0.55 + qual.y, fundo * 0.3 + qual.y * 0.6));
		float n2 = nevoa(vec2(ang * 0.955 + fundo * 1.1 + qual.y * 2.0, fundo * 0.5 + qual.y));
		float boca = 0.5 + 0.022 * sin(ang * 3.0 + qual.y * 6.0) + 0.014 * sin(ang * 7.0 - qual.y * 9.0);
		float buraco = smoothstep(boca, boca - 0.07, r);
		float bracos = smoothstep(0.42, 0.7, n * 0.55 + n2 * 0.5) * smoothstep(1.0, 0.55, r) ;
		float beira = smoothstep(0.075 / mede.x, 0.0, abs(r - boca)) * smoothstep(0.25, 0.65, n);
		float roda = ang * 3.0 + fundo * 5.0 + qual.y * 9.0;
		float fios = smoothstep(0.93, 1.0, sin(roda * 2.0 + 3.0 * n)) * smoothstep(0.98, 0.62, r) * smoothstep(boca - 0.3, boca, r) * n * 1.3;
		float la_dentro = smoothstep(0.55, 0.75, n2) * buraco * smoothstep(0.1, 0.45, r);
		float luz = clamp(beira + fios * 0.55 + la_dentro * 0.25, 0.0, 1.0);
		cor = mix(escuro(qual.w) * 0.5, mix(paleta(qual.w, 0.35), claro(qual.w), beira), luz);
		tapa = max(max(buraco * 0.96, bracos * 0.72), luz * 0.8) * qual.z;
		soma = tapa;
	} else if (f > 27.5) {  // esqueleto que corre, dobrado para a frente. y = semente (menos de zero: para a esquerda), z = quanto se vê, w = cor
		vec2 q = vec2(p.x * sign(qual.y) * mede.x / mede.y + 0.05, p.y);  // em alturas dele: as medidas não esticam com a folha
		float n2 = nevoa(vec2(q.x * 0.16 + qual.y * 2.0 - TIME * 0.5, q.y * 0.2 - qual.y));
		float salto = 0.025 * abs(sin(TIME * 17.0 + qual.y * 5.0));
		vec2 testa = vec2(0.235, 0.855 + salto);
		vec4 e = esqueleto(q, n2, testa, salto);
		vec4 e2 = esqueleto(q + vec2(-0.006, 0.010), n2, testa, salto);
		float osso = e.x;
		float atras = e.y;
		float cranio = e.z;
		float d = min(min(osso, atras), min(cranio, e.w));
		float para_a_luz = (min(min(e2.x, e2.y), min(e2.z, e2.w)) - d) / 0.0117;
		vec3 fria = mix(vec3(0.50, 0.74, 1.0), claro(qual.w), 0.35);
		float de_cima = clamp(0.50 + 0.62 * para_a_luz, 0.12, 1.0);  // a luz fria vem de cima e de trás: só um lado de cada osso a apanha
		float corpo = smoothstep(0.026, 0.002, d);
		cor = mix(vec3(0.07, 0.10, 0.15), fria * 0.34, smoothstep(0.25, 0.7, n2) * 0.8);  // o pano e a sombra: azul fundo, não preto
		float e_osso = smoothstep(0.004, -0.008, min(osso, cranio));
		cor = mix(cor, vec3(0.09, 0.12, 0.17) + fria * 0.26 * de_cima, smoothstep(0.004, -0.008, atras));
		cor = mix(cor, mix(vec3(0.16, 0.19, 0.24), vec3(0.88, 0.94, 0.94), de_cima) * (0.72 + 0.6 * n2), e_osso);
		float beira = smoothstep(0.018, 0.006, d) * smoothstep(-0.018, -0.002, d);  // o contorno de luz, só do lado de onde ela vem
		cor = mix(cor, fria, beira * smoothstep(0.35, 0.85, de_cima) * 0.9);
		float olho = smoothstep(0.036, 0.020, length((q - testa - vec2(0.036, -0.016)) * vec2(1.0, 0.85)));
		float boca = smoothstep(0.012, 0.003, ate(q, testa + vec2(0.005, -0.083), testa + vec2(0.085, -0.098), 0.004));
		cor = mix(cor, vec3(0.008, 0.010, 0.016), max(olho, boca));
		cor += paleta(qual.w, 0.5) * 0.35 * smoothstep(0.026, 0.0, length(q - testa - vec2(0.040, -0.016)));  // a centelha lá no fundo
		float halo = exp(-max(d, 0.0) * 24.0) * 0.30 * de_cima * smoothstep(1.0, 0.85, abs(p.x)) * smoothstep(1.0, 0.95, p.y);
		float some = 0.45 + 0.55 * smoothstep(0.0, 0.16, q.y);  // os pés perdem-se no pó
		tapa = corpo * 0.95 * some;
		soma = tapa + halo * (1.0 - tapa);
		cor = mix(fria, cor, corpo);
		tapa = (tapa + halo * 0.35 * (1.0 - tapa)) * qual.z;
		soma *= qual.z;
	} else if (f > 25.5) {  // caveira: osso claro com um contorno escuro, e a alma a fugir-lhe por baixo. y = para que lado olha, z = quanto se vê, w = cor
		vec2 q = vec2(v.x, -v.y);
		q += (vec2(nevoa(q * 0.22 + qual.y * 0.3), nevoa(q.yx * 0.22 - qual.y * 0.2)) - 0.5) * (0.10 + 0.5 * (1.0 - qual.z));  // é fumo que tomou a forma, e desfaz-se
		float vira = 0.09 * sin(qual.y * 2.0);
		float cranio = length((q - vec2(0.0, 0.24)) * vec2(1.0, 1.04)) - 0.47;
		vec2 b = abs(q - vec2(vira * 0.6, -0.27)) - vec2(0.15 - 0.10 * (q.y + 0.27), 0.20);
		float queixo = length(max(b, 0.0)) + min(max(b.x, b.y), 0.0) - 0.06;
		float h = clamp(0.5 + 0.5 * (queixo - cranio) / 0.14, 0.0, 1.0);
		float fora = mix(queixo, cranio, h) - 0.14 * h * (1.0 - h);  // as maçãs do rosto ligam um ao outro
		vec2 c = q - vec2(vira, 0.0);
		vec2 o = vec2(abs(c.x) - 0.20, c.y - 0.10 + 0.35 * (abs(c.x) - 0.2));
		float olho = smoothstep(0.05, -0.06, length(o * vec2(1.0, 1.1)) - 0.14);
		float nariz = smoothstep(0.03, -0.03, max(abs(c.x) * 1.7 + c.y + 0.02, -c.y - 0.24));
		float boca = smoothstep(0.03, 0.0, abs(c.y + 0.345 - 0.25 * c.x * c.x)) * smoothstep(0.2, 0.14, abs(c.x));
		float dentes = smoothstep(0.75, 1.0, abs(sin(c.x * 24.0))) * smoothstep(0.1, 0.0, abs(c.y + 0.345)) * smoothstep(0.2, 0.14, abs(c.x)) * 0.6;
		float osso = smoothstep(0.03, -0.03, fora);
		float cavo = clamp(olho + nariz + boca + dentes, 0.0, 1.0);
		// luz de cima e da esquerda sobre uma cabeça redonda
		vec2 n = (q - vec2(0.0, 0.1)) / vec2(0.5, 0.66);
		float fundo = sqrt(max(0.0, 1.0 - dot(n, n)));
		float luz = clamp(dot(normalize(vec3(n, fundo + 0.25)), normalize(vec3(-0.5, 0.65, 0.55))), 0.0, 1.0);
		luz *= 0.75 + 0.5 * nevoa(q * 0.5 + qual.y);
		luz = luz * (1.0 - 0.9 * cavo) + 0.5 * smoothstep(0.05, 0.0, abs(length(o) - 0.17)) * step(0.0, o.y) * (1.0 - cavo);
		float rabo = nevoa(vec2(q.x * 0.3 + qual.y, q.y * 0.22 - TIME * 0.5)) * smoothstep(0.62, 0.05, abs(q.x)) * smoothstep(-1.0, -0.55, q.y) * smoothstep(0.1, -0.35, q.y);
		float vulto = max(smoothstep(0.22, 0.0, fora) * 0.8, smoothstep(0.25, 0.6, rabo) * 0.7);
		cor = mix(escuro(qual.w), mix(paleta(qual.w, 0.05), claro(qual.w), smoothstep(0.2, 0.95, luz)), osso * smoothstep(0.05, 0.5, luz));
		tapa = max(osso * 0.95, vulto) * smoothstep(0.0, 0.5, qual.z + (nevoa(q * 0.35 + qual.y) - 0.5) * (1.0 - qual.z));
		soma = tapa;
	} else if (f > 24.5) {  // rasto do que voa (fita): corpo escuro, espinha clara, tudo a afinar para trás. y = semente, z = quanto se vê, w = cor
		float n = nevoa(vec2(p.x * 0.12 + qual.y, p.y * mede.y * 0.05 - TIME * 0.9));
		float atras = 1.0 - p.y;
		float meio = 0.16 * sin(atras * mede.y * 2.6 + qual.y - TIME * 9.0) * atras;
		float largo = (0.9 * pow(max(p.y, 0.0), 1.3) + 0.06) * smoothstep(1.02, 0.72, p.y);
		float q = abs(p.x - meio) / max(largo, 0.02);
		float corpo = smoothstep(1.0, 0.5, q + (n - 0.5) * 0.9) * smoothstep(0.0, 0.3, p.y);
		float fino = mix(0.03, 0.085, p.y) * smoothstep(1.0, 0.8, p.y);  // acaba em bico dos dois lados
		float espinha = smoothstep(fino, fino * 0.3, abs(p.x - meio) * mede.x + 0.004) * smoothstep(0.05, 0.7, p.y);
		float lado = smoothstep(0.05, 0.012, abs(abs(p.x - meio) - largo * 0.72) * mede.x) * smoothstep(0.3, 0.9, p.y) * smoothstep(0.25, 0.7, n) * 0.8;
		float luz = clamp(max(espinha, lado) + 0.35 * smoothstep(0.3, 0.0, abs(p.x - meio) * mede.x) * p.y, 0.0, 1.0);
		cor = mix(escuro(qual.w), mix(paleta(qual.w, 0.4), claro(qual.w), espinha), luz);
		tapa = max(corpo * 0.85, max(espinha, lado)) * qual.z;
		soma = max(corpo * 0.85, luz) * qual.z;
	} else if (f > 23.5) {  // sulco: a cicatriz que uma coisa deixou ao passar. y = semente, z = quanto se vê (acima de 1, ainda quente), w = cor
		float metros = p.y * mede.y;
		float n = nevoa(vec2(metros * 0.13 + qual.y, qual.y * 0.7));
		float n2 = nevoa(vec2(metros * 0.42 + qual.y, p.x * 0.3 + qual.y));
		float meio = (n - 0.5) * 0.9 + 0.25 * quebra(metros * 3.0, qual.y);
		float grosso = (0.16 + 0.42 * n2) * smoothstep(0.0, 0.12, p.y) * smoothstep(1.0, 0.82, p.y);
		float d = p.x - meio;
		float risca = smoothstep(grosso, grosso * 0.45, abs(d));
		float labio = smoothstep(0.16, 0.0, abs(d - grosso * 0.95)) * step(0.05, grosso) * (0.4 + 0.8 * n2);
		float quente = clamp(qual.z - 1.0, 0.0, 1.0) * smoothstep(grosso * 0.6, 0.0, abs(d));
		float ve = min(qual.z, 1.0);
		cor = mix(mix(vec3(0.008, 0.0065, 0.005), vec3(0.55, 0.48, 0.38), labio * (1.0 - risca * 0.5)), claro(qual.w), quente);
		tapa = max(max(risca * 0.85, labio * 0.55), quente) * ve;
		soma = tapa;
	} else if (f > 22.5) {  // anel: a força que corre no chão. Corpo escuro esfiapado por dentro, fio claro na frente. y = semente, z = quanto se vê, w = cor
		float ang = atan(v.y, v.x);
		float metros = r * mede.x;
		float voltas = mede.x < 1.6 ? 0.15915 : (mede.x < 3.5 ? 0.31831 : 0.47746);
		float n = nevoa(vec2(ang * voltas + qual.y, metros * 0.05 + qual.y));
		float n2 = nevoa(vec2(ang * voltas * 2.0 + qual.y * 2.0, metros * 0.24 + qual.y - TIME * 0.3));
		float frente = 1.0 - (0.14 + 0.055 * sin(ang * 5.0 + qual.y) + 0.035 * sin(ang * 12.0 + qual.y * 3.0) + 0.02 * sin(ang * 23.0 - qual.y)) / max(mede.x, 0.6);
		float fundo = clamp(1.25 / mede.x, 0.2, 0.62) * (0.55 + 0.8 * n);  // mais ou menos um metro de largo, por maior que seja a roda
		float q = (r - frente + fundo) / fundo;  // 0 por dentro, 1 na frente
		float corpo = smoothstep(0.0, 0.9, q + (n2 - 0.5) * 1.1) * smoothstep(1.02, 0.97, q);
		corpo *= smoothstep(0.0, 0.5, qual.z + (n2 - 0.5) * (1.0 - qual.z) * 1.6);
		float d = (r - frente) * mede.x;
		float vivo = smoothstep(0.22, 0.62, n2 * 0.6 + n * 0.4);
		float fio = smoothstep(0.02 + 0.075 * vivo, 0.01, abs(d)) * (0.35 + 0.65 * vivo);
		float brilho = smoothstep(-0.55, 0.0, d) * step(d, 0.0) * vivo * 0.4;
		float luz = clamp((fio + brilho) * min(qual.z * 1.3, 1.0), 0.0, 1.0);
		cor = mix(escuro(qual.w), mix(paleta(qual.w, 0.4), claro(qual.w), fio), luz);
		tapa = max(corpo * 0.78, fio * 0.9) * min(qual.z * 1.6, 1.0);
		soma = max(corpo * 0.78, luz) * min(qual.z * 1.6, 1.0);
	} else {  // risca: faísca comprida ao longo do que corre. w = cor
		float q = 1.0 - abs(v.x) / max(1.0 - pow(abs(v.y), 1.5), 0.001);
		float cabeca = smoothstep(1.0, -0.6, v.y);
		cor = paleta(qual.w, clamp(q * 0.8 + cabeca * 0.3, 0.0, 1.0));
		soma = clamp(q * 1.7, 0.0, 1.0) * qual.z * cabeca;
		tapa = soma * (qual.w > 2.5 ? 0.9 : (qual.w < 0.5 ? 0.5 : 0.75));  // no chão claro a luz só somada não se vê
	}
	// No modo Compatibility a mistura faz-se depois de a cor passar a sRGB, e `PREMUL_ALPHA_FACTOR` não compila na 4.7.2: a parte que se
	// soma entra aqui já elevada, que dá o mesmo.
	ALBEDO = cor * pow(clamp(soma, 0.0, 1.0), 2.3);
	ALPHA = clamp(tapa, 0.0, 1.0);
}
