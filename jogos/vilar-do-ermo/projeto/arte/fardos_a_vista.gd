class_name FardosAVista
extends Node3D
## As filas de fardos do Celeiro, vistas: a palha, a candeia, o chão que avisa e arde, as chamas e a cinza. Uma malha repetida para cada
## coisa: vinte troços custam os mesmos quatro desenhos de um. Só mostra o que `Masmorra.fardos()` diz.

const CABEM := 44
const CHAMAS := 340
## Escura de propósito: o laranja é só do fogo.
const PALHA := Color(0.52, 0.385, 0.215)
const QUEIMADA := Color(0.17, 0.12, 0.1)
## Quanto tempo o chão leva a apagar-se.
const APAGA_S := 0.45
const QUEIMADO := 4.0

static var _sombreador: WeakRef
## Os mesmos traços do `AvisoNoChao`, para muitos círculos num desenho só. INSTANCE_CUSTOM = (quanto encheu, e acima de 1 arde; se há fogo
## no troço da esquerda e no da direita: aí o círculo acaba a meio caminho, e os da fila fazem uma mancha só; força).
static var _codigo := """shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform vec4 cor : source_color;
uniform float raio = 2.0;
uniform float meio_passo = 1.2;
uniform sampler2D misturas : filter_linear_mipmap, repeat_enable;
varying vec2 p;
varying vec2 onde;
varying flat vec4 qual;
void vertex() {
	qual = INSTANCE_CUSTOM;
	p = VERTEX.xz;
	onde = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
	vec3 v = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	POSITION = PROJECTION_MATRIX * vec4(v * (1.0 - 0.24 / length(v)), 1.0);
}
void fragment() {
	float r = length(p) / raio;
	float dentro = step(r, 1.0) * (1.0 - qual.y * step(p.x, -meio_passo)) * (1.0 - qual.z * step(meio_passo, p.x));
	vec3 larga = texture(misturas, onde * 0.13).rgb;
	vec3 miuda = texture(misturas, onde * 0.41).rgb;
	float d = (1.0 - r) * raio;
	float cheio = min(qual.x, 1.0);
	float arde = step(1.5, qual.x);
	float linha = smoothstep(0.085, 0.05, d - 0.035 * miuda.g);
	float brilho = exp(-d * 4.5);
	float racha = 1.0 - smoothstep(0.0, 0.17, abs(miuda.g * 0.65 + larga.b * 0.35 - 0.5) * 1.5);
	float ate = r + (larga.r - 0.5) * 0.05;
	float ardeu = min(step(ate, cheio) + step(0.999, cheio), 1.0);
	float frente = cheio < 0.999 ? smoothstep(0.22, 0.0, abs(ate - cheio) * raio) * step(0.001, cheio) : 0.0;
	float pulsa = arde * (0.5 + 0.5 * sin(TIME * 9.0 + larga.r * 14.0));
	vec3 quente = mix(cor.rgb, vec3(1.0, 0.8, 0.42), 0.6);
	float a = mix(0.13 + 0.1 * miuda.r, 0.4 + 0.2 * miuda.r, ardeu);
	a += racha * mix(0.1, 0.36, ardeu) + brilho * 0.3 + 0.1 * pulsa;
	a = max(a, max(linha * 0.97, frente * 0.8));
	ALBEDO = mix(cor.rgb * mix(0.62, 1.0, max(miuda.r, linha)), quente, clamp(racha * ardeu * (0.6 + 0.4 * pulsa) + linha * 0.22 + frente * 0.75, 0.0, 1.0));
	ALPHA = min(a, 1.0) * qual.w * dentro;
}"""

## De onde vêm os fardos. Nulo fora do vale.
var masmorra: Masmorra
var ensaio := false
var _palha: MultiMeshInstance3D
var _candeias: MultiMeshInstance3D
var _chao: MultiMeshInstance3D
var _fogo: MultiMeshInstance3D
## O chão inteiro de uma faixa, a avisar ou a arder. Nunca há duas ao mesmo tempo.
var _faixa := MeshInstance3D.new()
var _medida := Vector2.ZERO
var _n := 0
var _lumes: Array[Array] = []


