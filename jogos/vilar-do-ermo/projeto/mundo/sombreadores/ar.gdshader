shader_type spatial;
render_mode unshaded, blend_premul_alpha, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// O ar de um lugar, tudo num desenho: bruma rasteira, folhas ao vento, pó, feixes de luz, chamas e o clarão das velas.
// UV = canto em metros, UV2 = (tipo, sorte). Ninguém anda no processador: tudo se move por TIME.
uniform sampler2D misturas : filter_linear_mipmap, repeat_enable;
uniform vec4 lugar_novo = vec4(0.0, 0.0, 0.0, 1.0);
uniform float lugar_tomado = 0.0;
uniform vec3 cor_da_bruma = vec3(0.4, 0.45, 0.5);
uniform vec3 cor_do_feixe = vec3(1.0, 0.75, 0.42);
varying flat float tipo;
varying flat float sorte;
varying vec2 canto;
varying vec2 chao;
varying vec4 cor;

const float BRUMA = 0.0;
const float FOLHA = 1.0;
const float PO = 2.0;
const float FEIXE = 3.0;
const float CHAMA = 4.0;
const float CLARAO = 5.0;
const vec3 CAIXA = vec3(24.0, 4.5, 24.0);

void vertex() {
	tipo = UV2.x;
	sorte = UV2.y;
	canto = sign(UV);
	cor = COLOR;
	vec3 p = VERTEX;
	vec3 direita = INV_VIEW_MATRIX[0].xyz;
	vec3 cima = INV_VIEW_MATRIX[1].xyz;
	if (tipo < 0.5 || tipo > 4.5) {
		p += vec3(UV.x, 0.0, UV.y);
	} else if (tipo < 2.5) {
		bool folha = tipo < 1.5;
		vec3 vai = folha ? vec3(0.95, -0.34, -0.5) * (0.7 + 0.6 * sorte) : vec3(0.16, 0.05, -0.1);
		vai = mix(vai, vec3(0.12, 0.42, -0.08) * (0.6 + 0.8 * sorte), lugar_tomado);  // tomado: a cinza sobe
		vec3 q = p + vai * TIME + vec3(sin(TIME * 0.9 + sorte * 40.0), 0.25 * sin(TIME * 1.7 + sorte * 70.0), cos(TIME * 0.7 + sorte * 55.0)) * 0.45;
		q = mod(q, CAIXA);
		vec3 beira = min(q, CAIXA - q);
		cor.a *= smoothstep(0.0, 0.6, min(beira.x, min(beira.y * 2.0, beira.z)));
		p = q - vec3(CAIXA.x * 0.5, 0.0, CAIXA.z * 0.5) + vec3(lugar_novo.x, 0.03, lugar_novo.y);
		float g = TIME * (1.0 + 2.0 * sorte) + sorte * 30.0;
		vec2 u = folha ? UV * vec2(1.0, 0.25 + 0.75 * abs(sin(g))) : UV;
		u = mat2(vec2(cos(g * 0.6), sin(g * 0.6)), vec2(-sin(g * 0.6), cos(g * 0.6))) * u;
		p += (direita * u.x + cima * u.y) * (folha ? mix(1.0, 0.45, lugar_tomado) : 1.0);
	} else if (tipo > 3.5) {
		float treme = 0.85 + 0.15 * sin(TIME * 11.0 + sorte * 50.0) * sin(TIME * 7.3 + sorte * 20.0);
		p += direita * (UV.x + 0.012 * (UV.y > 0.0 ? 1.0 : 0.0) * sin(TIME * 5.0 + sorte * 30.0)) + vec3(0.0, UV.y * treme, 0.0);
	}
	VERTEX = p;
	chao = p.xz;
}

void fragment() {
	float r = length(canto);
	vec3 c = cor.rgb;
	float a = 0.0;    // quanto tapa
	float luz = 0.0;  // quanto soma
	if (tipo < 0.5) {
		float n = texture(misturas, chao * 0.05 + vec2(TIME * 0.011, -TIME * 0.007) + sorte).g;
		n *= texture(misturas, chao * 0.021 + vec2(-TIME * 0.006, TIME * 0.004)).r * 1.8;
		a = cor.a * smoothstep(0.28, 0.72, n) * smoothstep(1.0, 0.25, r);
		c = cor_da_bruma;
	} else if (tipo < 1.5) {
		a = cor.a * step(abs(canto.y), (1.0 - canto.x * canto.x) * (0.75 - 0.3 * canto.x));
		c = mix(c, vec3(0.1, 0.12, 0.12), lugar_tomado) * (canto.y > 0.0 ? 1.0 : 0.7);
	} else if (tipo < 2.5) {
		luz = cor.a * smoothstep(1.0, 0.1, r);
		c = cor_do_feixe;
	} else if (tipo < 3.5) {
		float pulsa = 0.75 + 0.25 * sin(TIME * 0.5 + sorte * 20.0);
		float lado = 1.0 - canto.x * canto.x;
		float ao_longo = smoothstep(-1.0, -0.35, canto.y) * smoothstep(1.0, 0.1, canto.y);
		luz = cor.a * lado * lado * ao_longo * pulsa;
		c = cor_do_feixe;
	} else if (tipo < 4.5) {
		float y = canto.y * 0.5 + 0.5;
		float larg = 0.95 * sqrt(max(y, 0.0)) * (1.0 - y) * 2.3;
		float d = abs(canto.x) / max(larg, 0.01);
		luz = smoothstep(1.0, 0.5, d);
		a = luz * 0.6;
		c = mix(vec3(1.0, 0.72, 0.3), vec3(0.28, 0.95, 0.66), lugar_tomado) * (1.25 - 0.5 * y * d);
	} else {
		float pulsa = 0.88 + 0.12 * sin(TIME * 6.0 + sorte * 40.0) * sin(TIME * 3.7 + sorte * 17.0);
		float f = max(1.0 - r, 0.0);
		luz = cor.a * f * f * pulsa;
		c = mix(vec3(1.0, 0.56, 0.2), vec3(0.12, 0.62, 0.42), lugar_tomado);
	}
	ALBEDO = c * (a + luz);
	ALPHA = a;
}
