class_name ElementosAVista
extends MultiMeshInstance3D
## Fogo e frio que se veem: línguas de fogo em quem arde, cristais em quem está lento e, na ponta da arma dele, o elemento dela.
## A forma diz o elemento, não só a cor. Tudo num desenho só, por mais gente que haja.

const CABEM := 240
const FOGO := 0.0
const FRIO := 1.0

## As velas do Ofício de trevas vão no mesmo desenho.
var trevas := TrevasAVista.new()
## E tudo o que as habilidades de frio, de vela e o Tenebrário mostram.
var habilidades := HabilidadesAVista.new()

var frade: Lutador
var ensaio := false
var _gente: Dictionary = {}
static var _tinta: ShaderMaterial


func _ready() -> void:
	if _tinta == null:
		var s := Shader.new()
		s.code = """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
varying flat vec4 qual;
void vertex() {
	qual = INSTANCE_CUSTOM;
	if ((qual.x > 2.5 && qual.x < 5.5) || (qual.x > 10.5 && qual.x < 11.5) || qual.x > 13.5) {  // o raio, a luz, a queimadura, a onda e o leque no chão: deitados
		VERTEX = vec3(VERTEX.x, 0.0, VERTEX.y - 0.5);
		MODELVIEW_MATRIX = VIEW_MATRIX * MODEL_MATRIX;
		MODELVIEW_MATRIX[3].z += 0.12 + 0.03 * min(qual.x - 3.0, 3.0);
	} else {
	if ((qual.x > 9.5 && qual.x < 10.5) || (qual.x > 11.5 && qual.x < 12.5)) {  // risco e caco: tombados
		vec2 g = VERTEX.xy - vec2(0.0, 0.5);
		VERTEX.xy = vec2(cos(qual.y) * g.x - sin(qual.y) * g.y, sin(qual.y) * g.x + cos(qual.y) * g.y) + vec2(0.0, 0.5);
	}
	mat4 vira = mat4(INV_VIEW_MATRIX[0], vec4(0.0, 1.0, 0.0, 0.0), INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
	vira[0] *= length(MODEL_MATRIX[0].xyz);
	vira[1] *= length(MODEL_MATRIX[1].xyz);
	MODELVIEW_MATRIX = VIEW_MATRIX * vira;
	MODELVIEW_MATRIX[3].z += qual.x > 1.5 ? 0.05 : 0.8;
	}
}
float lingua(vec2 p, float x, float alto, float grossa, float fase) {
	float y = clamp(p.y / alto, 0.0, 1.0);
	float torce = sin(TIME * 7.0 + fase + y * 4.0) * 0.13 * y;
	float meia = grossa * (1.0 - y) * (0.55 + 0.9 * sqrt(y + 0.05));
	return p.y > alto ? -1.0 : 1.0 - abs(p.x - x - torce) / max(meia, 0.001);
}
float cristal(vec2 p, float x, float alto, float grossa, float deita) {
	float y = clamp(p.y / alto, 0.0, 1.0);
	float meia = grossa * min((1.0 - y) * 1.7, 1.0);
	return p.y > alto ? -1.0 : 1.0 - abs(p.x - x - deita * y) / max(meia, 0.001);
}
float grao(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	vec4 h = fract(sin(vec4(dot(i, vec2(12.7, 31.1)), dot(i + vec2(1.0, 0.0), vec2(12.7, 31.1)), dot(i + vec2(0.0, 1.0), vec2(12.7, 31.1)), dot(i + vec2(1.0), vec2(12.7, 31.1)))) * 437.58);
	return mix(mix(h.x, h.y, f.x), mix(h.z, h.w, f.x), f.y);
}
vec3 brasa(float q) {  // de vermelho fundo a quase branco
	return mix(mix(vec3(0.72, 0.09, 0.01), vec3(1.0, 0.40, 0.05), smoothstep(0.0, 0.4, q)), vec3(1.0, 0.80, 0.30), smoothstep(0.45, 1.15, q));
}
void fragment() {
	vec2 p = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y);
	float d;
	vec3 dentro; vec3 borda;
	if (qual.x < 0.5) {
		float pulo = 0.1 * sin(TIME * 9.0 + qual.y);
		d = max(max(lingua(p, -0.42, 0.66 - pulo, 0.34, qual.y), lingua(p, 0.42, 0.6 + pulo, 0.34, qual.y + 2.0)), lingua(p, 0.0, 0.92 + pulo * 0.5, 0.42, qual.y + 4.0));
		dentro = mix(vec3(1.0, 0.94, 0.74), vec3(1.0, 0.72, 0.22), p.y); borda = vec3(0.92, 0.30, 0.08);
	} else if (qual.x > 13.5) {  // o raio da Corrente: uma linha quebrada, com farpas. y = semente, w = comprido (m)
		float em = p.y * qual.w * 2.2;
		float passo = floor(em);
		float x0 = (fract(sin(passo * 12.99 + qual.y) * 437.5) - 0.5) * 0.9;
		float x1 = (fract(sin((passo + 1.0) * 12.99 + qual.y) * 437.5) - 0.5) * 0.9;
		float pontas = smoothstep(0.0, 0.12, p.y) * (1.0 - smoothstep(0.88, 1.0, p.y));
		float t = fract(em);
		float fio = abs(p.x - mix(x0, x1, t) * pontas);
		float farpa = abs(p.x - x0 * pontas - (x0 > 0.0 ? 1.0 : -1.0) * t * 0.55) + step(0.75, t) * 9.0 + step(0.12, abs(x0) * -1.0 + 0.3) * 9.0;
		float miolo = max(1.0 - smoothstep(0.05, 0.11, fio), (1.0 - smoothstep(0.02, 0.06, farpa)) * 0.8);
		float halo = 1.0 - smoothstep(0.08, 0.42, fio);
		ALBEDO = mix(vec3(0.42, 0.22, 0.95), vec3(1.0, 0.98, 1.0), miolo);
		ALPHA = clamp(miolo + halo * 0.6, 0.0, 1.0) * qual.z;
	} else if (qual.x > 12.5) {  // o fumo de uma chama que se apagou: um rolo que sobe e se abre
		vec2 v = vec2(p.x + (grao(vec2(p.y * 3.0 - TIME * 1.6, qual.y)) - 0.5) * 0.9 * p.y, p.y);
		float meia = 0.14 + 0.5 * p.y;
		float q = 1.0 - abs(v.x) / meia;
		float n = grao(vec2(v.x * 3.0 + qual.y, p.y * 4.0 - TIME * 2.4));
		vec3 escuro = mix(vec3(0.16, 0.15, 0.17), vec3(0.62, 0.6, 0.62), n * 0.8 + 0.2 * q);
		ALBEDO = mix(mix(vec3(0.5, 0.5, 0.53), vec3(0.93, 0.93, 0.95), n * 0.8 + 0.2 * q), escuro, qual.w);  // w = 0: o fumo claro do Apagar
		ALPHA = smoothstep(0.0, 0.5, q + (n - 0.5) * 0.7) * smoothstep(0.0, 0.1, p.y) * (1.0 - smoothstep(0.55, 1.0, p.y)) * qual.z * 0.85;
	} else if (qual.x > 11.5) {  // caco: um triângulo de gelo, ou uma lasca de osso (w = 1)
		float meia = 0.42 * (1.0 - p.y) * smoothstep(0.0, 0.25, p.y);
		float q = 1.0 - abs(p.x) / max(meia, 0.001);
		vec3 gelo = p.x > 0.0 ? vec3(0.98, 1.0, 1.0) : vec3(0.5, 0.74, 1.0);
		vec3 osso = p.x > 0.0 ? vec3(1.0, 0.97, 0.86) : vec3(0.72, 0.66, 0.52);
		ALBEDO = mix(gelo, osso, qual.w);
		ALPHA = smoothstep(0.0, 0.12, q) * step(0.02, meia) * qual.z;
	} else if (qual.x > 10.5) {  // o sopro no chão: um leque de frio que corre para a frente. y = até onde já foi, w = cosseno da meia abertura
		vec2 v = vec2(p.x, p.y * 2.0 - 1.0);  // a frente dele (+Z) é v.y para cima
		float r = length(v);
		float a = v.y / max(r, 0.001);
		float dentro_dele = smoothstep(qual.w, qual.w + 0.05, a) * (1.0 - smoothstep(qual.y - 0.02, qual.y, r)) * smoothstep(0.06, 0.16, r);
		float ang = atan(v.x, v.y);
		float raias = grao(vec2(ang * 13.0, r * 3.0 - TIME * 5.0));
		float frente = smoothstep(qual.y - 0.22, qual.y - 0.03, r);
		float beira = 1.0 - smoothstep(qual.w, qual.w + 0.12, a);
		float luz = max(max(smoothstep(0.42, 0.8, raias) * 0.8, frente), beira * 0.8);
		ALBEDO = qual.z < 0.0 ? brasa(0.5 + luz * 0.6) : mix(vec3(0.16, 0.45, 0.92), vec3(0.8, 0.95, 1.0), luz);  // força negativa: de brasa
		ALPHA = dentro_dele * ((qual.z < 0.0 ? 0.06 : 0.34) + 0.6 * luz) * abs(qual.z);  // o de brasa é só línguas e frente: chão vermelho cheio é aviso de inimigo
	} else if (qual.x > 9.5) {  // risco claro que atravessa quem sangra
		float meia = 0.075 * (1.0 - pow(abs(p.y * 2.0 - 1.0), 2.0));
		float q = 1.0 - abs(p.x) / max(meia, 0.001);
		ALBEDO = vec3(1.0, 0.99, 0.94);
		ALPHA = smoothstep(0.0, 0.35, q) * qual.z;
	} else if (qual.x > 8.5) {  // lascas brancas e pó que caem dele: z = quantas
		ALPHA = 0.0;
		ALBEDO = vec3(1.0, 0.98, 0.9);
		for (int i = 0; i < 9; i++) {
			float s = fract(sin(float(i) * 12.99 + qual.y) * 437.5);
			float s2 = fract(s * 91.7);
			if (s2 > qual.z) continue;
			float t = fract(TIME * (0.8 + 0.5 * s) + s * 7.0);
			vec2 em = vec2((s - 0.5) * (0.9 + 0.9 * t), 0.78 - 0.76 * t * t - 0.05 * s2);
			vec2 g = p - em;
			float vira = s * 9.0 + TIME * (4.0 + 5.0 * s2);
			g = vec2(cos(vira) * g.x - sin(vira) * g.y * 1.9, sin(vira) * g.x + cos(vira) * g.y * 1.9);
			float lasca = 1.0 - (abs(g.x) * 2.6 + abs(g.y)) / 0.17;
			ALPHA = max(ALPHA, smoothstep(0.0, 0.2, lasca) * (1.0 - smoothstep(0.8, 1.0, t)));
		}
		float po = grao(vec2(p.x * 7.0 + qual.y, p.y * 5.0 + TIME * 3.0)) * (1.0 - abs(p.x) * 1.6) * (0.8 - p.y);
		ALPHA = max(ALPHA, smoothstep(0.3, 0.7, po) * 0.55 * qual.z);
	} else if (qual.x > 7.5) {  // a casca de gelo: um bloco facetado em volta dele. z = quanto já fechou, w = quase a partir
		float alto = p.x < -0.2 ? 0.86 + p.x * 0.25 : (p.x < 0.35 ? 1.0 - abs(p.x - 0.1) * 0.35 : 0.98 - p.x * 0.3);
		float meia = 0.86 - 0.16 * abs(p.y - 0.4);
		float bordo = min(min((meia - abs(p.x)) * 1.0, (alto - p.y) * 1.6), (p.y + 0.02) * 2.0);
		float veia = min(min(abs(p.x + 0.34 - p.y * 0.22), abs(p.x - 0.42 + p.y * 0.12)), abs(p.y - 0.62 - p.x * 0.3) + step(0.42, abs(p.x)) * 9.0);
		float linha = max(1.0 - smoothstep(0.0, 0.1, bordo), 1.0 - smoothstep(0.015, 0.05, veia));
		float lado = p.x + 0.34 - p.y * 0.22 < 0.0 ? 0.34 : (p.x - 0.42 + p.y * 0.12 > 0.0 ? 0.18 : 0.8);
		float brilho = smoothstep(0.02, 0.0, abs(fract(p.x * 0.7 + p.y * 0.9 + 0.2) - 0.5) - 0.06) * 0.4;
		float racha = qual.w * (1.0 - smoothstep(0.0, 0.05, abs(grao(p * vec2(4.0, 7.0)) - 0.5)));
		ALBEDO = mix(mix(vec3(0.35, 0.6, 0.93), vec3(0.8, 0.92, 1.0), lado), vec3(1.0), clamp(linha + brilho + racha, 0.0, 1.0));
		ALPHA = smoothstep(0.0, 0.02, bordo) * clamp(0.42 + 0.14 * lado + linha * 0.55 + brilho * 0.4 + racha * 0.5, 0.0, 0.97) * step(p.y, qual.z);
	} else if (qual.x > 6.5) {  // brasa que sobe; com w, pingo de cera
		float r = length(UV * 2.0 - 1.0);
		ALBEDO = mix(brasa(1.15 - r * 0.9), vec3(1.0, 0.93, 0.78), qual.w);
		ALPHA = (1.0 - smoothstep(0.55, 1.0, r)) * qual.z;
	} else if (qual.x > 5.5) {  // coluna de chamas: z apaga-a por rasgões, de cima para baixo
		float q = grao(vec2(p.x * 1.7 + qual.y, p.y * 2.6 - TIME * 5.0)) * 0.65 + grao(vec2(p.x * 4.1 - qual.y, p.y * 6.0 - TIME * 8.5)) * 0.35;
		float meia = mix(0.78, 0.16, pow(p.y, 1.3)) * (0.7 + 0.3 * smoothstep(0.0, 0.16, p.y));
		float q2 = 1.0 - abs(p.x + (q - 0.5) * 0.75 * p.y) / meia;
		float calor = q2 * 1.15 + (q - 0.5) * 1.1 - p.y * 0.5 - (1.0 - qual.z) * (0.35 + 0.9 * p.y + 0.4 * q);
		ALBEDO = brasa(calor * 1.25);
		ALPHA = smoothstep(0.0, 0.34, calor) * smoothstep(0.0, 0.14, p.y) * 0.95 * smoothstep(0.0, 0.12, qual.z);
	} else if (qual.x > 4.5) {  // a onda: beira acesa e o calor atrás dela
		vec2 v = UV * 2.0 - 1.0;
		float r = length(v) + (grao(v * 9.0 + qual.y) - 0.5) * 0.07;
		float beira = smoothstep(0.72, 0.9, r) * (1.0 - smoothstep(0.92, 0.98, r));
		float atras = smoothstep(0.25, 0.9, r) * (1.0 - smoothstep(0.9, 0.96, r)) * 0.6;
		float cinza = smoothstep(0.3, 0.74, r) * (1.0 - smoothstep(0.76, 0.97, r)) * (0.45 + 0.75 * grao(v / max(r, 0.01) * 6.0 + r * 5.0 + TIME * 4.0));  // w = 0: cinza que se recolhe, sem beira nem lume
		ALBEDO = mix(vec3(0.66, 0.66, 0.69), brasa(beira * 0.9 + 0.15), qual.w);
		ALPHA = mix(cinza * 0.8, max(beira, atras), qual.w) * qual.z;
	} else if (qual.x > 3.5) {  // o chão queimado: z = calor que ainda tem, w = quanto se vê
		vec2 v = UV * 2.0 - 1.0;
		float g = grao(v * 6.0 + 3.0);
		float r = length(v) + (g - 0.5) * 0.28;
		float veio = (1.0 - smoothstep(0.0, 0.055, abs(grao(v * 8.0 + 11.0 + g) - 0.5))) * smoothstep(0.25, 0.7, grao(v * 13.0));
		float aceso = max(veio, smoothstep(0.72, 0.9, r) * (0.25 + 0.6 * g)) * qual.z;
		ALBEDO = mix(vec3(0.035, 0.028, 0.026), brasa(aceso), smoothstep(0.05, 0.4, aceso));
		ALPHA = (1.0 - smoothstep(0.8, 0.96, r)) * qual.w * (0.4 + 0.25 * g + 0.35 * aceso);
	} else if (qual.x > 2.5) {
		float r = length(UV * 2.0 - 1.0);
		float beira = smoothstep(0.86, 0.95, r) * (1.0 - smoothstep(0.96, 1.0, r));
		float luz = (1.0 - smoothstep(0.0, 1.0, r)) * 0.55;
		ALBEDO = mix(vec3(1.0, 0.42, 0.1), vec3(1.0, 0.86, 0.55), clamp(luz * qual.z + beira * 0.3, 0.0, 1.0));
		ALPHA = clamp((luz * (0.92 + 0.08 * sin(TIME * 11.0)) + beira * 0.75) * qual.z, 0.0, 0.95);
	} else if (qual.x > 1.5) {
		float cera = step(abs(p.x), 0.2) * step(p.y, 0.46);
		float fogo = lingua(p - vec2(0.0, 0.42), 0.0, 0.56 + 0.05 * sin(TIME * 10.0 + qual.y), 0.44, qual.y) * step(0.42, p.y) * step(0.02, qual.z);
		float halo = (1.0 - smoothstep(0.0, 0.42, length((p - vec2(0.0, 0.6)) * vec2(0.5, 1.0)))) * 0.45 * qual.z;
		float chama = smoothstep(0.0, 0.12, fogo) * qual.z;
		vec3 da_chama = mix(vec3(1.0, 0.45, 0.1), vec3(1.0, 0.95, 0.75), smoothstep(0.15, 0.55, fogo));
		vec3 da_cera = mix(vec3(0.34, 0.32, 0.33), vec3(1.0, 0.86, 0.62), qual.z * (0.55 + p.y)) * (1.0 - 0.35 * smoothstep(0.08, 0.2, abs(p.x)));
		ALBEDO = mix(mix(vec3(1.0, 0.55, 0.18), da_cera, cera), da_chama, chama);
		ALPHA = max(max(cera, chama), halo);
	} else {
		d = max(max(cristal(p, -0.45, 0.62, 0.17, -0.3), cristal(p, 0.45, 0.56, 0.17, 0.3)), max(cristal(p, -0.12, 0.95, 0.2, -0.05), cristal(p, 0.2, 0.74, 0.17, 0.12)));
		dentro = vec3(0.95, 0.98, 1.0); borda = vec3(0.42, 0.66, 0.98);
	}
	if (qual.x < 1.5) {
		ALBEDO = mix(borda, dentro, smoothstep(0.18, 0.5, d));
		ALPHA = smoothstep(0.0, 0.1, d) * 0.92 * smoothstep(0.0, qual.x < 0.5 ? 0.14 : 0.12, p.y);
	}
}
"""
		_tinta = ShaderMaterial.new()
		_tinta.shader = s
	var q := QuadMesh.new()
	q.size = Vector2.ONE
	q.center_offset = Vector3(0, 0.5, 0)
	var m := MultiMesh.new()
	m.transform_format = MultiMesh.TRANSFORM_3D
	m.use_custom_data = true
	m.mesh = q
	m.instance_count = CABEM
	m.visible_instance_count = 0
	multimesh = m
	material_override = _tinta
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	extra_cull_margin = 500.0
	add_child(trevas)
	add_child(habilidades)
	process_priority = 12  # depois da pose e do rastro
	Eventos.estado_pegou.connect(func(quem: Node3D, _e: String) -> void: _gente[quem.get_instance_id()] = weakref(quem))
	Eventos.partida_comecou.connect(func(_c: int, _m: int) -> void: _gente.clear())


