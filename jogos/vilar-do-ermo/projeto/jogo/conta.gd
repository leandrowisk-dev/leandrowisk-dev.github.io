class_name Conta
extends RefCounted
## A conta única de números: base x (1 + parte) x (1 + parte)... As partes, a ordem e os limites vêm de dados/combate.json.
##
## Uma fonte de bônus é {de, parte, tipo, pct}. Dentro da parte soma; do mesmo tipo vale a maior; entre partes multiplica.
## Quem dá golpe a mais ou alvo a mais não é fonte: é outro golpe, que passa por aqui.


## Contas já feitas, enquanto dura um golpe em muita gente: as do herói não mudam de um alvo para o outro.
static var _feitas: Dictionary = {}
static var _abertas := 0


## Daqui até `largar`, uma conta pedida por `uma_vez` faz-se uma vez só. Pode abrir-se uma dentro da outra.
static func abrir() -> void:
	_abertas += 1


static func largar() -> void:
	_abertas -= 1
	if _abertas == 0:
		_feitas.clear()


## O herói mudou a meio do golpe (subiu de nível): o que falta conta com os números novos.
static func esquecer() -> void:
	_feitas.clear()


static func uma_vez(chave: Variant, conta: Callable) -> Variant:
	if _abertas == 0:
		return conta.call()
	if not _feitas.has(chave):
		_feitas[chave] = conta.call()
	return _feitas[chave]


## `de`: nome em combate.json/fontes, que diz a parte e o tipo. `tipo`: o da peça ou do poder, se tiver um próprio.
static func fonte(de: String, pct: float, tipo := "") -> Dictionary:
	var f: Dictionary = _r()["fontes"][de]
	return {"de": de, "parte": f["parte"], "tipo": tipo if tipo != "" else f["tipo"], "pct": pct}


## Soma o que é da mesma parte ("" = todas), na ordem em que veio.
static func soma(fontes: Array[Dictionary], parte := "") -> float:
	var tetos: Dictionary = _r()["tetos"]["tipos"]
	var total := 0.0
	var maiores := {}
	for f in fontes:
		if parte != "" and f["parte"] != parte:
			continue
		var tipo: String = f["tipo"]
		if tipo == "":
			total += float(f["pct"])
		else:
			maiores[tipo] = maxf(maiores.get(tipo, -INF), float(f["pct"]))
	for tipo: String in maiores:
		total += minf(maiores[tipo], float(tetos.get(tipo, INF)))
	return total


## O que um campo soma, com o teto dele: recarga, menos dano, vida máxima...
static func campo(nome: String, fontes: Array[Dictionary]) -> float:
	return minf(soma(fontes), float((_r()["tetos"]["campos"] as Dictionary).get(nome, INF)))


## A conta inteira, sem arredondar: quem usa decide como.
static func fechar(base: float, fontes: Array[Dictionary]) -> float:
	var v := base
	for p: Dictionary in _r()["partes"]:
		var s := soma(fontes, p["id"])
		if s != 0.0:
			v *= 1.0 + s / 100.0
	return v


## O que um golpe tira de quem o leva.
static func receber(quanto: float, menos_pct: float, resiste_pct := 0.0) -> int:
	return maxi(roundi(quanto * (1.0 - menos_pct / 100.0) * (1.0 - resiste_pct / 100.0)), int(_r()["recebido"]["minimo"]))


## Fonte do elemento: a pessoa é fraca a ele, resiste, ou nem uma coisa nem outra. Vazio = o padrão (osso).
static func do_elemento(elemento: String, fraca_a: String, resiste_a: String) -> Dictionary:
	var e: Dictionary = _r()["elemento"]
	var qual: String = elemento if elemento != "" else e["padrao"]
	return fonte("elemento", float(e["fraco_pct"]) if qual == fraca_a else (float(e["resiste_pct"]) if qual == resiste_a else 0.0))


static func _r() -> Dictionary:
	return Dados.tabela("combate")
