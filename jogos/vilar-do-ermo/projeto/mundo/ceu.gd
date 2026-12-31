class_name Ceu
extends Node3D
## Sol, luz do ambiente e neblina. Escurece e esfria em quatro passos, conforme o mundo vai sendo tomado.
## Por cima deles, uma camada: o céu do evento de agora (`cobrir`). Tirada a camada, volta exatamente o passo de baixo.

const MUDA_S := 4.0
const FORCA_DO_SOL := 1.12
const BRASA := Color(1.0, 0.66, 0.34)
## Altura do sol, em graus, e quanto a sombra tapa.
const INCLINA := -47.0
const SOMBRA := 0.62
const NEVOA := Vector2(17.0, 46.0)

var sol := DirectionalLight3D.new()
var ar := Environment.new()
var passo := -1
## O céu do passo de agora, sem a camada: {propriedade: valor}.
var _base: Dictionary = {}
var _capa: Dictionary = {}
var _quanto := 0.0
## A luz própria de um lugar (`LuzDoLugar`): fica entre o dia e o evento.
var _do_lugar: Dictionary = {}
var _no_lugar := 0.0
## A camada de cima de todas, o Ofício de trevas: quanto está escuro, e o clarão do estrondo, de 0 a 1.
var _escuro := 0.0
var _clarao := 0.0
var _anda: Tween
var _passos: Array = Dados.tabela("mundo")["corrupcao"]["mundo"]["ceu"]


func _ready() -> void:
	sol.rotation_degrees = Vector3(INCLINA, -38, 0)
	sol.shadow_enabled = true
	sol.shadow_opacity = SOMBRA
	sol.shadow_blur = 1.4
	sol.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sol.directional_shadow_max_distance = 34.0
	add_child(sol)
	ar.background_mode = Environment.BG_COLOR
	ar.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	# Todos os ajustes a 1: não muda a cor. Ligados, a Godot faz a curva de tom sempre à parte, com qualquer nitidez; desligados, a
	# primeira descida de nitidez trocava de caminho e montava outra vez cada sombreador, a meio da luta. O `Boneco` faz o mesmo.
	ar.adjustment_enabled = true
	ar.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	# o branco do pano estourava: com o branco em 2,5 os claros descem, e a exposição devolve o resto (de 0 a 140 na tela não muda)
	ar.tonemap_white = 2.5
	ar.tonemap_exposure = 1.29
	# todos a 1: não muda a cor, mas põe a curva de tom sempre à parte, e os sombreadores são os mesmos com qualquer nitidez
	ar.adjustment_enabled = true
	ar.fog_enabled = true
	ar.fog_mode = Environment.FOG_MODE_DEPTH
	ar.fog_density = 0.85
	var mundo := WorldEnvironment.new()
	mundo.environment = ar
	add_child(mundo)
	mudar(0.0, true)


## `quanto` = corrupção do mundo, de 0 a 1.
func mudar(quanto: float, na_hora := false) -> void:
	var novo := 0
	for i in _passos.size():
		if quanto >= float(_passos[i]["de"]) - 0.0001:
			novo = i
	if novo == passo:
		return
	passo = novo
	var p: Dictionary = _passos[passo]
	var luz := Color(p["luz"] as String)
	var bruma := Color(p["neblina"] as String)
	# a neblina do arquivo é a cor do ar claro; aqui ela é funda, para as figuras saltarem do cenário
	var fundo := bruma * 0.27
	fundo.a = 1.0
	var alvos := {"sol:light_color": luz, "sol:light_energy": FORCA_DO_SOL * float(p["forca_da_luz"]), "ar:background_color": fundo * 0.8, "ar:fog_light_color": fundo,
		"ar:ambient_light_color": Color(0.6, 0.63, 0.75).lerp(bruma, 0.3), "ar:ambient_light_energy": 0.62 + 0.12 * float(p["forca_da_luz"]),
		"ar:fog_depth_begin": NEVOA.x, "ar:fog_depth_end": NEVOA.y}
	if _anda:
		_anda.kill()
	if na_hora or not is_inside_tree():
		_base = alvos
		_aplicar()
		return
	var antes := _base.duplicate()
	_anda = create_tween()
	_anda.tween_method(func(f: float) -> void:
		for a: String in alvos:
			_base[a] = alvos[a] if f >= 1.0 else lerp(antes[a], alvos[a], f)
		_aplicar(), 0.0, 1.0, MUDA_S)


