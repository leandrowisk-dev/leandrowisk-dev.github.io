shader_type spatial;
render_mode diffuse_lambert, specular_disabled, cull_disabled;
// O mesmo que `multidao.gdshader`, para as malhas com panos de uma folha só (capa, saias): desenha as duas faces.
#define A_LUZ
#include "res://horda/multidao.gdshaderinc"

void fragment() {
	ALBEDO = com_estado(texture(cor, UV).rgb * v_tom.rgb, TIME) * (1.0 - v_tom.a);
	EMISSION = vec3(1.0, 0.86, 0.66) * v_tom.a + vec3(0.9, 0.25, 0.03) * v_estado.z * smoothstep(1.0, 0.0, v_alto) * 0.35;
}
