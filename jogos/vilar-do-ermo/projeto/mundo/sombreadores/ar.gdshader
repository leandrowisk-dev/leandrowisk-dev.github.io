shader_type spatial;
render_mode unshaded, blend_premul_alpha, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// O ar, tudo num desenho: bruma rasteira, folhas ao vento, pó, feixes de luz, chamas e o clarão das velas.
// UV = canto em metros, UV2 = (tipo, sorte). Ninguém anda no processador: tudo se move por TIME.
#include "comum.gdshaderinc"
uniform float bruma_no_ar = 0.0;   // quanta bruma solta e quantas folhas há neste sítio
uniform float folhas_no_ar = 0.0;
uniform vec3 cor_da_folha = vec3(1.0);
uniform vec3 cor_da_bruma = vec3(0.4, 0.45, 0.5);
uniform vec3 cor_do_feixe = vec3(1.0, 0.75, 0.42);
varying flat float tipo;
varying flat float sorte;
varying vec2 canto;
varying vec2 chao;
varying vec4 cor;
varying flat float dele;  // aqui já é terra tomada

const float BRUMA = 0.0;
const float FOLHA = 1.0;
const float PO = 2.0;
const float FEIXE = 3.0;
const float CHAMA = 4.0;
const float CLARAO = 5.0;
const float BRUMA_SOLTA = 6.0;
const float FOGO = 7.0;     // tocha, fogueira, fornalha: UV é meia largura e altura
const float FAGULHA = 8.0;  // sobe do lume e apaga-se
const vec3 CAIXA = vec3(26.0, 4.5, 26.0);

