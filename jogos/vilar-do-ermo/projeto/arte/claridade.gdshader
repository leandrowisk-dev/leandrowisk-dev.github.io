shader_type spatial;
render_mode unshaded, blend_premul_alpha, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// Os sinais do mundo num sombreador só: porta que se abre, risco na pedra, feixe, onda de pó, veio de brasa, chama e cova.
// Quem faz as malhas é `Claridade`. UV2 = (forma, mais). `mais` é o raio, a altura ou o número da casa, conforme a forma.
// Nenhuma imagem nova: o grão vem de `misturas`, que o chão já tem na placa.
uniform sampler2D misturas : filter_linear_mipmap, repeat_enable;
uniform sampler2D baixas : filter_nearest, repeat_disable;  // a casa cortada pela câmera leva a luz da porta com ela
uniform float altura_baixa = 0.6;
uniform float abre = 1.0;   // quanto a porta está aberta
uniform vec4 tinta = vec4(1.0);
uniform float corpo = 0.0;  // 0 = só luz; 1 = tapa o chão, para se ler ao sol
varying flat float forma;
varying flat float mais;
varying vec3 onde;
varying vec4 cor;
varying vec2 p;

const float RISCO = 0.0;
const float FEIXE = 1.0;
const float PORTA = 2.0;
const float SOALHO = 3.0;
const float OMBREIRA = 4.0;
const float FRESTA = 5.0;
const float RENTE = 6.0;
const float ONDA = 7.0;
const float CHAMA = 8.0;
const float CLARAO = 9.0;
const float VEIO = 10.0;
const float COVA = 11.0;

float treme(float s) {
	return 0.9 + 0.1 * sin(TIME * 9.0 + s * 40.0) * sin(TIME * 5.3 + s * 17.0);
}

void vertex() {
	forma = floor(UV2.x + 0.5);
	mais = UV2.y;
	cor = COLOR * tinta;
	p = UV;
	float escala = length(MODEL_MATRIX[0].xyz);
	if ((forma == RISCO || forma == ONDA) && mais <= 0.0) {  // malha de raio 1, esticada pelo nó
		p *= escala;
		mais = escala * 0.97;
	}
	if (forma == PORTA || forma == OMBREIRA || forma == FRESTA) {
		int q = int(mais + 0.5);
		float cortada = q > 0 ? texelFetch(baixas, ivec2(q % 64, q / 64), 0).r : 0.0;
		if (VERTEX.y > altura_baixa) VERTEX.y = mix(VERTEX.y, altura_baixa, cortada);
		cor.a *= 1.0 - smoothstep(0.1, 0.7, cortada);
	}
	onde = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 v = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	// o que é do chão chega-se um palmo à câmera: passa por cima de seixo, laje e erva baixa, e não de gente
	bool chao = forma == RISCO || forma == SOALHO || forma == RENTE || forma == ONDA;
	POSITION = PROJECTION_MATRIX * vec4(v * (1.0 - (chao ? 0.2 : 0.0) / length(v)), 1.0);
}

