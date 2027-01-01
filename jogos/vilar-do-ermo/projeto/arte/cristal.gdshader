shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
// Cristais de gelo e lascas de osso: pedras de verdade, com faces, tapadas pelo que está à frente. Não são transparentes: não pesam
// umas sobre as outras. INSTANCE_CUSTOM = (0 gelo / 1 osso / 2 pedra do chão, semente, brilho, quanto está a partir).
varying flat vec4 qual;
varying vec3 dentro;
varying vec3 n_mundo;

void vertex() {
	qual = INSTANCE_CUSTOM;
	dentro = VERTEX;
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
	ALBEDO = mix(mix(gelo, osso, min(qual.x, 1.0)), pedra, clamp(qual.x - 1.0, 0.0, 1.0)) * qual.z;
}
