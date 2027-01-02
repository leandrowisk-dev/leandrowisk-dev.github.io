// O que chão, casas e folhagem têm em comum: a mancha da corrupção, a cor do sítio e as imagens de relevo.
uniform sampler2D mancha : filter_linear, repeat_disable;  // r = quanto tomou, g = janelas apagadas, b = evento de agora, a = rasto do último
uniform vec4 mundo = vec4(0.0, 0.0, 400.0, 260.0);  // canto (x, avanço) e tamanho cobertos pela mancha

// Paleta do evento e do rasto (eventos.json). Trocar de evento é trocar estes números; tudo a zero, o mundo é o de sempre.
uniform vec4 ev_chao;    // cor do chão, e quanto tinge
uniform vec4 ev_brilho;  // cor do brilho, e a pressa do pulso
uniform vec4 ev_mais;    // (nada), apaga as janelas livres, despe as copas, acende as janelas dele
uniform vec4 ev_cresce;  // até onde já chegou (0 a 1), e quanto a borda é dura
uniform vec4 ra_chao;    // cor do rasto, e quanto tinge
uniform float ra_mancha; // o rasto conta como terra tomada

// A cor do sítio onde ele está (`LuzDoLugar`): o que é escuro puxa para uma, o que é claro para a outra.
uniform vec3 tom_sombra = vec3(1.0);
uniform vec3 tom_luz = vec3(1.0);
uniform vec4 lugar_aqui = vec4(0.0, 0.0, 0.0, 1.0);  // lugar do campo mais perto: centro (x, z), raio e borda
uniform float lugar_tomado = 0.0;  // esse lugar já é dele: tudo ali se lê como terra tomada
uniform vec4 clareira = vec4(0.0, 0.0, 7.0, 0.0);  // à volta do Venâncio: onde (x, z), até onde, e quanto o mundo clareia

uniform sampler2D misturas : filter_linear_mipmap, repeat_enable;  // ruído: manchas largas, médias e miúdas
uniform sampler2DArray relevo : filter_linear_mipmap, repeat_enable;  // r e b = inclinação, g = claro e escuro

vec2 na_mancha(vec2 xz) {
	return vec2(xz.x - mundo.x, -xz.y - mundo.y) / mundo.zw;
}

// O evento sai do meio para fora: o canal guarda a distância, e a paleta diz até onde.
float do_evento(vec4 m) {
	return clamp((m.b - 1.0 + ev_cresce.x) * ev_cresce.y, 0.0, 1.0);
}

float mancha_de(vec4 m, vec2 xz) {
	float ali = lugar_tomado * (1.0 - smoothstep(lugar_aqui.z, lugar_aqui.z + lugar_aqui.w, distance(xz, lugar_aqui.xy)));
	return max(max(m.r, m.a * ra_mancha), ali);
}

// Avança comendo pelos veios da terra, e não como um círculo liso.
float tomado(float quanto, float grao) {
	return smoothstep(grao - 0.16, grao + 0.16, quanto * 1.5 - 0.2);
}

vec3 cinzas(vec3 cor, vec3 tom, float forca) {
	float luz = dot(cor, vec3(0.3, 0.59, 0.11));
	return mix(cor, tom * (0.14 + luz * 2.5), forca);
}

// A luz dos efeitos (`LumesNoMundo`): onde e 1/raio², e a cor vezes a força.
uniform vec4 lume[4];
uniform vec4 lume_cor[4];

vec3 dos_lumes(vec2 xz) {
	vec3 s = vec3(0.0);
	for (int i = 0; i < 4; i++) {
		vec2 d = xz - lume[i].xz;
		float a = max(1.0 - dot(d, d) * lume[i].w, 0.0);
		s += lume_cor[i].rgb * a * a;
	}
	return s;
}

// Dentro de uma galeria (`LuzDaGaleria`): a claridade pintada, vista de cima. Fora dela a janela é zero e não se lê nada.
uniform sampler2D galeria : filter_linear, repeat_disable;  // rgb = raiz da luz, a = onde há musgo
uniform vec4 galeria_janela = vec4(0.0);

vec4 luz_de_dentro(vec2 xz) {
	if (galeria_janela.z <= 0.0) return vec4(1.0);
	vec4 d = textureLod(galeria, vec2(xz.x - galeria_janela.x, -xz.y - galeria_janela.y) / galeria_janela.zw, 0.0);
	d.rgb *= d.rgb * 3.0;
	// o que é quente treme, cada sítio por si
	float quente = clamp((d.r - d.b) * 1.2, 0.0, 1.0);
	d.rgb *= 1.0 + 0.09 * quente * sin(TIME * 7.3 + xz.x * 0.7) * sin(TIME * 4.1 + xz.y * 0.9);
	return d;
}

vec3 no_tom_de(vec3 c, vec2 xz, vec3 luz) {
	c *= mix(tom_sombra, tom_luz, smoothstep(0.04, 0.34, dot(c, vec3(0.3, 0.59, 0.11))));
	// o granito e a cal ao sol: acima disto a cor sobe a menos de metade, para o cruzeiro não rebentar em branco ao lado das figuras
	float l = dot(c, vec3(0.3, 0.59, 0.11));
	c *= l > 0.3 ? (0.3 + (l - 0.3) * 0.38) / l : 1.0;
	return c * (luz + clareira.w * smoothstep(clareira.z, 0.8, distance(xz, clareira.xy)) + 1.15 * dos_lumes(xz));
}

vec3 no_tom(vec3 c, vec2 xz) {
	return no_tom_de(c, xz, luz_de_dentro(xz).rgb);
}