func _ready() -> void:
	name = "FardosAVista"
	_palha = _muitos(malha_do_fardo(), Pedreiro.material("palha"), CABEM, true, false)
	_palha.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	_candeias = _muitos(_malha_da_candeia(), Pedreiro.material("muro"), 8, false, false)
	var roda := PlaneMesh.new()
	roda.size = Vector2.ONE * 2.0 * float(Dados.tabela("masmorras")["celeiro"]["fardo"]["raio_m"])
	_chao = _muitos(roda, tinta_do_chao(), CABEM, false, true)
	var folha := QuadMesh.new()
	folha.center_offset = Vector3(0, 0.5, 0)
	_fogo = _muitos(folha, ElementosAVista.tinta(), CHAMAS, false, true)
	_faixa.material_override = AvisoNoChao.tinta()
	_faixa.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_faixa.extra_cull_margin = 50.0
	_faixa.rotation.y = PI  # enche de sul para norte
	_faixa.hide()
	add_child(_faixa)
	process_priority = 11
	add_to_group(ElementosAVista.DEITAM_LUZ)
	hide()


func _muitos(malha: Mesh, tinta: Material, cabem: int, com_cor: bool, com_dados: bool) -> MultiMeshInstance3D:
	var m := MultiMesh.new()
	m.transform_format = MultiMesh.TRANSFORM_3D
	m.use_colors = com_cor
	m.use_custom_data = com_dados
	m.mesh = malha
	m.instance_count = cabem
	m.visible_instance_count = 0
	var no := MultiMeshInstance3D.new()
	no.multimesh = m
	no.material_override = tinta
	no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	no.extra_cull_margin = 500.0
	add_child(no)
	return no


static func tinta_do_chao() -> ShaderMaterial:
	var s: Shader = _sombreador.get_ref() if _sombreador else null
	if s == null:
		s = Shader.new()
		s.code = _codigo
		_sombreador = weakref(s)
	var r: Dictionary = Dados.tabela("masmorras")["celeiro"]["fardo"]
	var m := ShaderMaterial.new()
	m.shader = s
	m.set_shader_parameter("cor", AvisoNoChao.COR)
	m.set_shader_parameter("raio", float(r["raio_m"]))
	m.set_shader_parameter("meio_passo", float(r["larg"]) / 2.0)
	m.set_shader_parameter("misturas", load(Relevo.PASTA + "misturas.png"))
	m.render_priority = 4
	return m


## Um troço: dois fardos em baixo e dois em cima, atados com corda, um pouco tortos. A origem é o chão.
static func malha_do_fardo() -> Mesh:
	var p := Pedreiro.new(81)
	var r: Dictionary = Dados.tabela("masmorras")["celeiro"]["fardo"]
	var larg := float(r["larg"]) / 2.0
	var fundo := float(r["meia_funda"]) * 2.0
	var meia_alta := float(r["alto"]) / 2.0
	for andar in 2:
		for lado: float in [-1.0, 1.0]:
			var c := Vector3(lado * larg / 2.0, meia_alta * (andar + 0.5), p.sorte.randf_range(-0.05, 0.05))
			var t := Transform3D(Basis.from_euler(Vector3(0, p.sorte.randf_range(-0.07, 0.07), p.sorte.randf_range(-0.025, 0.025))), c)
			var cor := p.variar(PALHA * lerpf(0.68, 1.0, andar), 0.16)
			var tam := Vector3(larg - 0.07, meia_alta - 0.1, fundo - 0.06 - 0.06 * andar)
			p.caixa("palha", t, tam, cor)
			p.caixa("palha", t * Transform3D(Basis.IDENTITY, Vector3(0, 0.02, 0)), tam * Vector3(0.93, 0.0, 0.88) + Vector3(0, meia_alta - 0.02, 0), cor * 1.12)  # os ombros redondos
			for x: float in [-0.3, 0.3]:
				p.caixa("palha", t * Transform3D(Basis.IDENTITY, Vector3(x, 0, 0)), tam + Vector3(0.03 - tam.x, 0.015, 0.02), Color(0.3, 0.2, 0.1))
	for i in 16:  # pontas soltas, em cima e dos lados
		var em_cima := i % 2 == 0
		var c := Vector3(p.sorte.randf_range(-1.1, 1.1), fundo + 0.0 if em_cima else p.sorte.randf_range(0.05, 0.95), p.sorte.randf_range(-0.38, 0.38) if em_cima else (fundo / 2.0 - 0.03) * (1.0 if i % 4 == 1 else -1.0))
		p.caixa("palha", Transform3D(Basis.from_euler(Vector3(p.sorte.randf_range(-0.3, 0.3), p.sorte.randf_range(-1.5, 1.5), p.sorte.randf_range(-0.35, 0.35))), c), Vector3(p.sorte.randf_range(0.25, 0.45), 0.025, 0.06), p.variar(PALHA * 1.35, 0.15))
	return (p.obra("palha") as SurfaceTool).commit()


