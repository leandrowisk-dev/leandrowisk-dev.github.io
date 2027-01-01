class_name TextosDosLugares
extends RefCounted
## O que a tela diz de cada tipo de lugar. `primeira`: uma frase, na primeira vez. `mapa`: o que se faz. `premio`: o que se ganha.
## `ganha`: o mesmo no cartão, [sinal, texto]; vazio = o que a ficha da classe diz (`ganha()`). Nada aqui pode servir a uma classe só.

const TEXTOS := {
	"cemiterio": {"primeira": "Toque a campainha e pise as covas na ordem em que acendem", "mapa": "Repita a ordem das covas.", "premio": "Um reforço da sua classe.", "ganha": []},
	"carvoaria": {"primeira": "O forno dá um escudo. Quanto mais fica, maior ele é, e mais gente vem", "mapa": "Aguente 20 s junto ao forno.", "premio": "Um escudo de 40 por 1 min e uma peça mágica.", "ganha": [["defesa", "Escudo de 40 por 1 min"], ["espada", "1 peça mágica"]]},
	"anta": {"primeira": "Ponha peso nas três lajes: a pedra da entrada desce", "mapa": "Pise as três lajes antes que a primeira suba.", "premio": "Uma peça rara.", "ganha": [["bau", "1 peça rara"]]},
	"ermida": {"primeira": "Os seus não entram aqui, e a vida foge. Apague as cinco velas de uma vez", "mapa": "Sozinho, apague as cinco velas.", "premio": "+5 de vida máxima para sempre.", "ganha": [["mais", "+5 de vida para sempre"]]},
	"arraial": {"primeira": "Vigias cochilando. Vá devagar: os seus esperam aqui fora", "mapa": "Chegue ao baú sem acordar ninguém.", "premio": "Uma peça rara; mágica se acordarem.", "ganha": [["bau", "1 peça rara; mágica se acordarem"]]},
	"pedreira": {"primeira": "A pedra cai onde você está. Faça-a cair nos veios escuros", "mapa": "Atraia as pedras para os três veios.", "premio": "Uma arma marcada.", "ganha": [["espada", "1 arma marcada"]]},
	"moinho": {"primeira": "Bata na comporta até abrir. Depois, bata quando a marca passar", "mapa": "Acerte três batidas no compasso da mó.", "premio": "Fio novo: mais dano por 3 minutos.", "ganha": []},
}


## O artigo de cada nome, para dentro de uma frase. Povoação que não está aqui diz-se sem ele ("Vencer Pedralva da Feira").
const ARTIGOS := {"cemiterio": "as", "carvoaria": "a", "anta": "a", "ermida": "a", "arraial": "o", "pedreira": "a", "moinho": "o", "casal_do_souto": "o"}


## "as Covas dos Roçadores". `qual` = o tipo do lugar do campo, ou o id da povoação.
static func com_artigo(qual: String, nome: String) -> String:
	return "%s %s" % [ARTIGOS[qual], nome] if ARTIGOS.has(qual) else nome


## O que se ganha neste tipo de lugar. O reforço e o fio são de cada classe.
static func ganha(tipo: String) -> Array:
	var c := Classe.atual()
	match tipo:
		"cemiterio":
			return [do_reforco()]
		"moinho":
			return [[c["fio"]["sinal"], do_fio("texto")]]
	return TEXTOS[tipo]["ganha"]


static func do_reforco() -> Array:
	var r: Dictionary = Classe.atual()["reforco"]
	return [r["sinal"], r["texto"]]


## `qual`: "texto" (no cartão) ou "ganhou" (ao receber).
static func do_fio(qual: String) -> String:
	var regra: Dictionary = Dados.tabela("locais")["tipos"]["moinho"]["premio"]["fio"]
	return String(Classe.atual()["fio"][qual]).format({"pct": int(regra["pct"]), "min": roundi(float(regra["dura_s"]) / 60.0)})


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
	return {"estado": "Feito, dá para repetir" if feito else "Por fazer", "feito": feito, "linhas": linhas, "ganha": ganha(a.local["tipo"])}


static func frases() -> Array[String]:
	var saida: Array[String] = []
	for t: Dictionary in TEXTOS.values():
		saida.append_array([t["primeira"], t["premio"]])
	saida.append_array(["A pedra não se mexe: falta peso em 1 laje lajes", "Lajes com peso: sobe em s", do_fio("texto"), do_fio("ganhou"), do_reforco()[1], "Tocar Aquecer Deixar Abrir Pegar Apagar Fio novo", Classe.atual()["reforco"]["ganhou"], "você sai com o escudo cheio",
		"Acordaram! O baú ainda está lá. Barulho demais: ande devagar", "Toque a campainha no cruzeiro. As covas calaram: voltam em", "Junto à mó, bata quando a marca chegar", "Feito"])
	return saida
