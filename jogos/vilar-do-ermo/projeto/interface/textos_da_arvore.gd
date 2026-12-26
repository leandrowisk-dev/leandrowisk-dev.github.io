class_name TextosDaArvore
extends RefCounted
## O que o livro ainda não diz em palavras: o que o último grau de uma passiva faz.

const NO_ULTIMO := {
	"mao_pesada": "depois de derrubar alguém, o golpe seguinte sai 30% mais depressa.",
	"cinza_fina": "habilidade que pega 3 ou mais devolve 10% da recarga dela.",
	"brasa_guardada": "o gole que passa do máximo vira escudo, até 20.",
	"pano_grosso": "o primeiro golpe de cada luta não o faz tropeçar.",
	"ossos_fortes": "quem acaba de se erguer leva metade do dano por 3 s.",
	"lasca_fina": "a pessoa pode ter 4 feridas abertas, e não 3.",
	"lume_que_dura": "quem cai a arder acende 1 vizinho a até 2 m.",
	"fio_novo": "lacaio que derruba alguém bate de novo sem pausa.",
}
const TIPOS := {"habilidade": "Habilidade", "ultimate": "Ultimate: tem botão próprio, fora da barra", "variacao": "Variação", "passiva": "Passiva", "caminho": "Especialização: só uma"}


## [texto, forte] de cada parágrafo sobre um nó.
static func do_no(heroi: Heroi, id: String) -> Array[Array]:
	var i := Arvore.item(id)
	var g := heroi.grau(id)
	var saida: Array[Array] = []
	match i["tipo"]:
		"habilidade", "ultimate":
			var h: Dictionary = heroi.habilidades()[id]
			saida.append([String(i["na_mao"]) + ".", false])
			saida.append([Classe.diz(h, maxi(g, 1) - 1) + ".", true])
			if g > 0 and g < int(i["graus"]):
				saida.append(["Grau %d: %s." % [g + 1, Classe.diz(h, g)], false])
			var recarga := roundi(float((h["por_grau"] as Dictionary).get("recarga_s", [h["recarga_s"]])[mini(maxi(g, 1) - 1, 2 if h["por_grau"].has("recarga_s") else 0)]))
			saida.append([("Recarga %d s. " % recarga if recarga > 0 else "Sem recarga. ") + ("Custa %d de mana." % int(h["mana"]) if int(h["mana"]) > 0 else "Sem custo de mana."), false])
			if heroi.demora_a_mais(id) > 1.0:
				saida.append(["Você leva %d habilidades de ferir: cada uma demora %d%% mais a voltar." % [heroi.quantas_de_ferir(), roundi((heroi.demora_a_mais(id) - 1.0) * 100.0)], false])
			if h.has("teto_por_uso_pct"):
				saida.append(["Tira até %d%% da vida de um chefe por uso. Nada encurta a recarga." % int(h["teto_por_uso_pct"]["chefe"]), false])
		"caminho":
			saida.append([String(i["texto"]) + ".", true])
			saida.append(["Você perde: %s." % i["custa"], false])
			saida.append([String(i["como_se_joga"]) + ".", false])
		_:
			saida.append([String(i["texto"]) + (" por grau." if int(i["graus"]) > 1 and not i.get("por_extenso", false) else "."), true])
			if NO_ULTIMO.has(id):
				saida.append(["No último grau: " + NO_ULTIMO[id], false])
			if i.has("de"):
				saida.append(["Só uma variação de %s por vez." % Arvore.item(i["de"])["nome"], false])
	return saida


## "" ou o aviso de que escrever isto tira outro do lugar.
static func troca(heroi: Heroi, id: String) -> String:
	var sai := heroi.no_lugar_de(id)
	return "Toma o lugar de %s; o ponto dele volta." % Arvore.item(sai)["nome"] if sai != "" and heroi.grau(id) == 0 else ""


static func pontos(n: int) -> String:
	return "nenhum ponto" if n == 0 else ("1 ponto" if n == 1 else "%d pontos" % n)
