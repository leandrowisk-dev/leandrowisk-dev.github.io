shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
// Chão: terra tingida pela cor do vértice, e por cima uma segunda camada (calçada, lavoura ou laje) com
// a borda recortada pelo próprio grão.
#include "comum.gdshaderinc"
uniform sampler2DArray camadas : filter_linear_mipmap, repeat_enable;
varying flat float camada;
varying float peso;
varying vec3 cor;
varying vec2 onde;

void vertex() {
	camada = UV2.x;
	peso = COLOR.a;
	cor = COLOR.rgb;
	onde = VERTEX.xz;
}

void fragment() {
	float grao = texture(camadas, vec3(onde / 3.2, 0.0)).r;
	float largo = texture(camadas, vec3(onde * 0.041 + 0.3, 0.0)).r;
	float miudo = texture(camadas, vec3(onde / 1.13 + 0.37, 0.0)).r;
	vec3 c = cor * grao * (0.28 + 0.62 * miudo) * (0.62 + 0.7 * largo) * 0.86;
	if (peso > 0.01) {
		float cima = texture(camadas, vec3(UV, camada)).r;
		vec3 tinta = camada < 1.5 ? vec3(0.5, 0.485, 0.46) : (camada < 8.5 ? vec3(0.42, 0.355, 0.3) : vec3(0.48, 0.47, 0.45));
		float k = smoothstep(0.38, 0.62, peso + (cima - 0.62) * 0.55);
		c = mix(c, tinta * cima * (0.4 + 0.42 * largo), k);
	}
	vec2 m = texture(mancha, na_mancha(onde)).rg;
	float fino = texture(camadas, vec3(onde * 0.13, 0.0)).r;
	float t = tomado(m.r, fino);
	c = cinzas(c, vec3(0.29, 0.295, 0.315), t * 0.9);
	ALBEDO = c;
	// a frente da mancha brilha de leve: é ali que ela ainda está comendo
	EMISSION = vec3(0.03, 0.42, 0.27) * t * (1.0 - t) * 1.1;
	// e deixa um fio de verde nos veios mais fundos
	EMISSION += vec3(0.02, 0.2, 0.14) * t * smoothstep(0.5, 0.36, largo) * smoothstep(0.62, 0.45, fino);
}
