shader_type spatial;
render_mode unshaded, cull_back;
// A alternativa barata por ponto da tela: luz feita no vértice e sombra das casas lida de um mapa (`sombra_das_casas.gd`).
#include "res://horda/luz.gdshaderinc"
#define A_LUZ v_luz = luz_em(normalize(MODEL_NORMAL_MATRIX * NORMAL), (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz);
#include "res://horda/multidao.gdshaderinc"

void fragment() {
	ALBEDO = mix(com_estado(texture(cor, UV).rgb * v_tom.rgb * v_luz, TIME), vec3(1.0, 0.86, 0.66), v_tom.a);
}
