shader_type spatial;
render_mode diffuse_lambert, specular_disabled, cull_back;
// Um desenho por tipo de gente, com a luz e a sombra do motor: a mesma do resto do jogo.
#define A_LUZ
#include "res://horda/multidao.gdshaderinc"

void fragment() {
	ALBEDO = com_estado(texture(cor, UV).rgb * v_tom.rgb, TIME) * (1.0 - v_tom.a);
	EMISSION = vec3(1.0, 0.86, 0.66) * v_tom.a + vec3(0.9, 0.25, 0.03) * v_estado.z * smoothstep(1.0, 0.0, v_alto) * 0.35;
}
