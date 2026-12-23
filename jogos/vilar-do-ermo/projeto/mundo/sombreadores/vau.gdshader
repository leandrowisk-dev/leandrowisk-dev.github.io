shader_type spatial;
render_mode specular_schlick_ggx, depth_draw_never;
// Água rasa do vau, por cima do cascalho: deixa ver os pés.
uniform sampler2D onda : repeat_enable, filter_linear_mipmap;
varying vec2 chao;

void vertex() {
	chao = VERTEX.xz;
}

void fragment() {
	float a = texture(onda, chao * vec2(0.13, 0.3) + vec2(TIME * 0.12, 0.0)).r;
	float b = texture(onda, chao * vec2(0.23, 0.41) + vec2(TIME * 0.17, TIME * 0.02)).r;
	float crista = smoothstep(1.56, 1.9, a + b);
	ALBEDO = mix(vec3(0.13, 0.18, 0.2), vec3(0.52, 0.56, 0.58), crista * 0.7);
	ALPHA = (0.4 + 0.25 * crista) * COLOR.a;
	ROUGHNESS = 0.35;
}
