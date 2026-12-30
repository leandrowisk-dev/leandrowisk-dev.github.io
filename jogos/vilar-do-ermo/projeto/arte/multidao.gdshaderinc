// Gente de multidão: segue os ossos gravados por `estudio-jogos/multidao/assar.gd`, com a luz e a sombra do motor.
// Por figura: INSTANCE_CUSTOM = (linha da ação, entre esta e a seguinte, linha de onde vinha, quanto resta dela); COLOR = tinta, e no quarto número o clarão (0 a 0,95) mais
// duas vezes o estado: 1 arde, 2 gelado, 3 com frio.
uniform sampler2D cor : source_color, filter_linear_mipmap;
uniform highp sampler2D ossos : filter_nearest, repeat_disable;
varying flat vec4 v_tom;
varying flat float v_estado;
varying vec3 v_lume;
varying vec3 v_corpo;
uniform vec4 lume[4];  // a luz dos efeitos (`LumesNoMundo`): onde e 1/raio², e a cor vezes a força
uniform vec4 lume_cor[4];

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
	v_estado = floor(COLOR.a * 0.5 + 0.01);
	v_tom = vec4(COLOR.rgb, max(COLOR.a - 2.0 * v_estado, 0.0));
	v_corpo = VERTEX;
	vec3 ali = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 vira = normalize(mat3(MODEL_MATRIX) * NORMAL);
	v_lume = vec3(0.0);
	for (int i = 0; i < 4; i++) {
		vec3 d = lume[i].xyz - ali;
		float a = max(1.0 - dot(d, d) * lume[i].w, 0.0);
		v_lume += lume_cor[i].rgb * a * a * (0.3 + 0.7 * max(dot(vira, normalize(d + vec3(0.0, 0.001, 0.0))), 0.0));
	}
}

void fragment() {
	vec4 c = texture(cor, UV);
	ALBEDO = c.rgb * mix(vec3(1.0), v_tom.rgb, smoothstep(0.2, 0.9, c.a)) * (1.0 - v_tom.a); // a transparência diz o que é roupa: só ela leva a tinta
	EMISSION = ALBEDO * v_lume * 0.8 + vec3(1.0, 0.787, 0.522) * v_tom.a * (v_estado > 0.5 ? 0.55 : 1.0); // o clarão do golpe, na cor de `Efeitos`
	if (v_estado > 0.5) {
		float beira = 1.0 - max(dot(normalize(NORMAL), normalize(VIEW)), 0.0);
		float claro = dot(ALBEDO, vec3(0.3, 0.59, 0.11));
		if (v_estado < 1.5) { // arde: o lume bate-lhe de baixo e nas beiras, e treme
			float treme = 0.6 + 0.4 * sin(v_corpo.y * 9.0 - TIME * 13.0 + sin(v_corpo.x * 11.0 + TIME * 5.0) * 1.6);
			EMISSION += ALBEDO * vec3(1.05, 0.27, 0.04) * treme * (1.35 - 0.5 * v_corpo.y) + vec3(0.9, 0.17, 0.015) * beira * beira * treme * 0.8;
			ALBEDO *= 0.8;
		} else { // frio: do pé ao joelho; gelado: todo, com a beira a brilhar
			float quanto = v_estado < 2.5 ? 0.68 : 0.62 * smoothstep(1.35, 0.25, v_corpo.y);
			ALBEDO = mix(ALBEDO, claro * vec3(0.5, 0.78, 1.0) + vec3(0.03, 0.075, 0.12), quanto);
			EMISSION += vec3(0.16, 0.36, 0.55) * beira * beira * quanto;
		}
	}
}
