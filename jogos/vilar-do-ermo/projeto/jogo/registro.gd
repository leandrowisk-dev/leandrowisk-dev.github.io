class_name Registro
extends RefCounted
## Os efeitos que um herói tem (peça, árvore, joia): `quando` acontece, `se` vale, `faz`, dentro do `limite`.
## A lista de nomes é fechada (dados/efeitos.json). O que mexe na luta é ensinado por quem cuida dela, em `ensinar`.

## Verbos que não se disparam: valem enquanto o efeito está ligado, e quem cuida da luta pergunta por eles.
const DE_SEMPRE: Array[String] = ["muda", "alvos_mais"]
## Efeitos ligados: {id, efeito, seguidos, vezes, espera, desde}
var ligados: Array[Dictionary] = []
var _faz: Dictionary = {}
## O que está valendo agora (nome da habilidade), para `durante`.
var _durante: Dictionary = {}
var _dentro := 0


## Ensina um verbo: função(parametros, contexto).
func ensinar(verbo: String, funcao: Callable) -> void:
	_faz[verbo] = funcao


## O que há de errado no efeito, ou vazio se está certo.
static func conferir(efeito: Dictionary) -> String:
	var v: Dictionary = Dados.tabela("efeitos")
	if efeito.get("quando", "") not in v["quando"]:
		return "quando desconhecido: %s" % efeito.get("quando", "")
	for nome: String in efeito.get("se", {}):
		if nome not in v["se"]:
			return "se desconhecido: %s" % nome
	for nome: String in efeito.get("limite", {}):
		if nome not in v["limite"]:
			return "limite desconhecido: %s" % nome
	if (efeito.get("faz", []) as Array).is_empty():
		return "não faz nada"
	for passo: Dictionary in efeito["faz"]:
		for nome: String in passo:
			if nome not in v["faz"]:
				return "faz desconhecido: %s" % nome
			if (nome in DE_SEMPRE) != (efeito["quando"] == "sempre"):
				return "%s só andam com sempre" % " e ".join(DE_SEMPRE)
	return ""


## Devolve se entrou. `id` repetido troca o que havia.
func ligar(id: String, efeito: Dictionary) -> bool:
	if conferir(efeito) != "":
		return false
	desligar(id)
	ligados.append({"id": id, "efeito": efeito, "seguidos": 0, "vezes": 0, "espera": 0.0, "desde": INF})
	return true


func desligar(id: String) -> void:
	ligados = ligados.filter(func(l: Dictionary) -> bool: return l["id"] != id)


func passo(delta: float) -> void:
	for l in ligados:
		l["espera"] = maxf(float(l["espera"]) - delta, 0.0)
		l["desde"] = float(l["desde"]) + delta


## Uma ordem ou janela começou ou acabou. Ao acabar, zera a conta de quem dependia dela.
func durante(nome: String, sim: bool) -> void:
	if sim == _durante.get(nome, false):
		return
	_durante[nome] = sim
	Conta.esquecer()
	for l in ligados:
		if (l["efeito"].get("se", {}) as Dictionary).get("durante", "") == nome:
			l["seguidos"] = 0
			l["vezes"] = 0


## Bônus dos efeitos de sempre, como fontes da conta.
func fontes(campo: String, contexto := {}) -> Array[Dictionary]:
	var saida: Array[Dictionary] = []
	for l in ligados:
		if l["efeito"]["quando"] == "sempre" and _vale(l, contexto):
			for p: Dictionary in l["efeito"]["faz"]:
				if p.has("muda") and p["muda"]["campo"] == campo:
					saida.append(Conta.fonte("poder", float(p["muda"]["pct"]), l["efeito"].get("tipo", "")))
	return saida


func ligado(id: String) -> bool:
	return ligados.any(func(l: Dictionary) -> bool: return l["id"] == id)


## Os parâmetros de um verbo de sempre, dos efeitos que valem agora (golpe com alvo a mais).
func valem(verbo: String) -> Array[Dictionary]:
	var saida: Array[Dictionary] = []
	for l in ligados:
		if l["efeito"]["quando"] == "sempre" and _vale(l, {}):
			for p: Dictionary in l["efeito"]["faz"]:
				if p.has(verbo):
					saida.append(p[verbo])
	return saida


## Algo aconteceu na luta. `contexto`: com, habilidade, alvo, onde, dano (o do golpe que o causou), estava (o que o alvo tinha: "vulneravel",
## "lamina_presa"...), sem_apanhar_s, pegou (quantos), pegos (quem), quem (o lacaio que se ergueu), corpo_a_m (a que distância há um corpo).
func aconteceu(quando: String, contexto: Dictionary = {}) -> void:
	for l in ligados.duplicate():
		var e: Dictionary = l["efeito"]
		var limite: Dictionary = e.get("limite", {})
		if e["quando"] != quando or _dentro > int(limite.get("saltos", 0)) or float(l["espera"]) > 0.0 \
				or limite.has("vezes") and int(l["vezes"]) >= int(limite["vezes"]) or not _vale(l, contexto):
			continue
		l["vezes"] += 1
		l["seguidos"] = 0
		l["espera"] = float(limite.get("a_cada_s", 0.0))
		_dentro += 1
		for p: Dictionary in e["faz"]:
			for verbo: String in p:
				if _faz.has(verbo):
					(_faz[verbo] as Callable).call(p[verbo], contexto)
		_dentro -= 1


func _vale(l: Dictionary, contexto: Dictionary) -> bool:
	var se: Dictionary = l["efeito"].get("se", {})
	if se.has("durante") and not _durante.get(se["durante"], false) or se.has("com") and contexto.get("com", "") != se["com"] \
			or se.has("habilidade") and contexto.get("habilidade", "") != se["habilidade"]:
		return false
	if se.has("alvo") and not (se["alvo"] as Array).any(func(a: String) -> bool: return a in contexto.get("estava", [])) \
			or se.has("sem_apanhar_s") and float(contexto.get("sem_apanhar_s", 0.0)) < float(se["sem_apanhar_s"]):
		return false
	if se.has("pegou") and int(contexto.get("pegou", 0)) < int(se["pegou"]) or se.has("corpo_a_m") and float(contexto.get("corpo_a_m", INF)) > float(se["corpo_a_m"]):
		return false
	if se.has("n_seguidos"):  # por último: só conta o que passou nas outras
		if float(l["desde"]) > float(se.get("entre_eles_s", INF)):
			l["seguidos"] = 0
		l["desde"] = 0.0
		l["seguidos"] += 1
		return int(l["seguidos"]) >= int(se["n_seguidos"])
	return true
