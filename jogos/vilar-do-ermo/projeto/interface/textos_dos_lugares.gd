class_name TextosDosLugares
extends RefCounted
## O que a tela diz de cada tipo de lugar. `primeira`: uma frase, na primeira vez. `mapa`: o que se faz. `premio`: o que se ganha.

const TEXTOS := {
	"cemiterio": {"primeira": "Toque a campainha e pise as covas na ordem em que acendem", "mapa": "Repita a ordem das covas.", "premio": "Um lacaio de elite."},
	"carvoaria": {"primeira": "O forno dá calor além do máximo. Quanto mais fica, mais gente vem", "mapa": "Aguente 20 s junto ao forno.", "premio": "Calor além do máximo e uma peça marcada."},
	"anta": {"primeira": "Deixe um lacaio em cada laje: a pedra da entrada desce", "mapa": "Pese as três lajes com lacaios.", "premio": "Uma peça lavrada."},
	"ermida": {"primeira": "Os seus não entram aqui, e o calor foge. Apague as cinco velas de uma vez", "mapa": "Sozinho, apague as cinco velas.", "premio": "+5 de calor máximo para sempre."},
	"arraial": {"primeira": "Vigias cochilando. Vá devagar: os seus esperam aqui fora", "mapa": "Chegue ao baú sem acordar ninguém.", "premio": "Uma peça lavrada; marcada se acordarem."},
	"pedreira": {"primeira": "A pedra cai onde você está. Faça-a cair nos veios escuros", "mapa": "Atraia as pedras para os três veios.", "premio": "Uma arma marcada."},
	"moinho": {"primeira": "Os lacaios abrem a comporta. Depois, bata quando a marca passar", "mapa": "Acerte três batidas no compasso da mó.", "premio": "Lacaios com +20% de dano por 3 minutos."},
}


## Linhas do livro do mapa, conforme o ponto em que o lugar está.
static func no_mapa(a: Atividade, feito: bool) -> Array[String]:
	var t: Dictionary = TEXTOS[a.local["tipo"]]
	var saida: Array[String] = []
	if a.estado == Atividade.Estado.FEITA:
		saida.append("Feito. O prêmio já é seu.")
		return saida
	if feito:
		saida.append("Feito, e dá para repetir.")
	elif a.local["tipo"] == "carvoaria" and a.estado == Atividade.Estado.FECHADA:
		saida.append("Por fazer: falta esgotar o forno.")
	else:
		saida.append("Por fazer.")
	saida.append(t["mapa"])
	saida.append("Prêmio: " + (t["premio"] as String).left(1).to_lower() + (t["premio"] as String).substr(1))
	if a.estado == Atividade.Estado.FECHADA:
		saida.append("Abre de novo em %s." % a.relogio())
	if a.frio():
		saida.append("Esta terra já é sua: ficou mais fácil.")
	return saida


static func frases() -> Array[String]:
	var saida: Array[String] = []
	for t: Dictionary in TEXTOS.values():
		saida.append_array([t["primeira"], t["premio"]])
	saida.append_array(["A pedra não se mexe: faltam lacaios nas lajes", "Tocar Aquecer Deixar Abrir Pegar Apagar Fio novo", "um lacaio de elite, maior e mais forte, é seu", "você sai com mais calor que o máximo",
		"Acordaram! O baú ainda está lá. Barulho demais: ande devagar", "Toque a campainha no cruzeiro. As covas calaram: voltam em", "Junto à mó, bata quando a marca chegar", "Feito"])
	return saida
