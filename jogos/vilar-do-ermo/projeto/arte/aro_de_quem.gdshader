shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
// O aro de quem importa: uma peça de metal embutida no chão, com chanfro que apanha o sol, gasta pelo grão da pedra, e a sua luz rente ao chão.
// A forma diz quem é antes da cor: 0 = herói (fio aberto à frente, com uma seta para onde ele olha), 1 = elite (quatro espinhos),
// 2 = chefe (coroa de pontas e dois fios).
uniform float forma = 0.0;
uniform vec3 metal : source_color = vec3(0.9);
uniform vec3 fundo : source_color = vec3(0.1);
uniform vec3 luz : source_color = vec3(1.0);
uniform float brilho = 0.3;
uniform sampler2D misturas : filter_linear_mipmap, repeat_enable;
varying vec2 p;
varying vec2 onde;
varying vec2 eixo_x;
varying vec2 eixo_z;

void vertex() {
	p = VERTEX.xz;
	onde = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
	eixo_x = normalize(MODEL_MATRIX[0].xz);
	eixo_z = normalize(MODEL_MATRIX[2].xz);
}

// Uma ponta que sai do aro: base de meia largura `b` no raio `r0`, bico em `r1`, repetida `n` vezes.
float pontas(vec2 q, float n, float r0, float r1, float b, float de) {
	float passo = TAU / n;
	float a = mod(atan(q.x, q.y) + de + passo * 0.5, passo) - passo * 0.5;
	vec2 g = length(q) * vec2(abs(sin(a)), cos(a));
	vec2 lado = normalize(vec2(r1 - r0, b));
	return max(dot(g - vec2(0.0, r1), lado), r0 - g.y);
}

float desenho(vec2 q) {  // distância ao metal, em metros: menos de zero é metal
	float r = length(q);
	if (forma < 0.5) {
		float d = abs(r - 0.64) - 0.026;
		d = max(d, 0.20 - length(q - vec2(0.0, 0.66)));  // aberto à frente
		vec2 s = vec2(abs(q.x), q.y - 0.80);  // a seta
		float seta = max(dot(s, normalize(vec2(1.0, 0.62))), -dot(s + vec2(0.0, 0.10), normalize(vec2(0.55, 1.0))));
		return min(d, seta);
	}
	if (forma < 1.5) {
		return min(abs(r - 0.84) - 0.024, pontas(q, 4.0, 0.84, 1.10, 0.085, PI * 0.25));
	}
	float d = min(abs(r - 1.00) - 0.028, abs(r - 0.87) - 0.011);
	d = min(d, pontas(q, 4.0, 1.0, 1.34, 0.11, 0.0));
	return min(d, pontas(q, 12.0, 1.0, 1.15, 0.065, 0.0));
}

void fragment() {
	float d = desenho(p);
	const float PASSO = 0.006;
	vec2 n = vec2(desenho(p + vec2(PASSO, 0.0)) - d, desenho(p + vec2(0.0, PASSO)) - d) / PASSO;
	n = n.x * eixo_x + n.y * eixo_z;  // no mundo: o sol vem sempre do mesmo lado, vire-se ele para onde se virar
	vec3 grao = texture(misturas, onde * 0.45).rgb;
	float macio = fwidth(d) * 0.75 + 0.001;
	float peca = smoothstep(macio, -macio, d);
	float meio = smoothstep(0.0, -0.016, d);  // o lombo é plano, a beira é chanfrada
	float sol = dot(n, normalize(vec2(-0.62, -0.78)));
	float lume = mix(0.42 + 0.58 * sol, 0.62, meio * 0.7);
	lume *= 0.72 + 0.5 * grao.g;
	if (forma < 0.5) lume = max(lume * 1.25, mix(0.62, 0.95, smoothstep(0.69, 0.72, p.y)));  // nunca se apaga de todo, e a seta lê-se de qualquer lado
	vec3 cor = mix(fundo, metal, clamp(lume, 0.0, 1.0));
	cor += metal * pow(max(sol, 0.0), 6.0) * (1.0 - meio) * 0.5;  // o fio que apanha o sol em cheio
	float fora = max(d, 0.0);
	float halo = exp(-fora * 13.0) * brilho * (0.65 + 0.7 * grao.r) * (0.94 + 0.06 * sin(TIME * 2.3));
	float cova = smoothstep(0.035, 0.004, fora) * 0.55;  // o rebaixo onde a peça assenta: separa-a do chão claro
	float a = halo + cova * (1.0 - halo);
	vec3 baixo = mix(fundo * 0.25, luz, halo / max(a, 0.001));
	ALBEDO = mix(baixo, cor, peca);
	ALPHA = mix(a * smoothstep(0.24, 0.16, fora), 0.86 + 0.14 * grao.b, peca);
}