## Uma chama e um cristal, na tela de carregamento.
func ensaiar(onde: Vector3) -> void:
	ensaio = true
	_por(0, onde, 1.0, 1.0, FOGO)
	_por(1, onde + Vector3(0.6, 0, 0), 1.0, 0.6, FRIO)
	_por(2, onde, 0.6, 1.1, TrevasAVista.VELA)
	_por(3, onde, 2.0, 1.0, TrevasAVista.CHAO)
	_por(4, onde, 2.0, 1.0, TrevasAVista.QUEIMADO)
	_por(5, onde, 2.0, 1.0, TrevasAVista.ONDA)
	_por(6, onde, 1.0, 2.0, TrevasAVista.COLUNA)
	_por(7, onde + Vector3(0, 1, 0), 0.2, 0.2, TrevasAVista.FAGULHA)
	for i in range(8, 15):  # as formas de HabilidadesAVista, uma de cada
		_por(i, onde, 1.0, 1.6, float(i), 0.5)
	multimesh.visible_instance_count = 15
	show()


func descansar() -> void:
	ensaio = false
	multimesh.visible_instance_count = 0


func _por(i: int, onde: Vector3, largo: float, alto: float, forma: float, fase := i * 1.7, forca := 1.0, mais := 1.0, virado := 0.0) -> void:
	var deitado := forma >= TrevasAVista.CHAO and forma <= TrevasAVista.ONDA or forma == HabilidadesAVista.LEQUE
	var comprido := alto if forma == HabilidadesAVista.RAIO else largo
	multimesh.set_instance_transform(i, Transform3D(Basis(Vector3.UP, virado) * Basis.from_scale(Vector3(largo, alto, comprido if deitado else 1.0)), onde))
	multimesh.set_instance_custom_data(i, Color(forma, fase, forca, mais))


