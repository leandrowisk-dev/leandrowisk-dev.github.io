// Imitação barata da luz do jogo: sol e ar entram na conta do vértice, e a sombra das casas vem de um mapa feito uma vez
// (`sombra_das_casas.gd`). Os desenhos são os mesmos da luz do motor; o que se poupa é conta por ponto da tela.
uniform vec3 sol_para = vec3(0.0, 1.0, 0.0);
uniform vec3 sol_cor = vec3(1.0);
uniform vec3 ar_cor = vec3(0.4);
uniform sampler2D casas : filter_linear, repeat_disable, hint_default_black; // até que altura a casa tapa o sol, em 1/12 m
uniform vec3 casas_onde = vec3(1.0, 1.0, 0.0); // largura e fundo do mundo; quanto a sombra escurece (0 = sem mapa)
varying vec3 v_luz;

vec3 luz_em(vec3 n, vec3 onde) {
	float tapa = 0.0;
	if (casas_onde.z > 0.0) {
		// o raio do sol que passa por este ponto toca o chão aqui: a mesma casa do mapa para todos os pontos do raio
		vec2 pe = onde.xz - sol_para.xz / sol_para.y * onde.y;
		tapa = smoothstep(0.0, 0.4, textureLod(casas, vec2(pe.x, -pe.y) / casas_onde.xy, 0.0).r * 12.0 - onde.y) * casas_onde.z;
	}
	// Somar as raízes deixa a multidão no mesmo claro de quem tem o material inteiro (acertado a olho, com as fotos lado a lado).
	vec3 l = sqrt(ar_cor) + sqrt(sol_cor * max(dot(n, sol_para), 0.0) * (1.0 - tapa));
	return l * l;
}
