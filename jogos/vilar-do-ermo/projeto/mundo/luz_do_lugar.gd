class_name LuzDoLugar
extends Node
## Ao chegar a um lugar com `imagem` (locais.json), o céu passa à luz dele, e chão, pedra, folha e ar à cor dele. Há duas: a do lugar
## vivo e a de quando já é do Venâncio. Só mostra. Quem faz a mistura com o dia e com os eventos é o `Ceu`.

const MUDA_S := 2.5

var regiao: Regiao
var ceu: Ceu
var blocos: Blocos
var corrupcao: Corrupcao
var foco: Node3D
var _de: Dictionary = {}
var _quanto := 0.0
var _tomado := 0.0
var _postos := Vector2(-1, -1)


func _init(da_regiao: Regiao, o_ceu: Ceu, os_blocos: Blocos, a_mancha: Corrupcao) -> void:
	name = "LuzDoLugar"
	regiao = da_regiao
	ceu = o_ceu
	blocos = os_blocos
	corrupcao = a_mancha


## Já como deve estar: foto, viagem, jogo aberto.
func saltar() -> void:
	_passo(1000.0)


func _process(delta: float) -> void:
	_passo(delta)


func _passo(delta: float) -> void:
	if foco == null:
		return
	var c := Vector2(foco.global_position.x, foco.global_position.z)
	var perto := Relevo.lugar_de(regiao, c, 26.0)
	if not perto.is_empty() and perto != _de:
		_de = perto
		var i: Dictionary = _de["regra"]["imagem"]
		blocos.tingir_lugar("lugar_novo", Vector4(_de["c"].x, _de["c"].y, float(i["raio"]), float(i["borda"])))
	if _de.is_empty():
		return
	var imagem: Dictionary = _de["regra"]["imagem"]
	var longe := c.distance_to(_de["c"])
	var quer := 1.0 - smoothstep(float(imagem["luz_de_m"]), float(imagem["luz_ate_m"]), longe)
	var dele := 1.0 if _do_dono() else 0.0
	_quanto = quer if longe > 60.0 or absf(quer - _quanto) > 0.9 else move_toward(_quanto, quer, delta / MUDA_S)
	_tomado = dele if _quanto < 0.02 else move_toward(_tomado, dele, delta / MUDA_S)
	var agora := Vector2(_quanto, _tomado)
	if agora == _postos:
		return
	_postos = agora
	var p := _misturar(imagem["vivo"], imagem["tomado"], _tomado)
	ceu.lugar(p, _quanto)
	blocos.tingir_lugar("lugar_tomado", _tomado)
	for qual: String in ["tom_sombra", "tom_luz", "ceu_na_agua", "cor_da_bruma", "cor_do_feixe"]:
		var v: Color = p[qual]
		blocos.tingir_lugar(qual, Vector3(v.r, v.g, v.b) * float(p.get(qual + "_vezes", 1.0)))


func _do_dono() -> bool:
	var l := regiao.lugar(str(_de["dono"]))
	return corrupcao.quanto(_de["c"]) > 0.4 or l != null and corrupcao.quanto(l.praca["c"]) > 0.95


static func _misturar(a: Dictionary, b: Dictionary, f: float) -> Dictionary:
	var saida := {}
	for k: String in a:
		saida[k] = Color(a[k] as String).lerp(Color(b[k] as String), f) if a[k] is String else lerpf(float(a[k]), float(b[k]), f)
	return saida
