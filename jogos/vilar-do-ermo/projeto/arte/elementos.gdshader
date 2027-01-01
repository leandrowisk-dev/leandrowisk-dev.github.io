shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, blend_premul_alpha, fog_disabled;
// Todos os efeitos de luta num desenho só. INSTANCE_CUSTOM = (forma, fase, força, mais). As formas estão em `ElementosAVista`.
// Cada uma diz três coisas: a cor, quanto dela se soma (`soma`) e quanto tapa do que está atrás (`tapa`). Soma sem tapar = luz; as duas
// iguais = fumo ou gelo. As imagens são de `arte_efeitos.py`.
uniform sampler2D fogo : filter_linear_mipmap, repeat_enable;     // r = chama, g = fumo, b = rebentamento
uniform sampler2D marcas : filter_linear_mipmap, repeat_enable;   // r = corpo em chamas, g = geada, rachas, queimado, veios, b = névoa
varying flat vec4 qual;

bool deitada(float f) {
	return (f > 2.5 && f < 5.5) || (f > 10.5 && f < 11.5) || (f > 13.5 && f < 14.5) || (f > 17.5 && f < 19.5);
}

void vertex() {
	qual = INSTANCE_CUSTOM;
	if (deitada(qual.x)) {
		VERTEX = vec3(VERTEX.x, 0.0, VERTEX.y - 0.5);
		MODELVIEW_MATRIX = VIEW_MATRIX * MODEL_MATRIX;
		MODELVIEW_MATRIX[3].z += 0.12 + 0.03 * clamp(qual.x - 3.0, 0.0, 3.0);
	} else {
		if ((qual.x > 9.5 && qual.x < 10.5) || (qual.x > 20.5 && qual.x < 21.5)) {  // riscos: tombados
			vec2 g = (VERTEX.xy - vec2(0.0, 0.5)) * vec2(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz));
			VERTEX.xy = vec2(cos(qual.y) * g.x - sin(qual.y) * g.y, sin(qual.y) * g.x + cos(qual.y) * g.y);
			MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
		} else {
			mat4 vira = mat4(INV_VIEW_MATRIX[0], vec4(0.0, 1.0, 0.0, 0.0), INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
			if (qual.x > 15.5 && qual.x < 20.5) {  // redondas: viradas de frente para a câmara
				vira[1] = INV_VIEW_MATRIX[1];
			}
			vira[0] *= length(MODEL_MATRIX[0].xyz);
			vira[1] *= length(MODEL_MATRIX[1].xyz);
			MODELVIEW_MATRIX = VIEW_MATRIX * vira;
		}
		MODELVIEW_MATRIX[3].z += qual.x > 21.5 ? -0.3 : ((qual.x > 1.5 && qual.x < 2.5) ? 0.05 : 0.45);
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
	return mix(vec3(0.42, 0.39, 0.35), vec3(1.0, 0.97, 0.92), t);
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
	if (f < 0.5 || (f > 5.5 && f < 6.5) || (f > 14.5 && f < 15.5) || f > 21.5) {  // chama, coluna de chamas, corpo a arder: a mesma tinta, folhas diferentes; 22 = a que arde por trás dele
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
	} else if (f < 14.5) {  // o raio da Corrente: uma linha quebrada, com farpas. y = semente, w = comprido (m)
		float em = p.y * qual.w * 2.2;
		float passo = floor(em);
		float x0 = (fract(sin(passo * 12.99 + qual.y) * 437.5) - 0.5) * 0.9;
		float x1 = (fract(sin((passo + 1.0) * 12.99 + qual.y) * 437.5) - 0.5) * 0.9;
		float pontas = smoothstep(0.0, 0.12, p.y) * (1.0 - smoothstep(0.88, 1.0, p.y));
		float t = fract(em);
		float fio = abs(p.x - mix(x0, x1, t) * pontas);
		float farpa = abs(p.x - x0 * pontas - (x0 > 0.0 ? 1.0 : -1.0) * t * 0.55) + step(0.75, t) * 9.0 + step(abs(x0), 0.18) * 9.0;
		float miolo = max(smoothstep(0.17, 0.07, fio), smoothstep(0.10, 0.04, farpa) * 0.8);
		float halo = pow(max(0.0, 1.0 - fio * 1.9), 3.0);
		cor = mix(vec3(0.20, 0.07, 0.85), vec3(0.95, 0.9, 1.0), miolo);
		soma = clamp(miolo + halo * 0.7, 0.0, 1.0) * qual.z;
		tapa = miolo * 0.6 * qual.z;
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
	} else if (f < 20.5) {  // clarão. w = cor
		float halo = pow(max(0.0, 1.0 - r), 2.4);
		float ang = atan(v.y, v.x);
		float raios = pow(abs(sin(ang * 3.0 + qual.y) * sin(ang * 5.0 + qual.y * 2.0)), 3.0) * pow(max(0.0, 1.0 - r), 1.3);
		cor = paleta(qual.w, clamp(0.45 + halo * 1.2, 0.0, 1.0));
		soma = clamp(halo * 1.3 + raios * 0.2, 0.0, 1.0) * qual.z;
		tapa = halo * halo * 0.5 * qual.z;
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
