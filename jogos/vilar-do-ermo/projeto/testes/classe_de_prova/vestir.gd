class_name ClasseDeProva
extends Node
## Troca a classe de quem joga pela de prova, sem tocar em nada do jogo. Como cena, veste-a e abre o jogo, para o robô o fotografar:
## godot res://testes/classe_de_prova/jogo.tscn -- --robo=... --saida=...

const PASTA := "res://testes/classe_de_prova/"


static func vestir() -> void:
	var prova: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(PASTA + "cavaleiro.json"))
	var c := Classe.de("necromante").duplicate(true)
	for campo: String in ["nome", "quem"]:
		c[campo] = prova[campo]
	(c["recurso"] as Dictionary).merge(prova["recurso"], true)
	for campo: String in ["cara", "reforco", "fio", "sons"]:
		c[campo] = prova[campo]
	Dados._tabelas["classes/cavaleiro"] = c
	Dados.tabela("rpg")["classe_inicial"] = "cavaleiro"
	var oferta: Dictionary = Dados.tabela("poderes")["cidade"]["primeira_oferta"]
	oferta["cavaleiro"] = oferta["necromante"]
	Folhas.de_fora = {"classe_cavaleiro": PASTA, "arco_cavaleiro": PASTA}


static func despir() -> void:
	Dados.tabela("rpg")["classe_inicial"] = "necromante"
	Dados._tabelas.erase("classes/cavaleiro")
	Folhas.de_fora = {}


func _ready() -> void:
	vestir()
	get_tree().change_scene_to_file.call_deferred(ProjectSettings.get_setting("application/run/main_scene"))
