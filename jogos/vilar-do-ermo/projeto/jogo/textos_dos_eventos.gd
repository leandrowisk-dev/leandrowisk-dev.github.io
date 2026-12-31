class_name TextosDosEventos
extends RefCounted
## No código, `nomes` e `covas` (vão assim no save); no que se lê, "gotas" e "poços": servem a qualquer classe.
## O que o jogo diz dos eventos: o recado do grande, as linhas do que acontece, o objetivo, a marca na beira e o mapa.

## [título, linha]. {para} = a cidade; {s} = segundos.
const AVISO := ["A terra vai transbordar", "À volta de {para}, daqui a {s} s"]
const AVISO_DELE := ["Você soltou a Maré Negra", "À volta de {para}, daqui a {s} s"]
const COMECOU := "A terra transborda. Quem cai ali solta gotas"
const ACABOU := "A terra assentou. A mancha ficou maior por dez minutos"
const FIM_PERTO := "Falta um minuto: leve as gotas a um poço"
const LARGOU := "Metade das gotas ficou na terra"
const PEDIDO := "A terra ouviu. Falta pouco"
const FOME := "Maré cheia: solte-a num Santuário"
const CACADA := "A caçada vem por você"
const ONDA := "O espanto correu: vêm mais"
const CACADA_CAIU := "A caçada caiu: %d gotas"
const CALOU := "A batida calou-se"
## Na primeira vez de cada um.
const PRIMEIRA := {
	"transbordo": "Junte gotas da Maré e leve-as aos poços de luz: cada um dá uma peça à sua escolha",
	"nevoeiro": "Há um cabo a bater no nevoeiro. Siga o brilho",
}
const ENCAIXES := {"arma": "Arma", "cabeca": "Cabeça", "peito": "Peito", "bracos": "Braços", "pernas": "Pernas", "pes": "Pés"}


static func frases() -> Array[String]:
	var saida: Array[String] = [COMECOU, ACABOU, FIM_PERTO, LARGOU, PEDIDO, FOME, CACADA, ONDA, CACADA_CAIU, CALOU,
		"Dar Gotas: Faltam gotas para um poço. Leve gotas ao poço: m Siga a batida: de Espanto em"]
	saida.append_array(AVISO)
	saida.append_array(AVISO_DELE)
	for f: String in PRIMEIRA.values() + ENCAIXES.values():
		saida.append(f)
	for ev: Dictionary in (Dados.tabela("eventos")["eventos"] as Dictionary).values():
		saida.append(ev["nome"])
	return saida


static func lugar(ev: EventoDoMapa) -> String:
	var cidade := (ev as Transbordo).cidade if ev is Transbordo else ""
	var l := ev.regiao.lugar(cidade)
	return l.nome if l else ""


static func aviso(ev: EventoDoMapa) -> Array[String]:
	var saida: Array[String] = []
	for t: String in (AVISO_DELE if ev.soltou else AVISO):
		saida.append(t.format({"para": lugar(ev), "s": ceili(ev.falta)}))
	return saida


## Debaixo do nome do lugar, com ele na zona.
static func objetivo(ev: EventoDoMapa) -> String:
	if not ev.correndo():
		return ""
	var ate := ceili(ev.alvo().distance_to(ev.ele().position)) if ev.alvo() != Vector3.INF else 0
	if ev is Transbordo:
		var t := ev as Transbordo
		if ate > 0:
			return "Leve gotas ao poço: %d m" % ate
		return "Faltam %d gotas para um poço" % t.faltam() if t.faltam() > 0 else "Os poços estão cheios"
	return "Siga a batida: %d de %d, %d m" % [(ev as NevoeiroDosRocadores).achou + 1, int(ev.regra["toques"]), ate]


static func relogio(s: float) -> String:
	return "%d:%02d" % [ceili(s) / 60, ceili(s) % 60]


## Na beira da tela, com ele longe.
static func na_beira(ev: EventoDoMapa, metros: int) -> String:
	if ev.fase == EventoDoMapa.Fase.AVISO:
		return "%s em %s: %d m" % [ev.nome(), relogio(ev.falta), metros]
	return "%s, %s: %d m" % [ev.nome(), relogio(ev.falta), metros]


static func no_mapa(ev: EventoDoMapa) -> Array[String]:
	var saida: Array[String] = []
	saida.append(("Começa em %s." if ev.fase == EventoDoMapa.Fase.AVISO else "Acaba em %s.") % relogio(ev.falta))
	if ev is Transbordo:
		var t := ev as Transbordo
		saida.append("Derrube inimigos à volta de %s e leve as gotas aos poços." % lugar(ev))
		if t.nomes > 0:
			saida.append("Tem %d gotas." % t.nomes)
	else:
		saida.append("Siga a batida três vezes.")
	return saida


## [sinal, texto] de cada coisa que se ganha.
static func ganha(ev: EventoDoMapa) -> Array[Array]:
	return [["bau", "Escolha a peça"]] as Array[Array] if ev is Transbordo else [["cranio", "1 lacaio de elite"]] as Array[Array]


## A Fome, na página do mosteiro.
static func fome(quanta: int, cheia: int) -> Array[String]:
	return ["Maré: %d de %d." % [quanta, cheia], "Cheia: solte-a num Santuário e a terra transborda." if quanta >= cheia else "Enche com quem cai longe da terra que já é sua."] as Array[String]
