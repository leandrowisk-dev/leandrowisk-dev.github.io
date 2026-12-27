// O que as duas luzes da multidão têm em comum: seguir os ossos gravados por `assar.gd` e mostrar os estados.
// linha = quadro da animação; três pontos por osso (as três linhas da matriz)
uniform sampler2D cor : source_color, filter_linear_mipmap;
uniform highp sampler2D ossos : filter_nearest, repeat_disable;
varying vec4 v_tom;
varying flat vec4 v_estado;
varying float v_alto;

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
	// o alfa leva duas coisas: a parte inteira diz o estado (1 lento, 2 no gelo, 4 em brasa, 8 a sangrar), o resto é o clarão do golpe
	float marca = floor(COLOR.a + 0.001);
	v_tom = vec4(COLOR.rgb, COLOR.a - marca);
	v_estado = mod(floor(marca / vec4(1.0, 2.0, 4.0, 8.0)), 2.0);
	v_alto = VERTEX.y;
	A_LUZ
}

vec3 com_estado(vec3 c, float hora) {
	float claro = dot(c, vec3(0.3, 0.59, 0.11));
	c = mix(c, vec3(0.42, 0.66, 0.9) * (0.12 + claro * 1.7), v_estado.x * 0.6);
	c = mix(c, vec3(0.5, 0.85, 1.0) * (0.35 + claro * 1.6), v_estado.y * 0.85);
	// a brasa sobe dos pés e pulsa; a ferida escurece de vermelho o tronco
	float arde = smoothstep(1.5, 0.0, v_alto + 0.25 * sin(hora * 9.0 + v_alto * 7.0)) * v_estado.z;
	c = mix(c, vec3(1.0, 0.33, 0.05) * (0.45 + claro), arde * 0.8);
	return mix(c, vec3(0.5, 0.02, 0.02) * (0.25 + claro * 1.5), v_estado.w * smoothstep(0.35, 0.9, v_alto) * 0.5);
}
