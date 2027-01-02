shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
// A água dos tanques da Cisterna, os regos por onde ela vai e a espuma à volta de quem lhe mete os pés: tudo num desenho, tudo opaco.
// INSTANCE_CUSTOM = (nível, por onde entra x e z de 0 a 1, o que é: 0 raso, 1 fundo, 2 rego, 3 beira que avisa, 4 espuma de quem anda)
// COLOR = (aviso ou quanto o rego já acendeu, para onde vai a seguir; na espuma, quanta gente há; acaso; força)
#include "comum.gdshaderinc"
uniform float laje = 9.0;  // a camada de `Relevo` do chão da sala
varying vec2 onde;
varying vec2 uv;
varying flat vec2 tam;
varying flat vec4 q;
varying flat vec4 mais;

void vertex() {
	q = INSTANCE_CUSTOM;
	mais = COLOR;
	uv = VERTEX.xz + 0.5;
	tam = vec2(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[2].xyz));
	onde = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
}

void fragment() {
	vec2 p = uv * tam;
	vec3 luz = luz_de_dentro(onde).rgb;
	// a água devolve sempre um tom mais frio e mais claro do que a laje ao lado, haja luar ou candeias: é por isso que se lê como água
	float quanta = dot(luz, vec3(0.3, 0.5, 0.2));
	luz = mix(luz, vec3(0.86, 1.02, 1.06) * clamp(quanta, 0.68, 0.88), 0.8);
	vec3 n2 = texture(misturas, onde * 0.19 - TIME * vec2(0.013, -0.009)).rgb;
	float pulso = 0.5 + 0.5 * sin(TIME * 11.0);
	vec3 c;
	vec3 brilho = vec3(0.0);
	if (q.w > 3.5) {  // a espuma que fica à volta das pernas
		vec2 d = uv * 2.0 - 1.0;
		float r = length(d);
		float falha = n2.b * 0.5 + n2.g * 0.5;
		float anel = smoothstep(mix(0.13, 0.085, mais.g), mix(0.05, 0.03, mais.g), abs(r - 0.5 - 0.05 * sin(atan(d.y, d.x) * 3.0 + mais.b * 9.0)));
		float onda = fract(TIME * 0.7 + mais.b);
		float fora = smoothstep(0.045, 0.02, abs(r - mix(0.5, 0.97, onda))) * (1.0 - onda);
		float a = max(anel * 0.95, fora * 0.9 * (1.0 - mais.g)) * mais.a;  // com muita gente fica só a linha
		if (a < 0.28 + 0.42 * falha) discard;
		c = vec3(0.34, 0.39, 0.41) * (0.75 + 0.5 * n2.g);
	} else if (q.w > 2.5) {  // a beira do tanque que vai encher
		float b = min(min(p.x, tam.x - p.x), min(p.y, tam.y - p.y));
		float corre = step(0.22, fract((onde.x + onde.y) * 0.9 - TIME * 0.8));
		if (b > 0.17 || b > 0.1 && corre < 0.5) discard;
		c = vec3(0.35);
		brilho = vec3(0.75, 0.82, 0.86) * (0.35 + 0.65 * pulso) * mais.r;
	} else if (q.w > 1.5) {  // o rego: pedra aberta com um fio de água, e a seta do lado para onde ela vai
		float x = abs(uv.x - 0.5) * 2.0;
		float borda = smoothstep(0.62, 0.82, x);
		float seta = step(fract(p.y / 0.42 - TIME * 0.45 * mais.g + x * 0.42), 0.34) * step(x, 0.7);
		c = mix(vec3(0.028, 0.036, 0.04) * (0.7 + 0.8 * n2.g), vec3(0.15, 0.155, 0.16) * (0.6 + 0.8 * n2.b), borda);
		c = mix(c, vec3(0.4, 0.46, 0.48), seta * mix(0.14, 0.85, mais.g));
		float aceso = step(uv.y, mais.r) * step(0.001, mais.r);
		float ponta = smoothstep(0.16, 0.0, abs(uv.y - mais.r)) * step(0.001, mais.r) * step(mais.r, 0.999);
		brilho = vec3(0.72, 0.84, 0.9) * (aceso * (0.35 + 0.3 * seta) * (1.0 - borda) + ponta * 0.7);
	} else {
		float fundo = step(0.5, q.w);
		float b = min(min(p.x, tam.x - p.x), min(p.y, tam.y - p.y));
		vec3 n1 = texture(misturas, onde * 0.065 + TIME * vec2(0.006, 0.004)).rgb;
		// a água estende-se a partir de onde entra, e recolhe para lá
		float longe = length(max(q.yz, 1.0 - q.yz) * tam);
		float frente = q.x * 1.34 - distance(p, q.yz * tam) / longe - (n1.r + n2.r - 1.0) * 0.16;
		float anda = (1.0 - fundo) * step(q.x, 0.999);
		if (anda * step(frente, 0.0) > 0.5) discard;
		// o chão de laje visto através dela, torto do movimento
		vec3 s = texture(relevo, vec3((onde + (n2.rg - 0.5) * 0.16) / 2.7, laje)).rgb;
		float raso = mix(1.0 - smoothstep(0.1, 1.5, b + (n1.g - 0.5) * 1.4), 0.0, fundo);
		vec3 pedra = vec3(0.2, 0.31, 0.33) * (0.35 + 1.25 * s.g * s.g);
		vec3 funda = mix(vec3(0.062, 0.128, 0.158), vec3(0.046, 0.1, 0.13), fundo);
		c = mix(funda, pedra, mix(0.2 + 0.34 * raso, 0.05, fundo));
		// o lodo que se agarra às beiras e faz ilhas no meio
		float lodo = smoothstep(0.58, 0.8, n1.b * 0.62 + n1.g * 0.25 + 0.3 * exp(-b * 2.2) - 0.06 * fundo);
		c = mix(c, vec3(0.1, 0.15, 0.085) * (0.5 + 0.9 * s.g), lodo * 0.5);
		// à superfície: o brilho largo que passa devagar, e os fios finos que tremem
		vec3 a = texture(misturas, onde * vec2(0.085, 0.12) + TIME * vec2(0.011, 0.008)).rgb;
		vec3 d = texture(misturas, onde * vec2(0.11, 0.15) - TIME * vec2(0.009, 0.012)).rgb;
		float fio = smoothstep(0.1, 0.0, abs(a.r - d.r)) * smoothstep(0.3, 0.55, n1.g * 0.6 + n2.r * 0.4);
		float claro = smoothstep(0.4, 0.95, n1.r * 0.7 + a.r * 0.3);
		float passa = sin((onde.x * 0.55 + onde.y * 0.95) + (n1.g - 0.5) * 5.0 + (a.g - 0.5) * 3.0 - TIME * 0.42);
		float lustro = smoothstep(0.2, 1.0, passa) * smoothstep(0.2, 0.75, d.g);
		c += vec3(0.28, 0.4, 0.43) * (0.16 * claro + 0.32 * fio * fio + 0.24 * lustro);
		// a sombra fina da beira, e a linha de espuma que a acompanha toda
		c *= mix(0.62, 1.0, smoothstep(0.0, 0.1, b));
		float linha = 0.13 + 0.035 * sin((onde.x + onde.y) * 2.3 + TIME * 0.5) + (n2.b - 0.5) * 0.14;
		float suja = smoothstep(0.05, 0.02, abs(b - linha)) * (0.62 + 0.38 * n2.g) * step(0.999, q.x + fundo);
		float crista = anda * smoothstep(0.085, 0.0, frente + (n2.b - 0.5) * 0.04);
		c = mix(c, vec3(0.42, 0.49, 0.5), max(suja * 0.95, crista * 0.9));
		// vai receber mais: a beira pisca
		brilho = vec3(0.7, 0.78, 0.82) * smoothstep(0.17, 0.1, b) * mais.r * (0.3 + 0.7 * pulso);
		NORMAL = normalize(NORMAL + (VIEW_MATRIX * vec4((a.g - 0.5) * 0.22, 0.0, (d.g - 0.5) * 0.22, 0.0)).xyz);
	}
	ALBEDO = no_tom_de(c, onde, luz);
	EMISSION = brilho;
}
