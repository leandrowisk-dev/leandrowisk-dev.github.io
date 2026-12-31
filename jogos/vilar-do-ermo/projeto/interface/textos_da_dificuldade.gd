class_name TextosDaDificuldade
extends RefCounted
## O que se lê de cada dificuldade: a frase da tabela ou, nos Tormentos, os números dela. O perigo e o prêmio saem sempre da tabela.

## Uma frase: "Vida deles +60%, dano +35%, bandos +25%. Peças até Poder 40, Lendária 3%."
static func diz(id: String) -> String:
	return "%s. %s." % [perigo(id), pecas(id)] if Dificuldade.e_tormento(id) else String(Dificuldade.de(id)["diz"])


## O sinal de um Tormento na folha da luta: a coroa de espinhos, com um golpe por cada um. Diz qual é sem ser preciso ler.
static func sinal(id: String) -> String:
	return "s_tormento_%d" % clampi(Dificuldade.tormentos().find(id) + 1, 1, 3)


## "Vida deles +60%, dano +35%, bandos +25%"
static func perigo(id: String) -> String:
	return "%s, bandos %s" % [forca(id), TelaDasOndas.vezes(Dificuldade.de(id)["gente_no_campo"])]


## "Vida deles +60%, dano +35%"
static func forca(id: String) -> String:
	var m := Dificuldade.de(id)
	return "Vida deles %s, dano %s" % [TelaDasOndas.vezes(m["vida_deles"]), TelaDasOndas.vezes(m["dano_deles"])]


## "Peças até Poder 40, Lendária 3%"
static func pecas(id: String) -> String:
	return "Peças até Poder %d, Lendária %s" % [Dificuldade.teto_do_poder(id), chance(id, "lendario")]


static func chance(id: String, raridade: String) -> String:
	return "%s%%" % Itens.numero(100.0 * float(Itens.chances(id)[raridade]))


## O que falta para o abrir.
static func falta(id: String) -> String:
	return "Vença o degrau %d das Ondas" % Dificuldade.pede(id)


## "Tormento 1: vença o degrau 3 das Ondas", do próximo por abrir; "" com todos abertos.
static func proximo(degrau: int) -> String:
	var id := Dificuldade.proxima(degrau)
	return "%s: vença o degrau %d das Ondas" % [Dificuldade.nome(id), Dificuldade.pede(id)] if id != "" else ""
