// Gente de multidão: segue os ossos gravados por `estudio-jogos/multidao/assar.gd`, com a luz e a sombra do motor.
// Por figura: INSTANCE_CUSTOM = (linha da ação, entre esta e a seguinte, linha de onde vinha, quanto resta dela); COLOR = tinta e clarão.
uniform sampler2D cor : source_color, filter_linear_mipmap;
uniform highp sampler2D ossos : filter_nearest, repeat_disable;
varying vec4 v_tom;

// Três pontos por osso, as três linhas da matriz; dois ossos por canto.
vec4 eixo(int i, ivec2 b, float p, int linha) {
	return texelFetch(ossos, ivec2(b.x + i, linha), 0) * p + texelFetch(ossos, ivec2(b.y + i, linha), 0) * (1.0 - p);
}

void vertex() {
	int agora = int(INSTANCE_CUSTOM.x + 0.5);
	int antes = int(INSTANCE_CUSTOM.z + 0.5);
	ivec2 b = ivec2(int(CUSTOM0.x + 0.5), int(CUSTOM0.y + 0.5)) * 3;
	vec4 l[3];
	for (int i = 0; i < 3; i++) {
		l[i] = mix(eixo(i, b, CUSTOM0.z, agora), eixo(i, b, CUSTOM0.z, agora + 1), INSTANCE_CUSTOM.y);
	}
	if (INSTANCE_CUSTOM.w > 0.0) { // só a troca de ação paga isto
		for (int i = 0; i < 3; i++) {
			l[i] = mix(l[i], eixo(i, b, CUSTOM0.z, antes), INSTANCE_CUSTOM.w);
		}
	}
	vec4 v = vec4(VERTEX, 1.0);
	VERTEX = vec3(dot(l[0], v), dot(l[1], v), dot(l[2], v));
	NORMAL = normalize(vec3(dot(l[0].xyz, NORMAL), dot(l[1].xyz, NORMAL), dot(l[2].xyz, NORMAL)));
	v_tom = COLOR;
}

void fragment() {
	vec4 c = texture(cor, UV);
	ALBEDO = c.rgb * mix(vec3(1.0), v_tom.rgb, smoothstep(0.2, 0.9, c.a)) * (1.0 - v_tom.a); // a transparência diz o que é roupa: só ela leva a tinta
	EMISSION = vec3(1.0, 0.787, 0.522) * v_tom.a; // o clarão do golpe, na cor de `Efeitos`
}
