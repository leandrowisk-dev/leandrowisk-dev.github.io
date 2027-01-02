class_name SorteDaMasmorra
extends RefCounted
## O que muda de uma partida de masmorra para a outra: a ordem das salas do meio, o lado, as listas de gente e a regra da vez.
## Só contas: quem guarda o que saiu é a partida escrita no herói (`Heroi.masmorras`).

## As seis ordens das três salas do meio. A primeira é a da planta.
const ORDENS := [[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]]


## Uma partida por começar. Nunca a ordem da anterior.
static func nova(qual: String, dele: Dictionary, regras: Array, sorte: RandomNumberGenerator) -> Dictionary:
	var ordem := sorte.randi() % ORDENS.size()
	if ordem == int(dele.get("ultima_ordem", -1)):
		ordem = (ordem + 1 + sorte.randi() % (ORDENS.size() - 1)) % ORDENS.size()
	dele["ultima_ordem"] = ordem
	return {"qual": qual, "semente": sorte.randi() & 0xffffff, "regras": regras, "sala": 0, "quedas": 0, "quedas_aqui": 0, "ofereceu": false, "bau": false, "pagos": [],
		"ordem": ordem, "espelho": sorte.randi() % 2 == 1, "listas": sorte.randi() & 31}


## A regra da próxima partida: sabe-se antes de entrar, e é sempre a mesma até ele vencer. Na primeira visita não há nenhuma.
static func regras_da_vez(qual: String, dele: Dictionary, do_mundo: int, quantas: int) -> Array:
	var venceu := int((dele["vitorias"] as Dictionary).get(qual, 0))
	if venceu == 0:
		return []
	var sorte := RandomNumberGenerator.new()
	sorte.seed = hash([do_mundo, qual, venceu])
	var todas: Array = (Dados.tabela("masmorras")["regras"] as Dictionary).keys()
	var antes: Array = Array(String(dele["ultima_regra"]).split("+", false))
	var saida: Array = []
	while saida.size() < mini(quantas, todas.size()):
		# a primeira é sempre uma que a partida anterior não teve; com duas, a segunda é qualquer outra
		var podem := todas.filter(func(r: String) -> bool: return r not in saida and (not saida.is_empty() or r not in antes))
		saida.append(podem[sorte.randi() % podem.size()])
	return saida


## As salas desta partida, cada uma já no seu lugar: avanço, portas, lado e lista de gente.
static func arrumar(dela: Dictionary, como: Dictionary) -> Array[Dictionary]:
	var ordem: Array = [0] + ORDENS[int(como.get("ordem", 0))] + [4]
	var espelho := -1.0 if como.get("espelho", false) else 1.0
	var saida: Array[Dictionary] = []
	for n in ordem.size():
		var r: Dictionary = (dela["salas"][ordem[n]] as Dictionary).duplicate(true)
		var l: Dictionary = dela["planta"]["lugares"][n]
		if int(como.get("listas", 0)) >> int(ordem[n]) & 1:
			_por_cima(r, r.get("lista_b", {}))
		r["avanco"] = l["avanco"]
		r["sul"] = float(l["sul"]) * espelho
		if l.has("norte"):
			r["norte"] = float(l["norte"]) * espelho
		if float(r["lado"]) != float(l["lado"]) * espelho:
			_virar(r)
		saida.append(r)
	return saida


## A lista B só diz o que muda.
static func _por_cima(em: Dictionary, o_que: Dictionary) -> void:
	for k: String in o_que:
		if em.get(k) is Dictionary and o_que[k] is Dictionary:
			_por_cima(em[k], o_que[k])
		else:
			em[k] = o_que[k]


## A sala ao espelho: o que estava a leste passa para oeste.
static func _virar(r: Dictionary) -> void:
	for g: Array in r["grupos"]:
		g[2] = -float(g[2])
	for p: Array in r["pecas"]:
		p[1] = -float(p[1])
		p[5] = -float(p[5])
	for q: Array in r.get("montes", {}).get("onde", []):
		q[0] = -float(q[0])
		q[2] = -float(q[2])
	for p: Array in r.get("toneis", {}).get("onde", []) + r.get("chaves", {}).get("pontos", []):
		p[0] = -float(p[0])
	for campo: String in ["estao", "bases"]:
		for q: Array in r.get("velas", {}).get(campo, []):
			q[0] = -float(q[0])
	for q: Array in r.get("pipas", {}).get("onde", []):
		q[0] = -float(q[0])
		q[2] = -float(q[2])
	for f: Dictionary in r.get("fardos", {}).get("filas", []):
		for ponta: String in ["de", "ate"]:
			f[ponta][0] = -float(f[ponta][0])
	for c: Dictionary in r.get("currais", {}).get("sao", []):
		c["em"][0] = -float(c["em"][0])
	for p: Array in r.get("carro", {}).get("caminho", []):
		p[0] = -float(p[0])
	for q: Dictionary in r.get("aguas", {}).get("tanques", []):
		var c: Array = q["caixa"]
		q["caixa"] = [-float(c[2]), c[1], -float(c[0]), c[3]]
	for q: Dictionary in r.get("aguas", {}).get("comportas", []):
		q["em"][0] = -float(q["em"][0])
	for p: Array in r.get("braseiros", {}).get("onde", []):
		p[0] = -float(p[0])
	if r.has("chefe"):
		r["chefe"]["em"][0] = -float(r["chefe"]["em"][0])
