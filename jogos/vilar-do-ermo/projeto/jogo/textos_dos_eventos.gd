class_name TextosDosEventos
extends RefCounted
## O que o jogo diz dos eventos: o recado do grande, as linhas do que acontece, o objetivo, a marca na beira e o mapa.

## [título, linha]. {para} = a cidade; {s} = segundos.
const AVISO := ["A terra vai transbordar", "À volta de {para}, daqui a {s} s"]
const AVISO_DELE := ["Você soltou o Transbordo", "À volta de {para}, daqui a {s} s"]
const COMECOU := "A terra transborda. Quem cai ali solta nomes"
const ACABOU := "A terra assentou. A mancha ficou maior por dez minutos"
const FIM_PERTO := "Falta um minuto: dê os nomes a uma cova"
const LARGOU := "Metade dos nomes ficou na terra"
const PEDIDO := "A terra ouviu. Falta pouco"
const FOME := "Fome cheia: segure Corpo num marco e a terra transborda"
const CACADA := "A caçada vem por você"
const ONDA := "O espanto correu: vêm mais"
const CACADA_CAIU := "A caçada caiu: %d nomes"
const PISTA := "Contaram onde se juntam a seguir: %s"
const PISTA_JA := "Contaram onde está o fogo deles"
const FICARAM := "Os lumes ficaram: a guarda dali perdeu a raiz"
const CALOU := "A batida calou-se"
## Na primeira vez de cada um.
const PRIMEIRA := {
	"transbordo": "Junte nomes e leve-os às covas de luz: cada uma dá uma peça à sua escolha",
	"nevoeiro": "Há um cabo a bater no nevoeiro. Siga o brilho",
	"lumes": "Acenderam lume numa rua sua. Apague as cinco janelas",
}
const ENCAIXES := {"arma": "Arma", "cabeca": "Cabeça", "peito": "Peito", "bracos": "Braços", "pernas": "Pernas", "pes": "Pés"}


static func frases() -> Array[String]:
	var saida: Array[String] = [COMECOU, ACABOU, FIM_PERTO, LARGOU, PEDIDO, FOME, CACADA, ONDA, CACADA_CAIU, PISTA, PISTA_JA, FICARAM, CALOU,
		"Dar Nomes: Faltam nomes para uma cova. Leve nomes à cova: m Siga a batida: de Apague janelas: Espanto em"]
	saida.append_array(AVISO)
	saida.append_array(AVISO_DELE)
	for f: String in PRIMEIRA.values() + ENCAIXES.values():
		saida.append(f)
	for ev: Dictionary in (Dados.tabela("eventos")["eventos"] as Dictionary).values():
		saida.append(ev["nome"])
	return saida


static func lugar(ev: EventoDoMapa) -> String:
	var cidade := str(ev.get("cidade")) if ev is Transbordo or ev is LumesAJanela else ""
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
			return "Leve nomes à cova: %d m" % ate
		return "Faltam %d nomes para uma cova" % t.faltam() if t.faltam() > 0 else "As covas estão cheias"
	if ev is NevoeiroDosRocadores:
		return "Siga a batida: %d de %d, %d m" % [(ev as NevoeiroDosRocadores).achou + 1, int(ev.regra["toques"]), ate]
	return "Apague %d janelas: %d m" % [(ev as LumesAJanela).acesas(), ate]


## Na beira da tela, com ele longe.
static func na_beira(ev: EventoDoMapa, metros: int) -> String:
	if ev.fase == EventoDoMapa.Fase.AVISO:
		return "%s em %s: %d m" % [ev.nome(), TextosDaGuerra.relogio(ev.falta), metros]
	return "%s, %s: %d m" % [ev.nome(), TextosDaGuerra.relogio(ev.falta), metros]


static func no_mapa(ev: EventoDoMapa) -> Array[String]:
	var saida: Array[String] = []
	saida.append(("Começa em %s." if ev.fase == EventoDoMapa.Fase.AVISO else "Acaba em %s.") % TextosDaGuerra.relogio(ev.falta))
	if ev is Transbordo:
		var t := ev as Transbordo
		saida.append("À volta de %s, a terra solta os nomes de quem a peste levou." % lugar(ev))
		saida.append("Cada queda dá %d. Leve-os às covas e escolha a peça." % int(ev.regra["nomes_por_queda"]))
		if t.nomes > 0:
			saida.append("Tem %d nomes." % t.nomes)
		saida.append("Morrer larga metade deles.")
	elif ev is NevoeiroDosRocadores:
		saida.append("Um cabo bate no nevoeiro. Siga-o três vezes e ganhe um lacaio maior.")
	else:
		saida.append("Lume em %d janelas de %s." % [(ev as LumesAJanela).acesas(), lugar(ev)])
		saida.append("Apague todas e saberá onde se juntam. Se arderem até ao fim, a guarda perde a raiz.")
	return saida


## A Fome, na página do mosteiro.
static func fome(quanta: int, cheia: int) -> Array[String]:
	return ["Fome: %d de %d." % [quanta, cheia], "Cheia: segure Corpo num marco e a terra transborda." if quanta >= cheia else "Enche com quem cai longe do seu chão frio."] as Array[String]
