class_name LuzDoLugar
extends Node
## Cada sítio do vale tem a sua luz: a da paisagem, por cima dela a do lugar do campo ou da povoação, e outra quando já é do Venâncio.
## As paletas são de `imagem` em locais.json. Aqui só se escolhe para onde a luz vai e se anda até lá sem saltos; quem mistura com o
## dia e com os eventos é o `Ceu`, e a cor do chão, pedra, folha e ar é dos sombreadores.

## Quanto da distância à luz nova se anda por segundo.
const PRESSA := 1.1
const DO_MUNDO: Array[String] = ["tom_sombra", "tom_luz", "ceu_na_agua", "cor_da_bruma", "cor_do_feixe", "cor_da_folha"]
const NUMEROS: Array[String] = ["bruma_no_ar", "folhas_no_ar"]

var regiao: Regiao
var ceu: Ceu
var blocos: Blocos
var corrupcao: Corrupcao
var foco: Node3D
var _paletas: Dictionary = {}
var _regra: Dictionary = Dados.tabela("locais")["imagem"]
var _agora: Dictionary = {}
var _lugar_perto: Dictionary = {}
var _tomado := 0.0
## Quanto falta andar: a zero, nada se manda para a placa.
var _falta := 1.0


func _init(da_regiao: Regiao, o_ceu: Ceu, os_blocos: Blocos, a_mancha: Corrupcao) -> void:
	name = "LuzDoLugar"
	regiao = da_regiao
	ceu = o_ceu
	blocos = os_blocos
	corrupcao = a_mancha
	# uma paleta só escreve o que tem de seu: o resto vem da de base
	var base: Dictionary = _regra["paletas"]["base"]
	for nome: String in _regra["paletas"]:
		var p := base.duplicate()
		p.merge(_regra["paletas"][nome], true)
		for k: String in p:
			p[k] = Color(p[k] as String) if p[k] is String else float(p[k])
		_paletas[nome] = p


## Outro terreno. Com a tela escura: a luz já é a de lá.
func mudar_de_regiao(outra: Regiao, a_mancha: Corrupcao) -> void:
	regiao = outra
	corrupcao = a_mancha
	_lugar_perto = {}
	_falta = 1.0


## Já como deve estar: foto, viagem, jogo aberto.
func saltar() -> void:
	_passo(1000.0)


func _process(delta: float) -> void:
	_passo(delta)


func _passo(delta: float) -> void:
	if foco == null:
		return
	var c := Vector2(foco.global_position.x, foco.global_position.z)
	blocos.tingir("clareira", Vector4(c.x, c.y, float(_regra["clareira"]["raio"]), float(_regra["clareira"]["forca"])))
	var quer := _alvo(c)
	if _agora.is_empty():
		_agora = quer.duplicate()
	var f := 1.0 - exp(-delta * PRESSA)
	var falta := 0.0
	for k: String in quer:
		var a: Variant = _agora[k]
		var b: Variant = quer[k]
		if b is Color:
			falta = maxf(falta, absf(a.r - b.r) + absf(a.g - b.g) + absf(a.b - b.b))
		else:
			falta = maxf(falta, absf(float(a) - float(b)) * 0.05)
		_agora[k] = lerp(a, b, f)
	if falta < 0.002 and _falta < 0.002:
		return
	_falta = falta
	ceu.lugar(_agora, float(_agora["quanto"]))
	for qual in DO_MUNDO:
		var v: Color = _agora[qual]
		blocos.tingir(qual, Vector3(v.r, v.g, v.b) * float(_agora.get(qual + "_vezes", 1.0)))
	for qual in NUMEROS:
		blocos.tingir(qual, float(_agora[qual]))


## A luz que este ponto pede.
func _alvo(c: Vector2) -> Dictionary:
	var quanto_dele := corrupcao.quanto(c)
	var p := _misturar(_paletas[regiao.paisagem_em(c)], _paletas["campo_tomado"], 0.8 * smoothstep(0.25, 0.6, quanto_dele))
	for l in regiao.lugares:
		if _paletas.has(l.id):
			var r := l.retangulo().grow(-3.0)
			var perto := 1.0 - smoothstep(0.0, 13.0, c.distance_to(c.clamp(r.position, r.end)))
			if perto > 0.0:
				p = _misturar(p, _misturar(_paletas[l.id], _paletas[l.id + "_tomado"], 0.8 * smoothstep(0.25, 0.6, quanto_dele)), perto)
	if regiao.id == "vale_do_ermo":
		p = _misturar(p, _paletas["mosteiro"], 1.0 - smoothstep(13.0, 25.0, c.distance_to(regiao.inicio)))
	var melhor: Dictionary = {}
	for l in regiao.locais.lista:
		if _paletas.has(l["tipo"]) and c.distance_to(l["c"]) < 40.0 and (melhor.is_empty() or c.distance_to(l["c"]) < c.distance_to(melhor["c"])):
			melhor = l
	if melhor.is_empty():
		return p
	var dele := 1.0 if _do_dono(melhor) else 0.0
	if melhor != _lugar_perto or dele != _tomado:
		_lugar_perto = melhor
		_tomado = dele
		blocos.tingir("lugar_aqui", Vector4(melhor["c"].x, melhor["c"].y, float(melhor["raio"]) + 5.0, 7.0))
		blocos.tingir("lugar_tomado", dele)
	var perto := 1.0 - smoothstep(float(melhor["raio"]) + 3.0, float(melhor["raio"]) + 17.0, c.distance_to(melhor["c"]))
	return _misturar(p, _misturar(_paletas[melhor["tipo"]], _paletas["lugar_tomado"], 0.72 * dele), perto)  # tomado, ainda se reconhece o sítio


func _do_dono(l: Dictionary) -> bool:
	var d := regiao.lugar(str(l["dono"]))
	return corrupcao.quanto(l["c"]) > 0.4 or d != null and corrupcao.quanto(d.praca["c"]) > 0.95


static func _misturar(a: Dictionary, b: Dictionary, f: float) -> Dictionary:
	if f <= 0.0:
		return a
	if f >= 1.0:
		return b
	var saida := {}
	for k: String in a:
		saida[k] = lerp(a[k], b[k], f)
	return saida
