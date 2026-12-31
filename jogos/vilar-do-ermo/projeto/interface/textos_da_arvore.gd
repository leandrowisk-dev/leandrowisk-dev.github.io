class_name TextosDaArvore
extends RefCounted
## O que a página Habilidades escreve sobre cada nó.

const TIPOS := {"habilidade": "Habilidade", "ultimate": "Suprema, com botão próprio", "molde": "Sempre com você", "ajuste": "Ajuste", "transformacao": "Transformação", "caminho": "Especialização"}
## Os que não vão à barra: o que cada grau soma.
const DO_GRAU := {"golpe": "O golpe da arma fere %s%% mais", "erguer": "Os lacaios batem %s%% mais e têm %s%% mais vida"}


## [texto, forte] de cada parágrafo sobre um nó.
static func do_no(heroi: Heroi, id: String) -> Array[Array]:
	var i := Arvore.item(id)
	var g := heroi.grau(id)
	var saida: Array[Array] = []
	match i["tipo"]:
		"habilidade", "ultimate":
			var h: Dictionary = heroi.habilidades()[id]
			saida.append([String(i["na_mao"]) + ".", false])
			saida.append([Classe.diz(id, maxi(g, 1)) + ".", true])
			if g > 0 and not heroi.cheio(id):
				saida.append(["Grau %d: %s." % [g + 1, Classe.diz(id, g + 1)], false])
			var recarga := roundi(float(h["recarga_s"]))
			saida.append([("Recarga %d s. " % recarga if recarga > 1 else "Sem recarga. ") + ("Custa %d de mana." % int(h["mana"]) if int(h["mana"]) > 0 else "Sem custo de mana."), false])
			if heroi.demora_a_mais(id) > 1.0:
				saida.append(["Você leva %d habilidades de ferir: cada uma demora %d%% mais a voltar." % [heroi.quantas_de_ferir(), roundi((heroi.demora_a_mais(id) - 1.0) * 100.0)], false])
			if h.has("teto_por_uso_pct"):
				saida.append(["Tira até %d%% da vida de um chefe por uso. Nada encurta a recarga." % int(h["teto_por_uso_pct"]["chefe"]), false])
		"molde":
			saida.append([_do_molde(id, maxi(g, 1)) + ".", true])
			if not heroi.cheio(id):
				saida.append(["Grau %d: %s." % [g + 1, _do_molde(id, g + 1)], false])
		"caminho":
			saida.append([String(i["texto"]) + ".", true])
			saida.append(["Você perde: %s." % i["custa"], false])
			saida.append(["Não gasta ponto. No nível %d cabe outra, de outra família." % int(Arvore.regras()["especializacoes"]["niveis"][-1]), false])
			if i["pede"] != null and i["pede"] not in heroi.abertas():
				saida.append(["Sem %s na barra, não faz nada." % Arvore.item(i["pede"])["nome"], true])
		_:
			saida.append([String(i["texto"]) + ".", true])
			var outras := Arvore.escolhas(i["de"], i["ramo"]).filter(func(e: String) -> bool: return e != id).map(func(e: String) -> String: return Arvore.item(e)["nome"])
			saida.append(["Ou %s. É uma só, e trocar é grátis." % " ou ".join(outras), false])
	return saida


## A linha por cima do nome: o que é, e de quem.
static func que_e(heroi: Heroi, id: String) -> String:
	var i := Arvore.item(id)
	if i.has("ramo"):
		return "%s, %s" % [LugaresDaArvore.nome(i["de"]), {"ajuste_1": "1º ajuste", "ajuste_2": "2º ajuste"}.get(i["ramo"], "transformação")]
	if int(i["graus"]) > 1:
		return "%s, grau %d de %d" % [TIPOS[i["tipo"]].get_slice(",", 0), heroi.grau(id), int(i["graus"])]
	return TIPOS[i["tipo"]]


static func _do_molde(id: String, g: int) -> String:
	var v: Array = (Arvore.item(id)["valores"] as Dictionary).keys().map(func(campo: String) -> String: return str(roundi(Arvore.valor(id, campo, g))))
	return String(DO_GRAU[id]) % v if v.any(func(n: String) -> bool: return n != "0") else "Ainda sem bônus: cada grau soma"


## "" ou o aviso de que escrever isto tira outro do lugar.
static func troca(heroi: Heroi, id: String) -> String:
	var sai := heroi.no_lugar_de(id)
	if sai == "" or heroi.tem(id):
		return ""
	return "Toma o lugar de %s%s." % [Arvore.item(sai)["nome"], "; o ponto dele passa para este" if heroi.custo(sai) > 0 else ""]


static func pontos(n: int) -> String:
	return "nenhum ponto" if n == 0 else ("1 ponto" if n == 1 else "%d pontos" % n)
