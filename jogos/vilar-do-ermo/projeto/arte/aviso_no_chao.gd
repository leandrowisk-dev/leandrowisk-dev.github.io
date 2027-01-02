class_name AvisoNoChao
extends MeshInstance3D
## Fatia vermelha no chão: onde o golpe vai cair. Enche do centro para fora e acerta quando chega à borda.
## O desenho é exatamente a área da regra (alcance e cone); uma malha e um desenho.

const COR := Color(1.0, 0.27, 0.12)
const LADOS := 24

## O aviso chega-se um palmo à câmara, sem mudar de lugar na tela: passa por cima de cova, seixo e erva baixa, e não de gente.
## Um sombreador só para todos os avisos: cada `Shader` novo é montado de novo pela placa, e isso trava o quadro.
static var _sombreador: WeakRef
## É brasa por baixo da pedra, com corpo: a zona inteira escurece como carvão (separa-a do chão claro, da água e do lume do Ofício), as
## frinchas acendem à medida que enche, e a beira é um fio quase branco entre duas linhas vermelhas, na linha exata da regra.
## `d` = metros até à beira, para dentro; `q` = de 0 (centro) a 1 (beira); `cheio` = até onde encheu; `arde` = 1 no chão que fere.
## Usam-no todos os avisos: o `AvisoNoChao` e os círculos do Celeiro (`FardosAVista`).
const TRACO := """
vec4 traco(sampler2D grao, vec2 lugar, vec3 tinta, float d, float q, float comprido, float enche, float arde) {
	vec3 larga = texture(grao, lugar * 0.13).rgb;
	vec3 miuda = texture(grao, lugar * 0.27).rgb;
	float pulsa = 0.5 + 0.5 * sin(TIME * mix(5.0, 9.0, arde) + larga.r * 14.0);
	float veio = abs(miuda.g * 0.65 + larga.b * 0.35 - 0.5) * 1.5;
	float aceso = smoothstep(0.30, 0.68, larga.g * 0.6 + larga.r * 0.4 + 0.10 * pulsa);  // umas manchas ardem, outras já são só carvão
	float racha = (1.0 - smoothstep(0.0, 0.085, veio)) * (0.3 + 0.7 * aceso);
	float calor = (1.0 - smoothstep(0.0, 0.36, veio)) * (0.45 + 0.55 * aceso);
	float ate = q + (larga.r - 0.5) * 0.06;
	float ardeu = min(step(ate, enche) + step(0.999, enche), 1.0);
	float chega = enche < 0.999 ? abs(ate - enche) * comprido : 9.0;
	float frente = smoothstep(0.16, 0.0, chega) * step(0.001, enche);
	float rasto = ardeu * exp(-max(enche - ate, 0.0) * comprido * 2.2) * step(0.001, enche) * step(enche, 0.998);  // logo atrás da frente está mais quente
	float fio = smoothstep(0.075, 0.045, d - 0.02 * miuda.g) ;
	float miolo = smoothstep(0.052, 0.03, abs(d - 0.032) * 2.0);
	float perto = exp(-d * 3.6);
	vec3 carvao = tinta * vec3(0.045, 0.030, 0.033);
	vec3 vermelho = pow(tinta, vec3(1.7)) * 0.9;  // funda na cor pedida: o olhar da vigia é amarelo até o verem
	vec3 quente = mix(tinta, vec3(1.0, 0.72, 0.30), 0.55);
	float t = mix(0.12, 0.27, ardeu) + perto * 0.42 + calor * mix(0.14, 0.34, ardeu) + rasto * 0.30 + arde * 0.12 * pulsa + (miuda.r - 0.5) * 0.22;
	vec3 c = mix(carvao, vermelho, smoothstep(0.05, 0.55, t));
	c = mix(c, tinta, smoothstep(0.5, 0.95, t));
	c = mix(c, quente, racha * ardeu * (0.55 + 0.35 * pulsa));
	c = mix(c, quente, frente * 0.75);
	c = mix(c, tinta, fio);
	c = mix(c, vec3(1.0, 0.80, 0.46), miolo);
	float a = mix(0.34, 0.54, ardeu) + perto * 0.34 + calor * mix(0.04, 0.16, ardeu) + racha * mix(0.06, 0.3, ardeu);
	return vec4(c, min(max(a, max(fio * 0.97, frente * 0.85)), 1.0));
}
"""
## UV2 = quantos metros mede o desenho do centro à borda e do meio ao lado (negativo numa fatia; 0 = roda inteira, sem lados).
static var _codigo := """shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform vec4 cor : source_color;
uniform float cheio = 0.0;
uniform float forca = 1.0;
uniform sampler2D misturas : filter_linear_mipmap, repeat_enable;
varying vec2 p;
varying vec2 metros;
varying vec2 onde;
""" + TRACO + """
void vertex() {
	p = UV;
	metros = UV2 * vec2(length(MODEL_MATRIX[2].xyz), length(MODEL_MATRIX[0].xyz));
	onde = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
	vec3 v = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	POSITION = PROJECTION_MATRIX * vec4(v * (1.0 - 0.24 / length(v)), 1.0);
}
void fragment() {
	float d = (1.0 - p.x) * metros.x;
	if (metros.y > 0.0) d = min(d, (1.0 - abs(p.y)) * metros.y);
	else if (metros.y < 0.0) d = min(d, (1.0 - abs(p.y) - (1.0 - p.x) / 24.0) * -metros.y);  // fatia de `LADOS` bicos
	vec4 c = traco(misturas, onde, cor.rgb, d, p.x, metros.x, cheio, 0.0);
	ALBEDO = c.rgb;
	ALPHA = c.a * forca * smoothstep(0.0, 0.12, p.x);
}"""