void fragment() {
	vec3 c = cor.rgb;
	float luz = 0.0;             // quanto soma
	float a = 0.0;               // quanto tapa
	vec3 fundo = vec3(0.0);      // a cor do que tapa
	vec3 larga = texture(misturas, onde.xz * 0.11).rgb;
	vec3 miuda = texture(misturas, onde.xz * 0.47).rgb;

	if (forma == RISCO) {
		// dois traços abertos à mão na pedra, com brasa no fundo que falha aqui e ali
		float r = length(p);
		float d = r - mais * 0.95 + (larga.b - 0.5) * 0.07;
		float vivo = smoothstep(0.3, 0.56, miuda.g);
		float fora = smoothstep(0.07, 0.03, abs(d));
		float dentro = smoothstep(0.045, 0.012, abs(d + 0.2)) * step(0.55, mais);
		float traco = max(fora, 0.6 * dentro * smoothstep(0.34, 0.5, larga.g));
		float bafo = exp(-abs(d) * 4.2) * smoothstep(0.42, 0.1, d);
		luz = traco * (0.3 + 0.6 * vivo) + bafo * (0.16 + 0.3 * miuda.r);
		luz += 0.1 * smoothstep(0.0, -0.4, d) * smoothstep(0.35, 0.75, miuda.b);
		luz *= cor.a * (0.86 + 0.14 * sin(TIME * 3.4 + larga.r * 9.0));
		a = cor.a * max(0.72 * smoothstep(0.17, 0.06, abs(d)), corpo * traco);
		fundo = c * corpo * 0.8;
		c = mix(pow(c, vec3(1.7)), c, traco * vivo);  // a brasa é mais funda do que a luz dela
	} else if (forma == FEIXE) {
		// luz em pó: fios que descem e grãos que sobem
		float y = p.y / mais;
		float lado = 1.0 - p.x * p.x;
		float fio = texture(misturas, vec2(p.x * 0.21 + mais * 0.37, p.y * 0.018 + TIME * 0.012)).g;
		luz = lado * lado * smoothstep(0.08, 0.8, p.y) * pow(1.0 - y, 1.5) * (0.12 + 0.75 * smoothstep(0.25, 0.8, fio));
		vec2 g = vec2(p.x * 3.0, p.y * 1.6 - TIME * 0.35);
		vec2 casa = floor(g);
		float sorte = fract(sin(dot(casa, vec2(12.99, 78.23))) * 437.5);
		vec2 grao = fract(g) - 0.25 - 0.5 * vec2(sorte, fract(sorte * 7.7));
		luz += step(0.6, sorte) * smoothstep(0.09, 0.02, length(grao * vec2(0.55, 1.0))) * lado * (1.0 - y) * smoothstep(0.1, 0.8, p.y);
		luz *= cor.a;
	} else if (forma == PORTA) {
		// p.x de -1 a 1, p.y de 0 a 1: a casa por dentro, com a lareira ao fundo, e a folha da porta encostada ao gonzo
		float s = fract(mais * 0.37);
		vec2 f = p - vec2(mix(0.05, 0.6, s), 0.24);
		float arde = treme(s);
		float lume = exp(-dot(f * vec2(1.0, 2.1), f * vec2(1.0, 2.1)) * 3.4) * arde;
		float lingua = texture(misturas, vec2(p.x * 0.35 + s, p.y * 0.4 - TIME * 0.35)).g;
		float chama = smoothstep(0.24, 0.06, length(f * vec2(1.0, 0.9 + 0.9 * lingua) + vec2(0.0, 0.03)));
		vec3 dentro = mix(vec3(0.19, 0.075, 0.024), vec3(0.05, 0.018, 0.008), smoothstep(0.15, 1.0, p.y));
		dentro += vec3(1.0, 0.5, 0.17) * lume * 1.05 + vec3(0.9, 0.72, 0.4) * chama;
		float soalho = step(p.y, 0.17);
		float tabua = smoothstep(0.03, 0.09, abs(fract(p.x * (2.2 + 4.0 * p.y) + 0.3) - 0.5));
		dentro *= mix(1.0, 0.62 * mix(0.5, 1.0, tabua), soalho);
		dentro *= 1.0 - 0.75 * smoothstep(0.88, 0.9, p.y);      // a trave do tecto
		dentro *= 1.0 - 0.6 * smoothstep(0.8, 0.98, abs(p.x));  // a grossura da parede
		float ate = -1.0 + 2.0 * mix(1.0, 0.17, abre);
		float ripa = smoothstep(0.02, 0.08, abs(fract((p.x + 1.0) / max(ate + 1.0, 0.01) * 4.0) - 0.5));
		vec3 folha = vec3(0.075, 0.045, 0.028) * mix(0.35, 1.0, ripa) * (0.7 + 0.6 * lingua) + vec3(0.8, 0.42, 0.15) * smoothstep(0.09, 0.0, ate - p.x) * (0.3 + 0.7 * lume);
		fundo = p.x < ate ? folha : dentro * (0.35 + 0.65 * abre);
		a = cor.a * smoothstep(0.0, 0.14, abre);
	} else if (forma == SOALHO) {
		// metros: p.x para os lados, p.y a partir da porta. Alarga, desfaz a beira e morre
		float larg = 0.4 + 0.4 * p.y;
		float beira = 0.07 + 0.3 * p.y;
		float lado = smoothstep(larg + beira, larg - beira, abs(p.x));
		luz = lado * smoothstep(3.3, 0.9, p.y) / (1.0 + 0.55 * p.y * p.y);
		luz *= mix(0.55, 1.0, smoothstep(0.5, 0.56, p.y));  // a soleira é clara: com a luz toda ficava branca
		luz *= (0.25 + 1.15 * miuda.b * (0.5 + larga.r)) * abre * treme(fract(mais * 0.37)) * cor.a;
	} else if (forma == OMBREIRA) {
		// a cantaria à volta do vão apanha a luz que sai: p em metros, com o vão de 1 por 2
		vec2 q = max(vec2(abs(p.x) - 0.49, p.y - 1.98), 0.0);
		float d = length(q);
		luz = step(0.001, d) * exp(-d * 5.0) * smoothstep(0.55, 0.2, d) * (0.45 + 0.5 * texture(misturas, p * 0.4).b) * smoothstep(2.6, 0.6, p.y);
		luz *= 0.75 * abre * treme(fract(mais * 0.37)) * cor.a;
	} else if (forma == FRESTA || forma == RENTE) {
		// porta fechada: a luz escapa por baixo, e quem espera lá dentro passa à frente dela
		float s = fract(mais * 0.37);
		float pes = smoothstep(0.05, 0.3, abs(p.x - 0.65 * sin(TIME * 0.6 + s * 30.0))) * 0.75 + 0.25;
		if (forma == FRESTA) {
			float por = smoothstep(1.0, 0.8, abs(p.x));
			float ripa = smoothstep(0.035, 0.0, abs(fract(p.x * 2.0 + 0.2) - 0.5)) * smoothstep(0.55, 0.1, p.y) * smoothstep(0.35, 0.7, texture(misturas, vec2(s, p.y * 0.3)).g);
			luz = (exp(-p.y * 34.0) * 1.7 * pes + 0.28 * exp(-p.y * 8.0)) * por + ripa * 0.55 * pes;
		} else {
			luz = exp(-p.y * 3.4) * smoothstep(0.62 + 0.3 * p.y, 0.3, abs(p.x)) * (0.3 + 1.1 * miuda.b) * pes * 0.75 * smoothstep(1.2, 0.6, p.y);
		}
		luz *= treme(s) * cor.a;
	} else if (forma == ONDA) {
		// uma frente de pó aceso que corre pelo chão e deixa rasto
		float r = length(p);
		float d = r - mais + (larga.g - 0.5) * 0.45;
		float raio = texture(misturas, vec2(atan(p.x, p.y) / TAU * 5.0, r * 0.07)).g;
		float frente = smoothstep(0.42, 0.0, abs(d)) * (0.22 + 0.62 * smoothstep(0.25, 0.75, miuda.g * 0.6 + larga.r * 0.4));
		float rasto = d < 0.0 ? exp(d * 1.5) * smoothstep(0.35, 0.75, raio) : smoothstep(0.25, 0.0, d) * 0.4;
		rasto *= smoothstep(0.55, 0.72, r / mais);
		luz = (frente + 0.36 * rasto) * cor.a * (1.0 - 0.45 * corpo);
		a = cor.a * (0.3 * rasto + corpo * 0.85 * frente);
		fundo = mix(vec3(0.16, 0.13, 0.1), c * 0.8, corpo * frente);
	} else if (forma == CHAMA) {
		float y = p.y * 0.5 + 0.5;
		float x = p.x + 0.16 * y * sin(TIME * 5.0 + onde.x * 9.0 + onde.z * 7.0);
		float d = abs(x) / max(0.95 * sqrt(max(y, 0.0)) * (1.0 - y) * 2.3, 0.01);
		luz = smoothstep(1.0, 0.45, d) * cor.a * 1.15;
		a = luz * 0.5;
		c = mix(c, vec3(1.0, 0.93, 0.72), smoothstep(0.8, 0.1, d) * (1.0 - y));
		fundo = c;
	} else if (forma == CLARAO) {
		float f = max(1.0 - length(p), 0.0);
		luz = f * f * cor.a * treme(fract(onde.x * 0.13));
	} else if (forma == VEIO) {
		// um sulco com brasa no fundo: beira escura, miolo claro. p.y de 0 a 1 afia as pontas; fora disso não
		float n = texture(misturas, vec2(p.x * 0.11, p.y * 0.3) + onde.xy * 0.23).g;
		float ponta = smoothstep(0.0, 0.12, p.y) * smoothstep(1.0, 0.88, p.y);
		float d = abs(p.x) / max(ponta, 0.05) + (n - 0.5) * 0.4;
		luz = (smoothstep(0.74, 0.42, d) * (0.75 + 0.5 * n) + 0.22 * smoothstep(1.0, 0.3, abs(p.x))) * cor.a;
		a = 0.9 * smoothstep(1.0, 0.75, d) * cor.a;
		c = mix(pow(c, vec3(1.6)), c * 1.1, smoothstep(0.6, 0.15, d));
		luz *= 0.88 + 0.12 * sin(TIME * 4.0 + onde.x * 3.0);
	} else {
		// a cova: beira de terra mordida, fundo negro, e os nomes a mexer-se lá em baixo
		float funda = 1.0 - max(abs(p.x), abs(p.y)) + (miuda.g - 0.5) * 0.3;
		float n = texture(misturas, p * vec2(0.16, 0.26) + vec2(TIME * 0.02, -TIME * 0.035)).g;
		float m = texture(misturas, p * vec2(0.3, 0.45) + vec2(-TIME * 0.03, TIME * 0.02)).b;
		a = smoothstep(0.02, 0.14, funda) * cor.a;
		fundo = mix(vec3(0.05, 0.032, 0.02), vec3(0.008, 0.006, 0.005), smoothstep(0.05, 0.4, funda));
		float fio = 1.0 - smoothstep(0.0, 0.13, abs(n * 0.6 + m * 0.4 - 0.5));
		luz = smoothstep(0.15, 0.75, funda) * (0.14 + 0.75 * fio) * cor.a;
	}
	ALBEDO = fundo * a + c * luz;
	ALPHA = a;
}
