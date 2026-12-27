// A luz do jogo numa passada só. O sol com sombra é, neste renderizador, uma segunda passada: o dobro de desenhos e de triângulos.
// Aqui o sol e o ar entram na conta do vértice; perde-se receber a sombra das casas (ver horda.md, limites).
uniform vec3 sol_para = vec3(0.0, 1.0, 0.0);
uniform vec3 sol_cor = vec3(1.0);
uniform vec3 ar_cor = vec3(0.4);
uniform sampler2D cor : source_color, filter_linear_mipmap;
varying vec3 v_luz;
varying vec4 v_tom;

vec3 luz_em(vec3 n) {
	// No jogo, a passada do ar e a do sol somam-se depois da curva de tom, e saem mais claras do que uma soma de luz.
	// A raiz imita essa soma (a curva é quase uma raiz): assim a multidão fica no mesmo claro de quem tem o material inteiro.
	vec3 l = sqrt(ar_cor) + sqrt(sol_cor * max(dot(n, sol_para), 0.0));
	return l * l;
}
