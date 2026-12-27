class_name TextosDosLugares
extends RefCounted
## O que a tela diz de cada tipo de lugar. `primeira`: uma frase, na primeira vez. `mapa`: o que se faz. `premio`: o que se ganha.
## `ganha`: o mesmo no cartão, [sinal, texto].

const TEXTOS := {
	"cemiterio": {"primeira": "Toque a campainha e pise as covas na ordem em que acendem", "mapa": "Repita a ordem das covas.", "premio": "Um lacaio de elite.", "ganha": [["cranio", "1 lacaio de elite"]]},
	"carvoaria": {"primeira": "O forno dá um escudo. Quanto mais fica, maior ele é, e mais gente vem", "mapa": "Aguente 20 s junto ao forno.", "premio": "Um escudo de 40 por 1 min e uma peça mágica.", "ganha": [["defesa", "Escudo de 40 por 1 min"], ["espada", "1 peça mágica"]]},
	"anta": {"primeira": "Deixe um lacaio em cada laje: a pedra da entrada desce", "mapa": "Pese as três lajes com lacaios.", "premio": "Uma peça rara.", "ganha": [["bau", "1 peça rara"]]},
	"ermida": {"primeira": "Os seus não entram aqui, e a vida foge. Apague as cinco velas de uma vez", "mapa": "Sozinho, apague as cinco velas.", "premio": "+5 de vida máxima para sempre.", "ganha": [["mais", "+5 de vida para sempre"]]},
	"arraial": {"primeira": "Vigias cochilando. Vá devagar: os seus esperam aqui fora", "mapa": "Chegue ao baú sem acordar ninguém.", "premio": "Uma peça rara; mágica se acordarem.", "ganha": [["bau", "1 peça rara; mágica se acordarem"]]},
	"pedreira": {"primeira": "A pedra cai onde você está. Faça-a cair nos veios escuros", "mapa": "Atraia as pedras para os três veios.", "premio": "Uma arma marcada.", "ganha": [["espada", "1 arma marcada"]]},
	"moinho": {"primeira": "Os lacaios abrem a comporta. Depois, bata quando a marca passar", "mapa": "Acerte três batidas no compasso da mó.", "premio": "Lacaios com +20% de dano por 3 minutos.", "ganha": [["cranio", "Lacaios batem +20% por 3 min"]]},
}


## O cartão do mapa: {estado, cor de quem está feito, linhas, ganha}.
static func no_mapa(a: Atividade, feito: bool) -> Dictionary:
	var t: Dictionary = TEXTOS[a.local["tipo"]]
	if a.estado == Atividade.Estado.FEITA:
		return {"estado": "Feito", "feito": true, "linhas": ["O prêmio já é seu."] as Array[String], "ganha": []}
	var linhas: Array[String] = [t["mapa"]]
	if a.local["tipo"] == "carvoaria" and a.estado == Atividade.Estado.FECHADA and not feito:
		linhas = ["Falta esgotar o forno."]
	if a.estado == Atividade.Estado.FECHADA:
		linhas.append("Abre de novo em %s." % a.relogio())
	if a.frio():
		linhas.append("Esta terra já é sua: ficou mais fácil.")
	return {"estado": "Feito, dá para repetir" if feito else "Por fazer", "feito": feito, "linhas": linhas, "ganha": t["ganha"]}


static func frases() -> Array[String]:
	var saida: Array[String] = []
	for t: Dictionary in TEXTOS.values():
		saida.append_array([t["primeira"], t["premio"]])
	saida.append_array(["A pedra não se mexe: faltam lacaios nas lajes", "Tocar Aquecer Deixar Abrir Pegar Apagar Fio novo", "um lacaio de elite, maior e mais forte, é seu", "você sai com o escudo cheio",
		"Acordaram! O baú ainda está lá. Barulho demais: ande devagar", "Toque a campainha no cruzeiro. As covas calaram: voltam em", "Junto à mó, bata quando a marca chegar", "Feito"])
	return saida