func _process(delta: float) -> void:
	if ensaio:
		return
	var n := 0
	trevas.passo(delta)
	for p in trevas.pecas():  # primeiro: a luz do chão fica por baixo de quem arde
		if n < CABEM - 2:
			_por(n, p[0], (p[1] as Vector2).x, (p[1] as Vector2).y, p[2], p[3], p[4], p[5] if p.size() > 5 else 1.0)
			n += 1
	habilidades.passo(delta)
	for p in habilidades.pecas():
		if n < CABEM - 30:  # quem arde ou está lento tem sempre lugar
			_por(n, p[0], (p[1] as Vector2).x, (p[1] as Vector2).y, p[2], p[3], p[4], p[5] if p.size() > 5 else 1.0, p[6] if p.size() > 6 else 0.0)
			n += 1
	if frade is Frade and is_instance_valid(frade) and frade.vivo():
		var e := (frade as Frade).comando.heroi.elemento_da_arma()
		if e != "" and (frade as Frade).velas_acesas == 0:
			_por(n, (frade as Frade).ponto("cajado") - Vector3(0, 0.12, 0), 0.4, 0.62 if e == "fogo" else 0.46, FOGO if e == "fogo" else FRIO)
			n += 1
	for id: int in _gente.keys():
		var c: Campones = (_gente[id] as WeakRef).get_ref()
		if c == null or not c.vivo() or not c.is_inside_tree() or c.estados.vazio():
			_gente.erase(id)
			continue
		if c.estados.esta("queimadura") and n < CABEM:
			_por(n, c.global_position + Vector3(0, 0.12, 0), 0.8, 1.25, FOGO)
			n += 1
		if c.estados.esta("lentidao") and n < CABEM:
			_por(n, c.global_position + Vector3(0, 0.02, 0), 1.15, 0.62, FRIO)
			n += 1
		if c.estados.esta("congelamento") and n < CABEM:
			var resta := c.estados.resta("congelamento")
			_por(n, c.global_position + Vector3(0, -0.02, 0), 1.35 * c.ator.scale.x, 2.1 * c.ator.scale.x, HabilidadesAVista.GELO, 0.0, 1.0, clampf(1.0 - resta / 0.45, 0.0, 1.0))
			n += 1
		if c.estados.esta("sangramento") and n < CABEM:
			_por(n, c.global_position + Vector3(0, 0.05, 0), 1.3, 1.75, HabilidadesAVista.LASCAS, float(id % 97), 1.0 if c.a_mexer() else 0.5)
			n += 1
	multimesh.visible_instance_count = n
	visible = n > 0