var _dono: Lutador
var _t := 0.0
var _dura := 1.0
var _some := 0.0
## Golpe em linha: até aqui a mira ainda segue o alvo, e o risco não enche.
var _trava := 0.0


func _ready() -> void:
	material_override = tinta()
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	hide()


## Tinta nova, com o sombreador de todos.
static func tinta() -> ShaderMaterial:
	var s: Shader = _sombreador.get_ref() if _sombreador else null
	if s == null:
		s = Shader.new()
		s.code = _codigo
		_sombreador = weakref(s)
	var m := ShaderMaterial.new()
	m.shader = s
	m.set_shader_parameter("cor", COR)
	m.set_shader_parameter("misturas", load(Relevo.PASTA + "misturas.png"))
	m.render_priority = 4  # o aviso manda: pinta-se por cima do fogo, da névoa e da geada dele
	return m


func anunciar(dono: Lutador, alcance: float, cone: float, segundos: float) -> void:
	_dono = dono
	_t = 0.0
	_dura = segundos
	_some = 0.0
	_trava = 0.0
	mesh = _fatia(alcance, acos(cone))
	_seguir()
	show()


## Risco reto, de `de` a `ate` metros à frente. Fraco enquanto a mira segue; travou, começa a encher e não se mexe mais.
func riscar(dono: Lutador, de: float, ate: float, meia: float, trava: float, segundos: float) -> void:
	anunciar(dono, ate, 0.5, segundos)
	_trava = trava
	mesh = _tira(de, ate, meia)


func _seguir() -> void:
	position = _dono.global_position + Vector3(0, 0.045, 0)
	rotation.y = _dono.rotation.y


func _process(delta: float) -> void:
	if not visible or is_inside_tree() and get_tree().paused:
		return
	_t += delta
	var vale := is_instance_valid(_dono) and _dono.vivo() and _dono.ator.acao == "attack"
	if vale and _t < _dura:
		_seguir()
	else:
		_some += delta * (6.0 if _t >= _dura else 12.0)
		if _some >= 1.0:
			hide()
			return
	var m := material_override as ShaderMaterial
	m.set_shader_parameter("cheio", clampf((_t - _trava) / maxf(_dura - _trava, 0.01), 0.0, 1.0))
	m.set_shader_parameter("forca", (1.0 - _some) * minf(_t * 10.0, 1.0) * (0.6 if _t < _trava else 1.0))


static func _tira(de: float, ate: float, meia: float) -> Mesh:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for v: Vector2 in [Vector2(0, -1), Vector2(1, -1), Vector2(1, 1), Vector2(0, -1), Vector2(1, 1), Vector2(0, 1)]:
		s.set_uv(Vector2(0.1 + 0.9 * v.x, v.y))
		s.set_uv2(Vector2((ate - de) / 0.9, meia))
		s.add_vertex(Vector3(meia * v.y, 0, lerpf(de, ate, v.x)))
	return s.commit()


static func _fatia(raio: float, meia: float) -> Mesh:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in LADOS:
		var a := -1.0 + 2.0 * i / LADOS
		var b := -1.0 + 2.0 * (i + 1) / LADOS
		# o meio tem o lado zero, senão as beiradas virariam um leque de riscos
		for v: Array in [[0.0, (a + b) / 2.0], [1.0, a], [1.0, b]]:
			s.set_uv(Vector2(v[0], v[1]))
			s.set_uv2(Vector2(raio, -raio * meia if meia < PI * 0.98 else 0.0))
			s.add_vertex(Vector3(sin(meia * v[1]), 0, cos(meia * v[1])) * raio * v[0])
	return s.commit()