## A candeia de azeite que fica em cima do troço por onde a fila se acende.
static func _malha_da_candeia() -> Mesh:
	var p := Pedreiro.new(82)
	var ferro := Color(0.2, 0.19, 0.2)
	p.tronco("muro", Vector3(0, 0, 0), Vector3(0, 0.07, 0), 0.24, 0.2, ferro, 9, ferro * 1.2)
	p.tronco("muro", Vector3(0, 0.07, 0), Vector3(0, 0.2, 0), 0.07, 0.1, ferro * 1.2, 7)
	p.tronco("muro", Vector3(0, 0.2, 0), Vector3(0, 0.32, 0), 0.13, 0.22, Color(0.42, 0.25, 0.12), 9, Color(0.95, 0.55, 0.16))
	return (p.obra("muro") as SurfaceTool).commit()


# --- o ensaio ---

func ensaiar(onde: Vector3) -> void:
	ensaio = true
	_n = 0
	_palha.multimesh.set_instance_transform(0, Transform3D(Basis.IDENTITY, onde))
	_palha.multimesh.set_instance_color(0, Color.WHITE)
	_candeias.multimesh.set_instance_transform(0, Transform3D(Basis.IDENTITY, onde + Vector3(0, 1, 0)))
	_chao.multimesh.set_instance_transform(0, Transform3D(Basis.IDENTITY, onde + Vector3(0, 0.05, 0)))
	_chao.multimesh.set_instance_custom_data(0, Color(0.5, 0, 0, 1))
	_chama(onde, Vector2(1, 1.4), 0.0)
	for no: MultiMeshInstance3D in [_palha, _candeias, _chao, _fogo]:
		no.multimesh.visible_instance_count = 1
	_a_faixa(Rect2(onde.x - 1.0, onde.z - 1.0, 2.0, 2.0), 0.5, 1.0)
	show()


func descansar() -> void:
	ensaio = false
	_faixa.hide()
	hide()


# --- a cada quadro ---

