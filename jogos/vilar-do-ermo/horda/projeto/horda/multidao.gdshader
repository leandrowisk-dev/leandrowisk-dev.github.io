shader_type spatial;
render_mode unshaded, cull_back;
// Um desenho por tipo de gente. Cada vértice segue dois ossos, lidos da imagem que `assar.gd` gravou.
#include "res://horda/luz.gdshaderinc"

// linha = quadro da animação; três pontos por osso (as três linhas da matriz)
uniform highp sampler2D ossos : filter_nearest, repeat_disable;

void vertex() {
	int a = int(INSTANCE_CUSTOM.x + 0.5);
	float entre = INSTANCE_CUSTOM.y;
	int antes = int(INSTANCE_CUSTOM.z + 0.5);
	float resta = INSTANCE_CUSTOM.w;
	ivec2 b = ivec2(int(CUSTOM0.x + 0.5), int(CUSTOM0.y + 0.5)) * 3;
	float p = CUSTOM0.z;
	vec4 l[3];
	for (int i = 0; i < 3; i++) {
		vec4 agora = texelFetch(ossos, ivec2(b.x + i, a), 0) * p + texelFetch(ossos, ivec2(b.y + i, a), 0) * (1.0 - p);
		vec4 depois = texelFetch(ossos, ivec2(b.x + i, a + 1), 0) * p + texelFetch(ossos, ivec2(b.y + i, a + 1), 0) * (1.0 - p);
		l[i] = mix(agora, depois, entre);
	}
	if (resta > 0.0) { // só a troca de ação paga isto
		for (int i = 0; i < 3; i++) {
			l[i] = mix(l[i], texelFetch(ossos, ivec2(b.x + i, antes), 0) * p + texelFetch(ossos, ivec2(b.y + i, antes), 0) * (1.0 - p), resta);
		}
	}
	vec4 v = vec4(VERTEX, 1.0);
	VERTEX = vec3(dot(l[0], v), dot(l[1], v), dot(l[2], v));
	NORMAL = normalize(vec3(dot(l[0].xyz, NORMAL), dot(l[1].xyz, NORMAL), dot(l[2].xyz, NORMAL)));
	v_luz = luz_em(normalize(MODEL_NORMAL_MATRIX * NORMAL));
	v_tom = COLOR;
}

void fragment() {
	ALBEDO = mix(texture(cor, UV).rgb * v_tom.rgb * v_luz, vec3(1.0, 0.86, 0.66), v_tom.a);
}
