shader_type spatial;
render_mode specular_schlick_ggx;
// Rio escuro: o céu do sítio deitado na água, riscos de corrente, a sombra das margens e a espuma onde ela lhes toca.
uniform sampler2D onda : repeat_enable, filter_linear_mipmap;
uniform vec3 fundo = vec3(0.013, 0.021, 0.022);
uniform vec3 ceu_na_agua = vec3(0.35, 0.36, 0.4);
varying vec2 chao;
varying float beira;  // metros até à margem mais perto

void vertex() {
	chao = VERTEX.xz;
	beira = UV2.x;
}

void fragment() {
	float a = texture(onda, chao * vec2(0.045, 0.21) + vec2(TIME * 0.03, 0.0)).r;
	float b = texture(onda, chao * vec2(0.12, 0.34) + vec2(TIME * 0.075, TIME * 0.012) + a * 0.08).r;
	float perto = min(beira, UV2.y - beira);
	float claro = smoothstep(0.55, 1.0, a);                  // manchas largas de céu
	float crista = smoothstep(1.5, 1.78, a + b);             // riscos da corrente
	float espuma = smoothstep(0.62, 0.0, perto + (b - 0.7) * 1.5) * smoothstep(0.62, 0.86, b);
	vec3 c = fundo + ceu_na_agua * (0.09 + 0.2 * claro + 0.42 * crista) * smoothstep(-0.2, 2.6, perto);
	ALBEDO = c + (ceu_na_agua * 0.75 + 0.05) * espuma;
	NORMAL = normalize(NORMAL + vec3((a - 0.7) * 0.5, 0.0, (b - 0.7) * 0.5));
	ROUGHNESS = 0.24;
	SPECULAR = 0.5;
}
