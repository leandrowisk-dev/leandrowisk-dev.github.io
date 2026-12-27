shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, fog_disabled;
// Todas as faíscas de todos os golpes num desenho só. INSTANCE_CUSTOM = (idade de 0 a 1, tamanho, giro, 0).
varying float v_idade;
varying vec4 v_cor;

void vertex() {
	v_idade = INSTANCE_CUSTOM.x;
	v_cor = COLOR;
	float t = (0.35 + 0.65 * sqrt(v_idade)) * INSTANCE_CUSTOM.y;
	float s = sin(INSTANCE_CUSTOM.z), c = cos(INSTANCE_CUSTOM.z);
	vec2 q = mat2(vec2(c, s), vec2(-s, c)) * VERTEX.xy * t;
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
	VERTEX = vec3(q, 0.0);
}

void fragment() {
	vec2 u = UV * 2.0 - 1.0;
	float r = length(u);
	float ponta = abs(u.x * u.y) * 14.0;
	float f = clamp(1.0 - r, 0.0, 1.0) * clamp(1.0 - ponta, 0.0, 1.0) + smoothstep(0.5, 0.0, r) * 0.5;
	ALBEDO = v_cor.rgb;
	ALPHA = f * (1.0 - v_idade) * v_cor.a;
}