func _process(_delta: float) -> void:
	if ensaio:
		return
	var quais := masmorra.fardos() if masmorra else ([] as Array[FardosDaMasmorra])
	visible = not quais.is_empty()
	_lumes.clear()
	if not visible:
		return
	_n = 0
	var pes := 0
	var lumes := 0
	var rodas := 0
	var agora := Time.get_ticks_msec() * 0.001
	for fardos in quais:  # o chão queimado primeiro: fica por baixo de toda a chama
		for q in fardos.trocos:
			if q["como"] == FardosDaMasmorra.Troco.CINZA:
				_por(Regiao.em3(q["c"]) + Vector3(0, 0.03, 0), Vector2(3.1, 3.1), QUEIMADO, (q["c"] as Vector2).x, clampf(1.0 - float(q["t"]) / 4.0, 0.0, 1.0) + 0.001, 0.95)
	_faixa.hide()
	for fardos in quais:
		for f in fardos.faixas:
			_uma_faixa(f, agora)
	for fardos in quais:
		for lume in fardos.lumes:
			_lumes.append([lume + Vector3(0, 0.4, 0), 3.4, PancadasAVista.LUZ[0.0], 0.8 * ElementosAVista.treme(agora, 7)])
			for k in 3:
				_chama(lume + Vector3(0.14 * (k - 1), 0.24, 0.06 * (k % 2)), Vector2(0.42, 0.72 + 0.12 * (k % 2)), k * 2.1)
		for i in fardos.trocos.size():
			var q := fardos.trocos[i]
			if pes >= CABEM:
				break
			if q["como"] != FardosDaMasmorra.Troco.CINZA or float(q["t"]) < 0.4:
				_um_fardo(pes, q, fardos.r)
				pes += 1
			if q["candeia"] and q["como"] == FardosDaMasmorra.Troco.DE_PE and lumes < _candeias.multimesh.instance_count and fardos.filas[q["fila"]]["candeia"] >= 0:
				var onde := Regiao.em3(q["c"]) + Vector3(0, float(fardos.r["alto"]), 0)
				_candeias.multimesh.set_instance_transform(lumes, Transform3D(Basis.IDENTITY, onde))
				lumes += 1
				_chama(onde + Vector3(0, 0.27, 0), Vector2(0.24, 0.42), float(i))
				_por(onde + Vector3(0, -0.15, 0), Vector2.ONE * 1.2, ElementosAVista.CLARAO, 1.0, 0.5, 0.0)
				_lumes.append([onde + Vector3(0, 0.3, 0), 2.6, PancadasAVista.LUZ[0.0], 0.5 * ElementosAVista.treme(agora, i)])
			if _acende(fardos, q):
				_chao.multimesh.set_instance_transform(rodas, Transform3D(Basis(Vector3.UP, float(q["giro"])), Regiao.em3(q["c"]) + Vector3(0, 0.05, 0)))
				_chao.multimesh.set_instance_custom_data(rodas, _do_chao(fardos, i))
				rodas += 1
				_o_fogo(fardos.r, q, i, agora)
	_palha.multimesh.visible_instance_count = pes
	_candeias.multimesh.visible_instance_count = lumes
	_chao.multimesh.visible_instance_count = rodas
	_fogo.multimesh.visible_instance_count = _n


func _a_faixa(caixa: Rect2, cheio: float, forca: float) -> void:
	if _medida != caixa.size:
		_medida = caixa.size
		_faixa.mesh = AvisoNoChao._tira(0.0, caixa.size.y, caixa.size.x / 2.0)
	_faixa.position = Vector3(caixa.get_center().x, 0.045, caixa.end.y)
	var tinta := _faixa.material_override as ShaderMaterial
	tinta.set_shader_parameter("cheio", cheio)
	tinta.set_shader_parameter("forca", forca)
	_faixa.show()


## Enche de sul para norte enquanto avisa, com fumo à frente; depois chama baixa por todo o lado, para se ver quem lá anda.
func _uma_faixa(f: Dictionary, agora: float) -> void:
	var t := float(f["t"])
	var caixa: Rect2 = f["caixa"]
	match int(f["como"]):
		FardosDaMasmorra.Troco.AVISA:
			var parte := t / float(f["aviso_s"])
			_a_faixa(caixa, minf(parte, 0.998), minf(t * 10.0, 1.0))
			for k in 12:
				_fumo(Vector3(caixa.position.x + caixa.size.x * (k + 0.5) / 12.0, 0.1, caixa.end.y - caixa.size.y * parte), agora, k * 1.7, 0.8)
		FardosDaMasmorra.Troco.ARDE:
			var forca := minf(0.4 + t * 2.0, 1.0) * clampf((float(f["dura_s"]) - t) / 0.8, 0.2, 1.0)
			_a_faixa(caixa, 1.0, lerpf(1.0, 0.66, minf(t * 1.5, 1.0)))  # o aviso era cheio; a arder manda a chama, e vê-se o aro de quem lá está
			for k in 75:
				var onde := Vector3(caixa.position.x + caixa.size.x * (k % 15 + 0.5 + 0.35 * sin(k * 2.7)) / 15.0, 0.02, caixa.position.y + caixa.size.y * (k / 15 + 0.5 + 0.35 * sin(k * 4.1)) / 5.0)
				_chama(onde, Vector2(0.85, 1.05 + 0.25 * sin(k * 1.9)) * lerpf(0.5, 1.0, forca), k * 2.3, forca)
			for k in 3:
				_lumes.append([Vector3(caixa.position.x + caixa.size.x * (k + 0.5) / 3.0, 0.8, caixa.get_center().y), 7.0, PancadasAVista.LUZ[0.0], forca * ElementosAVista.treme(agora, k)])
		FardosDaMasmorra.Troco.CINZA:
			if t < APAGA_S:
				_a_faixa(caixa, 1.0, 1.0 - t / APAGA_S)