## A luz do sítio (`LuzDoLugar`): cores e forças de locais.json, por cima do dia e por baixo do evento. As forças são vezes as do dia, e
## as cores só cobrem as dele por `quanto`, para a noite da corrupção continuar a pesar.
func lugar(p: Dictionary, quanto: float) -> void:
	_do_lugar = p
	_no_lugar = quanto
	sol.rotation_degrees.x = lerpf(INCLINA, float(p["inclina"]), quanto)
	sol.shadow_opacity = lerpf(SOMBRA, float(p["sombra"]), quanto)
	_aplicar()


func _com_o_lugar(campo: String, v: Variant) -> Variant:
	var p := _do_lugar
	match campo:
		"sol:light_color":
			return lerp(v, p["sol"], _no_lugar)
		"sol:light_energy":
			return float(v) * lerpf(1.0, float(p["sol_vezes"]), _no_lugar)
		"ar:ambient_light_color":
			return lerp(v, p["ambiente"], _no_lugar)
		"ar:ambient_light_energy":
			return float(v) * lerpf(1.0, float(p["ambiente_vezes"]), _no_lugar)
		"ar:fog_light_color", "ar:background_color":
			return lerp(v, p["nevoa"], _no_lugar)
		"ar:fog_depth_begin":
			return lerpf(float(v), float(p["nevoa_de"]), _no_lugar)
		"ar:fog_depth_end":
			return lerpf(float(v), float(p["nevoa_ate"]), _no_lugar)
	return v


## A camada do evento: `paleta` de eventos.json, `quanto` de 0 (nada) a 1.
func cobrir(paleta: Dictionary, quanto: float) -> void:
	if quanto <= 0.0 and _quanto <= 0.0:
		return
	_quanto = quanto
	_capa = {}
	if quanto > 0.0:
		var luz := Color(paleta["luz"] as String)
		var bruma := Color(paleta["neblina"] as String)
		_capa = {"sol:light_color": luz, "ar:background_color": bruma * 0.7, "ar:fog_light_color": bruma, "ar:ambient_light_color": Color(0.6, 0.63, 0.75).lerp(luz, 0.6),
			"sol:light_energy": maxf(float(_base["sol:light_energy"]) * float(paleta["luz_vezes"]), FORCA_DO_SOL * float(Dados.tabela("eventos")["luz_minima"])),
			"ar:fog_depth_begin": float(paleta["nevoa"][0]), "ar:fog_depth_end": float(paleta["nevoa"][1])}
	_aplicar()


func _com_as_trevas(campo: String, v: Variant) -> Variant:
	match campo:
		"sol:light_energy":
			return float(v) * (1.0 - 0.8 * _escuro) + 1.1 * _clarao
		"ar:ambient_light_energy":
			return float(v) * (1.0 - 0.52 * _escuro) + 0.35 * _clarao
		"sol:light_color":
			return (v as Color).lerp(BRASA, maxf(0.35 * _escuro, 0.8 * _clarao))
		"ar:background_color", "ar:fog_light_color":
			return ((v as Color) * (1.0 - 0.75 * _escuro)).lerp(BRASA * 0.4, 0.6 * _clarao)
	return v


## Fecha a luz do dia (`escuro`) ou acende-a de brasa (`clarao`), por cima do que houver.
func trevas(escuro: float, clarao: float) -> void:
	_escuro = escuro
	_clarao = clarao
	_aplicar()


func _aplicar() -> void:
	for a: String in _base:
		var v: Variant = _com_o_lugar(a, _base[a]) if _no_lugar > 0.0 else _base[a]
		if _capa.has(a):
			v = lerp(v, _capa[a], _quanto)
		if _escuro > 0.0 or _clarao > 0.0:
			v = _com_as_trevas(a, v)
		(sol if a.begins_with("sol:") else ar).set(a.get_slice(":", 1), v)
