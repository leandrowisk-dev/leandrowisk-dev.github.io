class_name Classe
extends RefCounted
## O que é de uma classe, lido de dados/classes/<id>.json: modelo, corpo, recurso, arma, espaços e habilidades.
## Quem tem um `Heroi` à mão pergunta a ele; aqui é para quem ainda não tem (tela, aquecimento).


static func de(id: String) -> Dictionary:
	return Dados.tabela("classes/" + id)


static func existe(id: String) -> bool:
	return id.is_valid_filename() and FileAccess.file_exists("res://dados/classes/%s.json" % id)


static func inicial() -> String:
	return Dados.tabela("rpg")["classe_inicial"]


## A classe de quem joga neste aparelho. Hoje há uma só.
static func atual() -> Dictionary:
	return de(inicial())


## As habilidades nos espaços à mostra, na ordem.
static func a_mostra(classe: Dictionary) -> Array[String]:
	var saida: Array[String] = []
	for e: Dictionary in classe["espacos"] + [classe["ultimate"]]:
		if not e.get("escondido", false) and e["habilidade"] != "":
			saida.append(e["habilidade"])
	return saida


## As Supremas da classe, a de sempre primeiro. Só se leva uma.
static func supremas(classe: Dictionary) -> Array[String]:
	var saida: Array[String] = [classe["ultimate"]["habilidade"]]
	saida.append_array(classe["ultimate"].get("outras", []))
	return saida


static func e_suprema(habilidade: String) -> bool:
	return habilidade != "" and habilidade in supremas(atual())


## Todas as que já existem no jogo, estejam ou não na barra: as dos espaços primeiro.
static func do_jogo(classe: Dictionary) -> Array[String]:
	var saida := a_mostra(classe)
	for h: String in classe["habilidades"]:
		if h not in saida and int(classe["habilidades"][h]["fatia"]) <= Heroi.FATIA:
			saida.append(h)
	return saida


## O texto da habilidade com os números do grau `g` (1 a 5; 6 com peça).
static func diz(id: String, g: int) -> String:
	var i := Arvore.item(id)
	var texto: String = i["diz"]
	for campo: String in i["valores"]:
		texto = texto.replace("{%s}" % campo, ("%.2f" % Arvore.valor(id, campo, g)).rstrip("0").trim_suffix(".").replace(".", ","))
	return texto
