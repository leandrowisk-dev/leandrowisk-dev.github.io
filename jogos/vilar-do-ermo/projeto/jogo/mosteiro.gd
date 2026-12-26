class_name Mosteiro
extends RefCounted
## O pátio: quem está onde, a banca e o relógio dela, e o que cada um tem para dizer nesta visita.

const GENTE: Array[String] = ["aldara", "rui"]
const BAU := "bau"

var banca := Banca.new()
## A última visita a cada um: {quem: {cidades, mortes}}. Quem não está aqui ainda não o conheceu.
var visitas: Dictionary = {}
var _jornada: Jornada
var _r: Dictionary = Dados.tabela("ouro")["mosteiro"]


func _init(da_jornada: Jornada) -> void:
	_jornada = da_jornada


func onde(quem: String) -> Vector3:
	return Regiao.em3(_jornada.regiao.inicio + Vector2(_r[quem]["x"], _r[quem]["y"]))


## Quem está ao alcance: o mais perto. "" = ninguém.
func perto(de: Vector3) -> String:
	var melhor := ""
	var ate := float(_r["alcance_m"])
	for quem: String in GENTE + [BAU]:
		var longe := onde(quem).distance_to(de)
		if longe <= ate:
			ate = longe
			melhor = quem
	return melhor


func passo(delta: float) -> void:
	banca.falta_s -= delta
	if banca.falta_s <= 0.0 or banca.pecas.is_empty():
		renovar()


## Peças novas: a cada dez minutos de jogo e a cada cidade tomada pela primeira vez.
func renovar() -> void:
	banca.renovar(acaso(), _jornada.heroi.ja_tomou.size())


## Um número que muda de vez para vez sem gastar o sorteio da jornada.
func acaso() -> int:
	return hash([_jornada.sorte.state, roundi(_jornada.tempo * 60.0), _jornada.heroi.ouro, _jornada.heroi.ferro])


## A fala desta visita, uma só. Conta a visita: a próxima já compara com esta.
func receber(quem: String) -> String:
	var agora := {"cidades": _jornada.heroi.ja_tomou.size(), "mortes": _jornada.mortes}
	var antes: Dictionary = visitas.get(quem, {})
	visitas[quem] = agora
	var qual := "chegar"
	if antes.is_empty():
		qual = "primeira"
	elif int(agora["cidades"]) > int(antes.get("cidades", 0)):
		qual = "tomou"
	elif int(agora["mortes"]) > int(antes.get("mortes", 0)):
		qual = "caiu"
	elif _sem_nada(quem):
		qual = "sem_nada"
	return TextosDoMosteiro.FALAS[quem][qual]


## Não chega para a peça mais barata, nem para nada que o Ferreiro faça.
func _sem_nada(quem: String) -> bool:
	var h := _jornada.heroi
	if quem == "aldara":
		return h.ouro < banca.mais_barata()
	for item: Dictionary in h.equipado.values() + h.bolsa:
		var troca := Precos.trocar(item)
		if Oficina.pode_melhorar(h, item) or not Oficina.a_escolher(item).is_empty() or not Oficina.trocaveis(item).is_empty() and h.pode_pagar(troca.x, troca.y):
			return false
	return true


func to_dict() -> Dictionary:
	return {"banca": banca.to_dict(), "mosteiro": {"visitas": visitas.duplicate(true)}}


func from_dict(d: Dictionary) -> void:
	banca.from_dict(d.get("banca", {}))
	var v: Variant = (d.get("mosteiro", {}) as Dictionary).get("visitas")
	visitas = {}
	for quem: String in v if v is Dictionary else {}:
		if quem in GENTE and v[quem] is Dictionary:
			visitas[quem] = {"cidades": _numero(v[quem].get("cidades")), "mortes": _numero(v[quem].get("mortes"))}


static func _numero(v: Variant) -> int:
	return int(v) if v is int or v is float else 0
