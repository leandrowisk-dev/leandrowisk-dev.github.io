shader_type spatial;
render_mode unshaded, cull_back;
// A mesma luz da multidão, para quem tem esqueleto de verdade.
#include "res://horda/luz.gdshaderinc"
uniform sampler2D cor : source_color, filter_linear_mipmap;
varying vec4 v_tom;
uniform vec4 tom : source_color = vec4(1.0);

void vertex() {
	v_luz = luz_em(normalize(MODEL_NORMAL_MATRIX * NORMAL), (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz);
	v_tom = tom;
}

void fragment() {
	ALBEDO = texture(cor, UV).rgb * v_tom.rgb * v_luz;
}
