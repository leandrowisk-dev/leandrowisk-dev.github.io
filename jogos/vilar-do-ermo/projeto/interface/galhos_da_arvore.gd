class_name GalhosDaArvore
extends Control
## A pintura da árvore, ou a de um ramo, com a seiva acesa só nos galhos que são dele. Quem acende é um sombreador: a seiva de cada galho
## sobe da raiz à ponta quando ele escreve. Laranja = o galho do que está escolhido e ainda não é dele.

const TEM := Color(0.05, 0.86, 0.5)
const PODE := Color(1.0, 0.42, 0.1)
const SOBE_POR_S := 0.9
const CHEIO := 1.2
const CODIGO := "
shader_type canvas_item;
uniform sampler2D seiva : filter_linear;
uniform sampler2D quem : filter_nearest;
uniform vec4 lume[16];
vec4 pesos(float f) {
	vec4 n = vec4(1.0, 2.0, 3.0, 4.0) - f;
	vec4 s = n * n * n;
	float x = s.x;
	float y = s.y - 4.0 * s.x;
	float z = s.z - 4.0 * s.y + 6.0 * s.x;
	return vec4(x, y, z, 6.0 - x - y - z) / 6.0;
}
// O mapa dos galhos é pequeno: a cor e o quanto está aceso misturam-se nos 16 pontos à volta, senão a seiva acaba em degraus.
void fragment() {
	vec3 casca = texture(TEXTURE, UV).rgb;
	ivec2 t = textureSize(quem, 0);
	vec2 p = UV * vec2(t) - 0.5;
	ivec2 c = ivec2(floor(p)) - 1;
	vec4 px = pesos(fract(p.x));
	vec4 py = pesos(fract(p.y));
	vec4 aceso = vec4(0.0);
	for (int y = 0; y < 4; y++) {
		for (int x = 0; x < 4; x++) {
			vec2 q = texelFetch(quem, clamp(c + ivec2(x, y), ivec2(0), t - 1), 0).rg;
			vec4 l = lume[int(q.r * 255.0 / 16.0)];
			float a = smoothstep(0.0, 0.15, l.a - q.g);
			aceso += vec4(l.rgb * a, a) * px[x] * py[y];
		}
	}
	float s = texture(seiva, UV).r;
	vec3 luz = min(aceso.rgb * s * 1.25 + vec3(max(s * aceso.a - 0.6, 0.0) * 0.9), vec3(1.0));
	COLOR = vec4(casca + luz * (1.0 - casca), 1.0);
}
"

static var _sombreador: Shader

var vista := ""
## Que parte da pintura vai aqui, em píxeis da tela.
var onde := Rect2()
var _ordem: Array = []
var _cor: Dictionary = {}
var _ate: Dictionary = {}


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	if _sombreador == null:
		_sombreador = Shader.new()
		_sombreador.code = CODIGO
	var m := ShaderMaterial.new()
	m.shader = _sombreador
	material = m
	set_process(false)


func mostrar(qual: String) -> void:
	if vista == qual:
		return
	vista = qual
	_ordem = LugaresDaArvore.ARVORE.keys() if qual == "arvore" else LugaresDaArvore.RAMO
	_ate = {}
	(material as ShaderMaterial).set_shader_parameter("seiva", Folhas.imagem(qual + "_seiva.jpg"))
	(material as ShaderMaterial).set_shader_parameter("quem", Folhas.imagem(qual + "_quem.png"))
	queue_redraw()


## Largar as imagens: `Folhas.soltar` só solta o que ninguém segura.
func largar() -> void:
	vista = ""
	for n: String in ["seiva", "quem"]:
		(material as ShaderMaterial).set_shader_parameter(n, null)


## {galho: cor}. `crescendo` = os que se acabam de acender sobem devagar.
func acender(quais: Dictionary, crescendo: bool) -> void:
	for g: String in quais:
		if not _ate.has(g) or _cor.get(g) != quais[g]:
			_ate[g] = 0.0 if crescendo else CHEIO
	for g: String in _ate.keys():
		if not quais.has(g):
			_ate.erase(g)
	_cor = quais
	set_process(true)
	_por()


func _process(delta: float) -> void:
	var falta := false
	for g: String in _ate:
		if _ate[g] < CHEIO:
			_ate[g] = minf(_ate[g] + delta * SOBE_POR_S, CHEIO)
			falta = true
	_por()
	if not falta:
		set_process(false)


func _por() -> void:
	var v := PackedVector4Array()
	v.resize(16)
	for i in _ordem.size():
		if _ate.has(_ordem[i]):
			var c: Color = _cor[_ordem[i]]
			v[i] = Vector4(c.r, c.g, c.b, _ate[_ordem[i]])
	(material as ShaderMaterial).set_shader_parameter("lume", v)


func _draw() -> void:
	if vista != "":
		draw_texture_rect(Folhas.imagem(vista + ".jpg"), onde, false)