func _um_fardo(k: int, q: Dictionary, r: Dictionary) -> void:
	var acaso := fposmod(sin((q["c"] as Vector2).x * 12.9 + (q["c"] as Vector2).y * 7.1) * 437.5, 1.0)
	var alto := 0.96 + 0.08 * acaso
	var cor := Color.WHITE * (0.9 + 0.2 * acaso)
	match int(q["como"]):
		FardosDaMasmorra.Troco.AVISA:
			cor = cor.lerp(Color(0.72, 0.52, 0.4), float(q["t"]) / float(r["aviso_s"]))
		FardosDaMasmorra.Troco.ARDE:
			var t := float(q["t"]) / float(r["arde_s"])
			cor = Color(0.72, 0.52, 0.4).lerp(QUEIMADA, clampf(t * 1.6, 0.0, 1.0))
			alto *= lerpf(1.0, 0.5, t * t)
		FardosDaMasmorra.Troco.CINZA:  # desfaz-se, e fica o chão queimado
			cor = QUEIMADA
			alto = maxf(0.5 * (1.0 - float(q["t"]) / 0.4), 0.0)
	cor.a = 1.0
	_palha.multimesh.set_instance_transform(k, Transform3D(Basis(Vector3.UP, float(q["giro"]) + (PI if acaso > 0.5 else 0.0)) * Basis.from_scale(Vector3(1.0, maxf(alto, 0.001), 1.0)), Regiao.em3(q["c"])))
	_palha.multimesh.set_instance_color(k, cor)


## Ainda se vê o chão dele aceso?
static func _acende(_fardos: FardosDaMasmorra, q: Dictionary) -> bool:
	return q["como"] in [FardosDaMasmorra.Troco.AVISA, FardosDaMasmorra.Troco.ARDE] or q["como"] == FardosDaMasmorra.Troco.CINZA and float(q["t"]) < 1.6


func _do_chao(fardos: FardosDaMasmorra, i: int) -> Color:
	var q := fardos.trocos[i]
	var ao_lado := func(k: int) -> float:
		if k < 0 or k >= fardos.trocos.size() or fardos.trocos[k]["fila"] != q["fila"]:
			return 0.0
		return 1.0 if fardos.trocos[k]["como"] in [FardosDaMasmorra.Troco.AVISA, FardosDaMasmorra.Troco.ARDE] else 0.0
	# os índices correm de `de` para `ate`; com a sala ao espelho, a esquerda é o seguinte
	var esquerda: float = ao_lado.call(i - 1)
	var direita: float = ao_lado.call(i + 1)
	match int(q["como"]):
		FardosDaMasmorra.Troco.AVISA:
			return Color(clampf(float(q["t"]) / float(fardos.r["aviso_s"]), 0.0, 1.0), esquerda, direita, minf(float(q["t"]) * 10.0, 1.0))
		FardosDaMasmorra.Troco.ARDE:
			return Color(2.0, esquerda, direita, 1.0)
	return Color(2.0, esquerda, direita, clampf(1.0 - float(q["t"]) / APAGA_S, 0.0, 1.0))


