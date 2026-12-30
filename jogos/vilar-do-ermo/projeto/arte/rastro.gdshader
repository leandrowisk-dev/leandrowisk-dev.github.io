shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// O rasto da arma: um fio de luz na beira de fora e, para dentro, farrapos que se desfazem. COLOR = cor e força; UV = (ao longo, de dentro para fora).
uniform sampler2D marcas : filter_linear_mipmap, repeat_enable;

void fragment() {
	float n = textureLod(marcas, vec2(UV.x * 0.35 - TIME * 0.4, UV.y * 0.16), 1.0).b;
	float fio = smoothstep(0.80, 0.97, UV.y) * smoothstep(1.0, 0.985, UV.y);
	float pano = pow(UV.y, 2.2) * smoothstep(0.35 - 0.3 * COLOR.a, 0.95, n * 0.75 + UV.y * 0.35);
	float forca = COLOR.a * clamp(fio + pano * 0.75, 0.0, 1.0);
	ALBEDO = mix(COLOR.rgb * COLOR.rgb, vec3(1.0), fio * COLOR.a * 0.6);
	ALPHA = forca;
}
