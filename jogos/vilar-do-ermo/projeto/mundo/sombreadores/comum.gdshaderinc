// O que chão, casas e folhagem têm em comum: a mancha da corrupção.
uniform sampler2D mancha : filter_linear, repeat_disable;  // r = quanto tomou, g = janelas apagadas
uniform vec4 mundo = vec4(0.0, 0.0, 400.0, 260.0);  // canto (x, avanço) e tamanho cobertos pela mancha

vec2 na_mancha(vec2 xz) {
	return vec2(xz.x - mundo.x, -xz.y - mundo.y) / mundo.zw;
}

// Avança comendo pelos veios da terra, e não como um círculo liso.
float tomado(float quanto, float grao) {
	return smoothstep(grao - 0.16, grao + 0.16, quanto * 1.5 - 0.2);
}

vec3 cinzas(vec3 cor, vec3 tom, float forca) {
	float luz = dot(cor, vec3(0.3, 0.59, 0.11));
	return mix(cor, tom * (0.4 + luz * 1.5), forca);
}