## Fumo e línguas que nascem enquanto avisa; chama alta enquanto arde; um fio de fumo na cinza.
func _o_fogo(r: Dictionary, q: Dictionary, i: int, agora: float) -> void:
	var c := Regiao.em3(q["c"])
	var ao_longo := Vector3.RIGHT.rotated(Vector3.UP, float(q["giro"]))
	var t := float(q["t"])
	match int(q["como"]):
		FardosDaMasmorra.Troco.AVISA:
			var parte := t / float(r["aviso_s"])
			for k in 3:
				_chama(c + ao_longo * (0.75 * (k - 1)) + Vector3(0, 0.72, 0.15), Vector2(0.55, 0.75) * lerpf(0.3, 1.0, parte), i * 2.3 + k, lerpf(0.55, 0.95, parte))
				_fumo(c + ao_longo * (0.7 * (k - 1)) + Vector3(0, 0.8, 0), agora, i * 1.7 + k * 0.33, minf(t * 4.0, 1.0))
		FardosDaMasmorra.Troco.ARDE:
			var forca := minf(0.6 + t * 2.0, 1.0) * clampf((float(r["arde_s"]) - t) / 0.7, 0.25, 1.0)
			var baixa := lerpf(0.75, 0.3, t / float(r["arde_s"]))
			for k in 5:
				_chama(c + ao_longo * (0.48 * (k - 2)) + Vector3(0, baixa, 0.12 if k % 2 == 0 else -0.2), Vector2(0.95, 1.2 + 0.25 * sin(i * 1.9 + k * 2.4)) * lerpf(0.6, 1.0, forca), i * 2.3 + k, forca)
			_fumo(c + ao_longo * 0.4 + Vector3(0, 1.7, -0.2), agora, i * 1.7, 0.9)
			for k in 2:
				var f := fposmod(agora * 0.7 + i * 0.37 + k * 0.5, 1.0)
				_por(c + ao_longo * (sin(i + k * 2.1 + f * 3.0) * 0.9) + Vector3(0, 0.9 + 1.9 * f, 0), Vector2.ONE * 0.14, TrevasAVista.FAGULHA, float(i), (1.0 - f) * minf(f * 6.0, 1.0), 0.0)
			if i % 3 == 1 or q["candeia"]:
				_lumes.append([c + Vector3(0, 0.9, 0), 6.5, PancadasAVista.LUZ[0.0], 1.15 * forca * ElementosAVista.treme(agora, i)])
		_:
			_fumo(c + Vector3(0, 0.1, 0), agora, i * 1.7, 0.5 * clampf(1.6 - t, 0.0, 1.0))


func _chama(pe: Vector3, tam: Vector2, fase: float, forca := 1.0) -> void:
	_por(pe, Vector2(maxf(tam.x * 1.7, tam.y * 0.62), tam.y * 1.45), ElementosAVista.FOGO, fase, forca, 1.0)


func _fumo(pe: Vector3, agora: float, fase: float, forca: float) -> void:
	var g := fposmod(agora * 0.55 + fase, 1.0)
	_por(pe + Vector3(0.2 * g, 1.1 * g, 0), Vector2.ONE * (0.8 + 0.9 * g), HabilidadesAVista.FUMO, fase, (1.0 - g) * minf(g * 5.0, 1.0) * forca, 1.0)


func _por(onde: Vector3, tam: Vector2, forma: float, fase: float, forca: float, mais: float) -> void:
	if _n >= CHAMAS or forca <= 0.0:
		return
	_fogo.multimesh.set_instance_transform(_n, Transform3D(Basis.from_scale(Vector3(tam.x, tam.y, tam.x * 0.62 if forma == QUEIMADO else 1.0)), onde))
	_fogo.multimesh.set_instance_custom_data(_n, Color(forma, fase, forca, mais))
	_n += 1


## A luz que o fogo deita no chão e na gente: quem a junta é `ElementosAVista`.
func luzes() -> Array[Array]:
	return _lumes if visible else ([] as Array[Array])
