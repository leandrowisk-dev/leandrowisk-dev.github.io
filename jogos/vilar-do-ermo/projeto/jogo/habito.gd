class_name Habito
extends RefCounted
## O jeito de lutar que a vila já conhece. Conta o dano da última conquista por três fontes; a que mais passa do seu
## limite vira hábito, e as cidades livres respondem a ela. É incômodo, nunca proibição.

const FONTES: Array[String] = ["estalar", "lacaios", "golpe"]
const FRASES := {"estalar": "Já sabem dos ossos que estalam", "lacaios": "Vêm aos ossos primeiro", "golpe": "Vêm atrás do frade"}
## Quem pode dar lugar a um dos que respondem.
const COMUNS: Array[String] = ["vizinha", "ajudante", "restolha"]


static func regra(qual: String) -> Dictionary:
	return Dados.tabela("defesas")["habito"].get(qual, {})


## `golpes` = {fonte: dano feito}. "" = nenhuma passou do limite.
static func de(golpes: Dictionary) -> String:
	if not Dados.tabela("defesas")["habito"]["ligada"]:
		return ""
	var total := 0.0
	for f in FONTES:
		total += float(golpes.get(f, 0.0))
	var melhor := ""
	var passou := 0.0
	for f in FONTES:
		var r := regra(f)
		var sobra := float(golpes.get(f, 0.0)) / maxf(total, 1.0) - float(r["parte_minima"])
		if r["ligada"] and sobra >= 0.0 and (melhor == "" or sobra > passou):
			melhor = f
			passou = sobra
	return melhor


## Um comum de cada quarteirão dá lugar a quem responde. Não mexe em quem guarda vaga na linha nem, se der, na emboscada.
static func trocar(qual: String, quarteiroes: Array) -> void:
	var r := regra(qual)
	if not r.has("troca_por"):
		return
	for q: Array in quarteiroes:
		var fila: Array = []
		for b: Bando in q:
			for m in b.membros:
				if m["tipo"] in COMUNS and not m.has("vaga"):
					fila.append([int(b.escondido) * 2 + int(m["de_casa"]), m])
		for custo in 4:
			var achou := fila.filter(func(p: Array) -> bool: return p[0] == custo)
			if not achou.is_empty():
				for p: Array in achou.slice(0, int(r["por_quarteirao"])):
					p[1]["tipo"] = r["troca_por"]
					p[1]["responde"] = true
				break
