class_name Noticias
extends RefCounted
## O que Venâncio já sabe de cada cidade antes de chegar. Quem conta são os mortos; o que se vê de longe e o que se
## aprende caindo também entram no livro. Só texto: nenhuma regra depende disto.

const PISTAS := {"casal": "No Souto, uma corre e todos vêm", "vila_de_ponte": "Pela ponte ninguém passa de frente", "vila_de_mercado": "Se a feira está vazia, não entre"}
const DE_LONGE := {"casal": "Um ferro pende na eira do Souto", "vila_de_ponte": "Lanternas em fila na boca da ponte. Pegadas vão ao passadiço", "vila_de_mercado": "Há janelas apagadas em Pedralva, só numas ruas"}
const SURPRESAS := {"casal": "Quem bate no ferro da eira chama mais gente. Ela cai com um golpe", "vila_de_ponte": "Há outra linha atrás da primeira. Pelo passadiço se chega pelas costas",
	"vila_de_mercado": "Rua apagada, com carro de mão nas pontas: mande os mortos na frente"}

var conquistas: Dictionary
var mundo: EstadoDoMundo
## Lugar -> quantos fatos já sabe, na ordem de defesas.json.
var sabidos: Dictionary = {}
var vistos: Array = []
var _r: Dictionary = Dados.tabela("defesas")["noticia"]


func _init(as_conquistas: Dictionary, o_mundo: EstadoDoMundo) -> void:
	conquistas = as_conquistas
	mundo = o_mundo


func fatos() -> int:
	return (_r["fatos"] as Array).size()


## O último de um grupo do campo caiu: conta uma coisa. "" = não há mais o que contar.
func contar(encontro: String, de_onde: Vector3) -> String:
	var id: String = _r["encontro_fala_de"].get(encontro, "")
	if id == "" or not _falta_saber(id):
		id = ""
		for outro: String in conquistas:
			if _falta_saber(outro) and (id == "" or _longe(outro, de_onde) < _longe(id, de_onde)):
				id = outro
	if id == "":
		return ""
	sabidos[id] = int(sabidos.get(id, 0)) + 1
	return "O morto contou: %s" % linha(id, int(sabidos[id]) - 1)


func _falta_saber(id: String) -> bool:
	return conquistas.has(id) and not mundo.tomado(id) and int(sabidos.get(id, 0)) < fatos()


func _longe(id: String, de: Vector3) -> float:
	return Regiao.em3(mundo.regiao.lugar(id).centro).distance_to(de)


## Um fato por extenso.
func linha(id: String, qual: int) -> String:
	var c: Conquista = conquistas[id]
	match _r["fatos"][qual]:
		"quantos":
			var f := faixa(c.contar()["total"])
			return "%s tem entre %d e %d pessoas" % [c.planta.nome, f.x, f.y]
		"como":
			return PISTAS.get(c.planta.tipo, "Não se sabe como se defendem")
	return "Quem manda em %s é %s" % [c.planta.nome, _quem(c)]


func _quem(c: Conquista) -> String:
	if not c.retomada.is_empty():
		return " e ".join((c.retomada["cabos"] as Array).map(func(t: String) -> String: return Campones.ficha_de(t)["nome"]))
	var tipo: String = c.planta.regra["chefe"]
	var nomes: Array[String] = [Campones.ficha_de(tipo)["nome"]]
	if Dados.tabela("rpg")["inimigos"][tipo].has("junto"):
		nomes.append(Campones.ficha_de(Dados.tabela("rpg")["inimigos"][tipo]["junto"]["tipo"])["nome"])
	return " e ".join(nomes)


## Faixa que sempre contém o número de verdade.
func faixa(total: int) -> Vector2i:
	var passo := int(_r["arredonda_a"])
	var parte := float(_r["faixa_pct"]) / 100.0
	return Vector2i(mini(roundi(total * (1.0 - parte) / passo) * passo, total), maxi(roundi(total * (1.0 + parte) / passo) * passo, total))


## O que se vê a 40 m, uma vez por lugar. "" = nada de novo.
func avistar(onde: Vector3) -> String:
	for id: String in conquistas:
		var c: Conquista = conquistas[id]
		if id in vistos or c.etapa == Conquista.Etapa.TOMADA or not DE_LONGE.has(c.planta.tipo) or c.planta.defesa.is_empty():
			continue
		var r := c.planta.retangulo()
		var p := Vector2(onde.x, onde.z)
		if p.distance_to(p.clamp(r.position, r.end)) <= float(_r["avista_da_borda_m"]):
			vistos.append(id)
			return DE_LONGE[c.planta.tipo]
	return ""


## Entrou numa cidade livre que já conhece o jeito dele: a frase, uma vez por cidade e por hábito. "" = nada a dizer.
func como_respondem(id: String) -> String:
	var chave := "%s:%s" % [id, mundo.habito]
	if mundo.habito == "" or not conquistas.has(id) or mundo.tomado(id) or chave in vistos:
		return ""
	vistos.append(chave)
	return Habito.FRASES[mundo.habito]


## Linhas do mapa para um lugar: o que sabe, "?" no que não sabe, a surpresa em que já caiu e o cartão da conquista.
func no_mapa(id: String) -> Array[String]:
	var linhas: Array[String] = []
	if not conquistas.has(id):
		return linhas
	var c: Conquista = conquistas[id]
	if c.etapa == Conquista.Etapa.TOMADA:
		if c.cartao != "":
			linhas.append(c.cartao + ".")
		return linhas
	var titulos := {"quantos": "Quantos", "como": "Como lutam", "quem": "Quem manda"}
	for i in fatos():
		var fato: String = _r["fatos"][i]
		var texto := "?"
		if i < int(sabidos.get(id, 0)):
			var f := faixa(c.contar()["total"])
			texto = {"quantos": "entre %d e %d" % [f.x, f.y], "como": PISTAS.get(c.planta.tipo, "?"), "quem": _quem(c)}[fato]
		linhas.append("%s: %s" % [titulos[fato], texto])
	if c.defesa.surpreendeu:
		linhas.append(SURPRESAS.get(c.planta.tipo, ""))
	if mundo.conquistas() > 0 and c.retomada.is_empty():
		linhas.append("Chegou gente de %s." % mundo.regiao.lugar(mundo.ja_tomou.keys()[-1]).nome)
	if mundo.habito != "":
		linhas.append("%s." % Habito.FRASES[mundo.habito])
	if c.na_estrada() > 0:
		linhas.append("%d foram para o mato." % c.na_estrada() if c.na_estrada() > 1 else "1 foi para o mato.")
	return linhas


func to_dict() -> Dictionary:
	return {"sabidos": sabidos.duplicate(), "vistos": vistos.duplicate()}


func from_dict(d: Dictionary) -> void:
	sabidos = d.get("sabidos", {})
	vistos = d.get("vistos", [])
