shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
// Cristais de gelo e lascas de osso: pedras de verdade, com faces, tapadas pelo que está à frente. Não são transparentes: não pesam
// umas sobre as outras. INSTANCE_CUSTOM = (0 gelo / 1 osso / 2 pedra do chão, semente, brilho, quanto está a partir).
// De 3 para cima é a malha do osso inteiro: (3 costela / 4 comprido / 5 dedo, curva em radianos, brilho, grossura a dividir pelo comprido).
varying flat vec4 qual;
varying vec3 dentro;
varying vec3 n_mundo;

varying float alto;

float no_de(float s, float onde, float largo) {
	float q = (s - onde) / largo;
	return exp(-q * q);
}

// A grossura ao longo do osso, com a cabeça redonda nas pontas.
float perfil(float s, float tipo, float lado) {
	float fecha = sqrt(clamp(s / 0.035, 0.0, 1.0)) * sqrt(clamp((1.0 - s) / 0.045, 0.0, 1.0));
	if (tipo < 3.5) return (mix(1.0, 0.30, pow(s, 1.35)) + 0.5 * no_de(s, 0.05, 0.06) + 0.24 * no_de(s, 0.94, 0.05)) * fecha;
	if (tipo < 4.5) return (0.52 + (0.62 + 0.2 * cos(lado * 2.0)) * (no_de(s, 0.06, 0.085) + no_de(s, 0.94, 0.085))) * fecha;
	return (0.60 - 0.18 * s + 0.50 * no_de(s, 0.05, 0.06) + 0.40 * no_de(s, 0.43, 0.05) + 0.32 * no_de(s, 0.75, 0.042)) * mix(1.0, 0.4, smoothstep(0.82, 1.0, s)) * fecha;
}

void vertex() {
	qual = INSTANCE_CUSTOM;
	dentro = VERTEX;
	if (qual.x > 2.5) {
		float s = VERTEX.y;
		float lado = atan(VERTEX.z, VERTEX.x);
		vec2 eixo;
		float vira;
		if (qual.x > 4.5) {  // dedo: direito entre os nós, dobrado neles
			vec3 dobra = qual.y * vec3(0.12, 0.55, 1.0);
			eixo = min(s, 0.43) * vec2(sin(dobra.x), cos(dobra.x)) + clamp(s - 0.43, 0.0, 0.32) * vec2(sin(dobra.y), cos(dobra.y)) + max(s - 0.75, 0.0) * vec2(sin(dobra.z), cos(dobra.z));
			vira = s < 0.43 ? dobra.x : (s < 0.75 ? dobra.y : dobra.z);
		} else {
			float q = abs(qual.y) < 0.01 ? 0.01 : qual.y;
			vira = q * s;
			eixo = vec2(1.0 - cos(vira), sin(vira)) / q;
		}
		float r = perfil(s, qual.x, lado);
		float sobe = (perfil(min(s + 0.02, 1.0), qual.x, lado) - perfil(max(s - 0.02, 0.0), qual.x, lado)) / 0.04 * qual.w;
		vec3 fora = vec3(cos(vira), -sin(vira), 0.0);
		vec3 ao_longo = vec3(sin(vira), cos(vira), 0.0);
		vec2 chato = qual.x < 3.5 ? vec2(0.78, 1.25) : vec2(1.0);  // a costela é espalmada
		VERTEX = vec3(eixo, 0.0) + (fora * NORMAL.x * chato.x + vec3(0.0, 0.0, NORMAL.z * chato.y)) * r * qual.w;
		NORMAL = normalize(fora * NORMAL.x / chato.x + vec3(0.0, 0.0, NORMAL.z / chato.y) - ao_longo * clamp(sobe, -1.5, 1.5));
	}
	alto = (MODEL_MATRIX * vec4(VERTEX, 1.0)).y;
	n_mundo = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}

void fragment() {
	vec3 n = normalize(n_mundo);
	vec3 olho = normalize((INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz);
	float sol = max(dot(n, normalize(vec3(-0.45, 0.73, 0.51))), 0.0);
	float beira = pow(1.0 - max(dot(n, olho), 0.0), 2.5);
	float brilho = pow(max(dot(reflect(-olho, n), normalize(vec3(-0.45, 0.73, 0.51))), 0.0), 18.0);
	// riscos e nuvens presos dentro do gelo
	vec3 q = dentro * vec3(3.4, 1.9, 3.4) + qual.y * 3.7;
	float veio = abs(sin(q.x * 1.7 + sin(q.y * 2.3) * 1.4) * sin(q.z * 1.9 + q.y));
	float ponta = smoothstep(0.25, 1.0, dentro.y);
	vec3 gelo = mix(vec3(0.045, 0.15, 0.30), vec3(0.42, 0.68, 0.88), sol * 0.7 + ponta * 0.45);
	gelo += vec3(0.24, 0.36, 0.42) * smoothstep(0.3, 0.0, veio) * 0.4 * (0.4 + ponta);
	gelo += vec3(0.35, 0.6, 0.8) * beira * 0.8 + vec3(1.0) * brilho * 1.2;
	gelo = mix(gelo, vec3(0.8, 0.93, 1.0), qual.w * smoothstep(0.35, 0.1, veio));
	vec3 osso = mix(vec3(0.16, 0.11, 0.07), vec3(0.74, 0.63, 0.44), 0.15 + sol * 0.85) * (0.85 + 0.15 * veio) + vec3(0.3, 0.25, 0.16) * (brilho + beira * 0.25);
	vec3 pedra = dot(osso, vec3(0.34)) * vec3(0.98, 0.95, 0.9);
	if (qual.x > 2.5) {  // osso inteiro: marfim frio, sombra violeta, escuro onde sai da terra
		float luz = smoothstep(-0.35, 0.95, dot(n, normalize(vec3(-0.45, 0.73, 0.51))));
		vec3 c = mix(vec3(0.15, 0.145, 0.175), vec3(1.06, 1.02, 0.90), luz * luz * 0.55 + luz * 0.45);
		float fenda = smoothstep(0.10, 0.0, abs(sin(dentro.x * 2.6 + dentro.y * 5.0 + qual.y * 9.0))) * smoothstep(0.12, 0.3, dentro.y) * smoothstep(0.9, 0.7, dentro.y);
		c *= 1.0 - 0.38 * fenda;
		c += vec3(0.16, 0.22, 0.26) * beira * 0.7 + vec3(0.35) * brilho * 0.5;
		c *= mix(vec3(0.16, 0.14, 0.14), vec3(1.0), smoothstep(-0.05, 0.42, alto));
		ALBEDO = c * qual.z;
	} else {
	ALBEDO = mix(mix(gelo, osso, min(qual.x, 1.0)), pedra, clamp(qual.x - 1.0, 0.0, 1.0)) * qual.z;
	}
}
