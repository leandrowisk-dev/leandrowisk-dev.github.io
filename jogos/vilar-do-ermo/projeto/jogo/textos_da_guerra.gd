class_name TextosDaGuerra
extends RefCounted
## O que o jogo diz da guerra: recados, linhas do mapa, linha debaixo do objetivo e o cartão do fim.

const SEM_NOMES := "Já ninguém ali se lembra de que as casas eram suas."
const CALADO := "Ficaram calados. Dez minutos."
const LEVA := ["Vem gente pela estrada da serra", "Não são os mesmos. São {n}"]
## [título, linha] do recado grande. {para}, {n}, {conta} e {falta} entram na hora.
const RECADOS := {
	"juntam": ["{n} juntam-se contra {para}", "{conta} Faltam {falta}"],
	"ultima": ["{n} vão contra {para}: vêm todos", "{conta} Apague o fogo deles e o vale cala-se"],
	"esperam": ["Estão todos num fogo só", "São {n}. Apague esse fogo e o vale cala-se"],
	"saiu": ["{n} marcham para {para}!", "{conta} Faltam {falta}"],
	"perto": ["Lá vêm eles pela estrada", "São {n}. Derrube-os aqui ou saia da frente"],
	"chegou": ["{n} chegaram a {para}!", "{conta} Vá lá: têm um minuto para a tomar"],
	"marcha": ["Nenhum deles chegou", "{para} não chegou a vê-los"],
	"defendida": ["{para} continua sua", "Os que vieram caíram na praça e deixaram uma peça"],
	"fogo": ["O fogo deles apagou-se", "{para} fica sossegada por uns minutos"],
	"aguentou": ["{para} aguentou sem você", "Metade da guarda ficou pelo caminho"],
	"fica_o_fogo": ["Nenhum chegou, mas o fogo arde", "Está marcado no Mapa. Apague-o e o vale cala-se"],
	"sozinha": ["{para} aguentou por um fio", "É a sua última: não caiu, mas ficou sem guarda"],
	"caiu": ["{para} já não é sua", "Os seus mortos ficam. O que aprendeu, também"],
}
const ARMARAM := "Já têm ferro na mão. Daqui a um minuto marcham"
const DESISTIRAM := "Eram poucos: desistiram"
const DEIXOU := "Guarda: %d. Aguenta até %d"
const BONS: Array[String] = ["marcha", "defendida", "fogo", "aguentou"]


## No alto da tela, durante o dobre. Chegando a `precisa`, o número já não importa.
static func lacaios_na_praca(ha: int, precisa: int) -> String:
	return "Os seus seguram a praça" if ha >= precisa else ("Traga lacaios à praça: %d de %d" % [ha, precisa])


static func relogio(s: float) -> String:
	return "%d:%02d" % [ceili(s) / 60, ceili(s) % 60]


static func frases() -> Array[String]:
	var saida: Array[String] = [SEM_NOMES, CALADO, ARMARAM, DESISTIRAM, DEIXOU, "Tomam a praça. Você segura. Descanso: Um fogo só. Eram em. O vale calou-se", "só perde a guarda", "aguenta cai", "O fogo deles continua aceso", "Os seus seguram a praça. Traga lacaios à praça: de"]
	saida.append_array(LEVA)
	for t: Array in RECADOS.values():
		saida.append_array(t)
	return saida


static func nome(g: Guerra, cidade: String) -> String:
	var l := g.regiao.lugar(cidade)
	return l.nome if l else ""


## "A guarda aguenta até 10: cai." É sempre o que acontece se ele não for.
static func conta(g: Guerra) -> String:
	if g.alvo == "" or g.guarda(g.alvo) == null:
		return ""
	var ate := g.guarda(g.alvo).aguenta_ate()
	if g.vai_cair():
		return "A guarda aguenta até %d: cai." % ate
	if g.vao() > ate:
		return "É a sua última: só perde a guarda."
	return "A guarda aguenta até %d: aguenta." % ate


## Debaixo do fogo, no mapa.
static func no_fogo(g: Guerra) -> String:
	if not g.tramando():
		return "%d à espera" % g.fogo.restam() if g.fogo.restam() > 0 else "fogo aceso"
	return ("%d ficaram" if g.fase in [Guerra.Fase.MARCHAM, Guerra.Fase.TOMAM] else "%d juntam-se") % g.fogo.restam()


