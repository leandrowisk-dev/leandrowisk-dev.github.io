class_name ElementosAVista
extends MultiMeshInstance3D
## Fogo e frio que se veem: línguas de fogo em quem arde, cristais em quem está lento e, na ponta da arma dele, o elemento dela.
## A forma diz o elemento, não só a cor. Tudo num desenho só, por mais gente que haja.

const CABEM := 40
const FOGO := 0.0
const FRIO := 1.0

## As velas do Ofício de trevas vão no mesmo desenho.
var trevas := TrevasAVista.new()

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
varying flat vec3 qual;
void vertex() {
	qual = INSTANCE_CUSTOM.xyz;
	if (qual.x > 2.5) {  // a luz no chão: deitada
		VERTEX = vec3(VERTEX.x, 0.0, VERTEX.y - 0.5);
		MODELVIEW_MATRIX = VIEW_MATRIX * MODEL_MATRIX;
		MODELVIEW_MATRIX[3].z += 0.15;
	} else {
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
void fragment() {
	vec2 p = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y);
	float d;
	vec3 dentro; vec3 borda;
	if (qual.x < 0.5) {
		float pulo = 0.1 * sin(TIME * 9.0 + qual.y);
		d = max(max(lingua(p, -0.42, 0.66 - pulo, 0.34, qual.y), lingua(p, 0.42, 0.6 + pulo, 0.34, qual.y + 2.0)), lingua(p, 0.0, 0.92 + pulo * 0.5, 0.42, qual.y + 4.0));
		dentro = mix(vec3(1.0, 0.94, 0.74), vec3(1.0, 0.72, 0.22), p.y); borda = vec3(0.92, 0.30, 0.08);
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
	multimesh.visible_instance_count = 4
	show()


func descansar() -> void:
	ensaio = false
	multimesh.visible_instance_count = 0


func _por(i: int, onde: Vector3, largo: float, alto: float, forma: float, fase := i * 1.7, forca := 1.0) -> void:
	multimesh.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3(largo, alto, largo if forma == TrevasAVista.CHAO else 1.0)), onde))
	multimesh.set_instance_custom_data(i, Color(forma, fase, forca, 0))


func _process(delta: float) -> void:
	if ensaio:
		return
	var n := 0
	trevas.passo(delta)
	for p in trevas.pecas():  # primeiro: a luz do chão fica por baixo de quem arde
		_por(n, p[0], (p[1] as Vector2).x, (p[1] as Vector2).y, p[2], p[3], p[4])
		n += 1
	if frade is Frade and is_instance_valid(frade) and frade.vivo():
		var e := (frade as Frade).comando.heroi.elemento_da_arma()
		if e != "":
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
	multimesh.visible_instance_count = n
	visible = n > 0