void vertex() {
	tipo = UV2.x;
	sorte = UV2.y;
	canto = sign(UV);
	cor = COLOR;
	vec3 p = VERTEX;
	vec3 direita = INV_VIEW_MATRIX[0].xyz;
	vec3 cima = INV_VIEW_MATRIX[1].xyz;
	vec2 ali = tipo > 0.5 && tipo < 2.5 || tipo > 5.5 && tipo < 6.5 ? clareira.xy : p.xz;
	dele = smoothstep(0.3, 0.6, mancha_de(textureLod(mancha, na_mancha(ali), 0.0), ali));
	if (tipo > 7.5) {
		float vida = fract(TIME * (0.32 + 0.3 * sorte) + sorte * 7.0);
		float sobe = vida * (0.9 + 1.3 * fract(sorte * 13.0)) * cor.b * 3.0;
		p += direita * (UV.x + (0.1 + 0.3 * vida) * cor.b * sin(TIME * 2.3 + sorte * 60.0) + (sorte - 0.5) * 0.9 * cor.b) + cima * UV.y + vec3(0.0, sobe, 0.0);
		cor.a *= smoothstep(0.0, 0.1, vida) * smoothstep(1.0, 0.35, vida);
	} else if (tipo > 6.5) {
		p += direita * UV.x + vec3(0.0, UV.y, 0.0);
	} else if (tipo > 5.5) {  // manchas de bruma que se repetem à volta dele, presas ao chão
		vec3 q = p + vec3(0.22, 0.0, -0.13) * TIME;
		q.xz = mod(q.xz - clareira.xy, CAIXA.xz) - CAIXA.xz * 0.5;
		vec2 beira = CAIXA.xz * 0.5 - abs(q.xz);
		cor.a *= bruma_no_ar * smoothstep(0.0, 4.0, min(beira.x, beira.y)) * smoothstep(1.5, 6.0, length(q.xz));
		p = vec3(q.x + clareira.x + UV.x, 0.22 + 0.3 * sorte, q.z + clareira.y + UV.y);
	} else if (tipo < 0.5 || tipo > 4.5) {
		p += vec3(UV.x, 0.0, UV.y);
	} else if (tipo < 2.5) {
		bool folha = tipo < 1.5;
		vec3 vai = folha ? vec3(0.95, -0.34, -0.5) * (0.7 + 0.6 * sorte) : vec3(0.16, 0.05, -0.1);
		vai = mix(vai, vec3(0.12, 0.42, -0.08) * (0.6 + 0.8 * sorte), dele);  // tomado: a cinza sobe
		vec3 q = p + vai * TIME + vec3(sin(TIME * 0.9 + sorte * 40.0), 0.25 * sin(TIME * 1.7 + sorte * 70.0), cos(TIME * 0.7 + sorte * 55.0)) * 0.45;
		q = mod(q - vec3(clareira.x, 0.0, clareira.y), CAIXA);
		vec3 beira = min(q, CAIXA - q);
		cor.a *= smoothstep(0.0, 0.6, min(beira.x, min(beira.y * 2.0, beira.z)));
		if (folha) cor *= vec4(cor_da_folha, step(sorte, folhas_no_ar));
		p = q - vec3(CAIXA.x * 0.5, 0.0, CAIXA.z * 0.5) + vec3(clareira.x, 0.03, clareira.y);
		float g = TIME * (1.0 + 2.0 * sorte) + sorte * 30.0;
		vec2 u = folha ? UV * vec2(1.0, 0.25 + 0.75 * abs(sin(g))) : UV;
		u = mat2(vec2(cos(g * 0.6), sin(g * 0.6)), vec2(-sin(g * 0.6), cos(g * 0.6))) * u;
		p += (direita * u.x + cima * u.y) * (folha ? mix(1.0, 0.45, dele) : 1.0);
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
	if (tipo > 7.5) {
		luz = cor.a * smoothstep(1.0, 0.2, r);
		c = vec3(1.3, 0.55, 0.16);
	} else if (tipo > 6.5) {
		// labareda: duas camadas de ruído a subir, roídas pela altura; do branco do pé ao vermelho das pontas
		float y = canto.y * 0.5 + 0.5;
		vec2 q = vec2(canto.x, y);
		float escala = cor.a;  // metros de largura: o grão da labareda é sempre do mesmo tamanho
		float n1 = texture(misturas, vec2(q.x * 0.2 * escala + sorte * 3.1, y * 0.17 * escala - TIME * 0.34 + sorte)).g;
		float n2 = texture(misturas, vec2(q.x * 0.46 * escala - sorte * 1.7 + TIME * 0.03, y * 0.3 * escala - TIME * 0.62)).b;
		float n = n1 * 0.62 + n2 * 0.38;
		float x = q.x + (n1 - 0.5) * 1.5 * y + 0.12 * y * sin(TIME * 3.1 + sorte * 30.0);
		float corpo = 1.0 - abs(x) / (0.8 * (1.0 - 0.72 * y * y) * smoothstep(-0.12, 0.2, y));
		float f = corpo * 0.95 + (n - 0.5) * (0.7 + 2.4 * y) - 1.15 * y * y + 0.06;
		f *= smoothstep(1.0, 0.72, abs(canto.x)) * smoothstep(1.0, 0.8, y);
		float acesa = smoothstep(0.05, 0.3, f);
		float miolo = smoothstep(0.3, 1.0, f) * (1.0 - 0.7 * y) * (0.55 + 0.9 * n2);
		c = mix(vec3(0.62, 0.075, 0.012), vec3(1.15, 0.42, 0.06), smoothstep(0.05, 0.42, f));
		c = mix(c, vec3(1.35, 0.95, 0.42), miolo);
		c *= 0.72 + 0.56 * n1;
		luz = acesa * 0.9;
		a = acesa * 0.45;
	} else if (tipo < 0.5 || tipo > 5.5) {
		float n = texture(misturas, chao * 0.05 + vec2(TIME * 0.011, -TIME * 0.007) + sorte).g;
		n *= texture(misturas, chao * 0.021 + vec2(-TIME * 0.006, TIME * 0.004)).r * 1.8;
		a = cor.a * smoothstep(0.28, 0.72, n) * smoothstep(1.0, 0.25, r);
		c = cor_da_bruma;
	} else if (tipo < 1.5) {
		a = cor.a * step(abs(canto.y), (1.0 - canto.x * canto.x) * (0.75 - 0.3 * canto.x));
		c = mix(c, vec3(0.1, 0.12, 0.12), dele) * (canto.y > 0.0 ? 1.0 : 0.7);
	} else if (tipo < 2.5) {
		luz = cor.a * smoothstep(1.0, 0.1, r);
		c = cor_do_feixe;
	} else if (tipo < 3.5) {
		float pulsa = 0.75 + 0.25 * sin(TIME * 0.5 + sorte * 20.0);
		float lado = 1.0 - canto.x * canto.x;
		float ao_longo = smoothstep(-1.0, -0.35, canto.y) * smoothstep(1.0, 0.1, canto.y);
		luz = cor.a * lado * lado * ao_longo * pulsa;
		c = cor_do_feixe * cor.rgb;
	} else if (tipo < 4.5) {
		float y = canto.y * 0.5 + 0.5;
		float larg = 0.95 * sqrt(max(y, 0.0)) * (1.0 - y) * 2.3;
		float d = abs(canto.x) / max(larg, 0.01);
		luz = smoothstep(1.0, 0.5, d);
		a = luz * 0.6;
		c = mix(vec3(1.0, 0.72, 0.3), vec3(1.0, 0.5, 0.2), dele) * (1.25 - 0.5 * y * d);
	} else {
		float pulsa = 0.88 + 0.12 * sin(TIME * 6.0 + sorte * 40.0) * sin(TIME * 3.7 + sorte * 17.0);
		float f = max(1.0 - r, 0.0);
		luz = cor.a * f * f * pulsa;
		c = mix(vec3(1.0, 0.56, 0.2), vec3(0.95, 0.4, 0.14), dele);  // o lume é a única cor quente que lhe resta
	}
	ALBEDO = c * (a + luz);
	ALPHA = a;
}
