shader_type spatial;
render_mode specular_schlick_ggx;
// Rio escuro de fim de tarde: duas camadas de onda correndo e um brilho do céu.
uniform sampler2D onda : repeat_enable, filter_linear_mipmap;
uniform vec3 fundo : source_color = vec3(0.075, 0.115, 0.13);
uniform vec3 ceu : source_color = vec3(0.3, 0.33, 0.37);
varying vec2 chao;

void vertex() {
	chao = VERTEX.xz;
}

void fragment() {
	float a = texture(onda, chao * vec2(0.10, 0.22) + vec2(TIME * 0.05, 0.0)).r;
	float b = texture(onda, chao * vec2(0.17, 0.31) + vec2(TIME * 0.085, TIME * 0.01)).r;
	float crista = smoothstep(1.52, 1.76, a + b);
	ALBEDO = mix(fundo, ceu, 0.1 + 0.3 * crista);
	ROUGHNESS = 0.35;
	SPECULAR = 0.4;
}