## A linha vermelha debaixo do objetivo.
static func linha(g: Guerra) -> String:
	if g.tregua():
		return "Descanso: %s" % relogio(g.falta)
	if not g.tramando():
		return "O fogo deles continua aceso" if g.fogo.aceso() else ""
	if g.alvo == "":
		return "Um fogo só: %d à espera" % g.fogo.restam()
	if g.vao() == 0:
		return "Apague o fogo: %s" % relogio(g.prazo())
	var fim := "cai" if g.vai_cair() else ("perde a guarda" if g.vao() > g.guarda(g.alvo).aguenta_ate() else "aguenta")
	if g.fase == Guerra.Fase.TOMAM:
		return "Você segura %s: restam %d" % [nome(g, g.alvo), g.vao()] if g.ele_defende() else "Tomam %s: %s (%s)" % [nome(g, g.alvo), relogio(g.prazo()), fim]
	return "%d contra %s: %s (%s)" % [g.vao(), nome(g, g.alvo), relogio(g.prazo()), fim]


## O que o mapa conta de quem se junta ou marcha.
static func no_mapa(g: Guerra, do_fogo: bool) -> Array[String]:
	var saida: Array[String] = []
	if g.tramando() and g.alvo != "":
		var para := nome(g, g.alvo)
		saida.append(("%d têm a praça de %s." if g.fase == Guerra.Fase.TOMAM else "%d vão a %s.") % [g.vao(), para])
		saida.append(conta(g))
		saida.append("Faltam %s." % relogio(g.prazo()))
	if do_fogo:
		if g.ultima:
			saida.append("Estão aqui %d. Apague este fogo e o vale cala-se." % g.fogo.restam())
		else:
			match g.fase:
				Guerra.Fase.JUNTAM:
					saida.append("Ainda não têm ferro. Apague o fogo e acaba aqui.")
				Guerra.Fase.ARMAM:
					saida.append("Já têm ferro. Apague o fogo e acaba aqui.")
				_:
					saida.append("Ficaram %d. Apagá-lo dá uma peça, mas não para quem já marcha." % g.fogo.restam())
		if not g.revelado:
			saida.append("Estão em algum ponto deste círculo. Procure o fumo.")
	elif g.fase == Guerra.Fase.TOMAM:
		saida.append("Vá à praça: com você lá, não a tomam.")
	else:
		saida.append("Derrube todos na estrada e ganhe uma peça boa.")
	return saida


## O que o mapa conta de uma cidade que é dele ou já foi.
static func da_cidade(g: Guerra, cidade: String) -> Array[String]:
	var saida: Array[String] = []
	if g.retomadas.has(cidade):
		var d: Dictionary = g.retomadas[cidade]
		saida.append("A vila tomou-a de volta há %s." % relogio(float(d["ha"])))
		var c: Conquista = g.conquistas[cidade]
		var total := c.quarteiroes.size()
		var com := (c.retomada["quarteiroes"] as Array).size()
		saida.append("Gente armada em %d de %d quarteirões." % [com, total] if total > 1 else "Gente armada no quarteirão.")
		if int(d["nivel"]) < 2:
			saida.append("Em %s reforçam-na mais." % relogio((int(d["nivel"]) + 1) * float(Dados.tabela("resistencia")["retomada"]["reforca_a_cada_s"]) - float(d["ha"])))
		if g.entradas.has(cidade):
			saida.append("Já sabem por onde você entra.")
	elif g.mundo.tomado(cidade):
		if g.fora(cidade):
			saida.append("Já ninguém ali se lembra de que a casa era sua.")
		elif g.guarda(cidade):
			var q := g.guarda(cidade)
			saida.append("%s. Aguenta até %d." % ["%d lacaios de guarda" % q.lacaios if q.lacaios != 1 else "1 lacaio de guarda", q.aguenta_ate()])
		if g.alvo == cidade:
			saida.append("%d vêm contra ela: %s, em %s." % [g.vao(), "cai" if g.vai_cair() else "aguenta", relogio(g.prazo())])
	return saida


## O cartão do fim: as partes somam sempre os que eram.
static func cartao(conta_de: Dictionary, foram_se: int, silencio_s: float) -> String:
	var partes: Array[String] = []
	for par: Array in [["estrada", "caíram na estrada", "caiu na estrada"], ["fogo", "no fogo", "no fogo"], ["praca", "na praça", "na praça"], ["casa", "ficaram a morar no que tomaram", "ficou a morar no que tomaram"]]:
		var n := int(conta_de[par[0]])
		if n > 0:
			var texto: String = par[2] if n == 1 else par[1]
			if partes.is_empty() and par[0] in ["fogo", "praca"]:
				texto = ("caiu " if n == 1 else "caíram ") + texto
			partes.append("%d %s" % [n, texto])
	if foram_se > 0:
		partes.append("%d %s" % [foram_se, "foram-se embora" if foram_se > 1 else "foi-se embora"])
	return "Eram %d. %s. %s de silêncio." % [int(conta_de["entraram"]), ", ".join(partes) if not partes.is_empty() else "Não ficou ninguém", _minutos(silencio_s)]


static func _minutos(s: float) -> String:
	var n := roundi(s / 60.0)
	return "Dez minutos" if n == 10 else ("Um minuto" if n == 1 else "%d minutos" % n)
