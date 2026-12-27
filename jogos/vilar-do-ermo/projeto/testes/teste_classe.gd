extends "res://testes/caso_de_partida.gd"
## A classe vem de dados: modelo, recurso, arma, espaços e habilidades. O código só conhece o verbo.


func teste_o_que_e_do_heroi_vem_da_classe() -> void:
	await abrir()
	var c := Classe.de("necromante")
	igual([p.frade.ator.slug, p.frade.vida_maxima, p.frade.dano], [c["slug"], int(c["vida"]), int(c["dano_base"])], "modelo, vida e dano")
	igual([p.frade.alcance, p.frade.cone, p.frade.ritmo_ataque], [7.0, 0.99, 1.1], "o golpe de hoje, vindo do tipo de arma")
	igual((p.frade as Frade).habilidades, ["estilhaco", "avancar", "estalar", "cortejo"] as Array[String], "habilidades")
	await fechar()


func teste_quatro_espacos_e_a_ultimate_escondida() -> void:
	var c := Classe.atual()
	igual([(c["espacos"] as Array).size(), Classe.a_mostra(c).size()], [4, 4], "espaços e os que aparecem")
	confere(c["ultimate"]["escondido"], "a Ultimate devia estar escondida")
	var h := Heroi.new()
	igual([h.no_espaco(0), h.no_espaco(3), h.no_espaco(9)], ["estilhaco", "cortejo", ""], "habilidade de cada espaço")
	var hud := Hud.new()
	add_child(hud)
	await passos(1)
	igual(hud.find_children("*", "BotaoAcao", true, false).filter(func(b: Control) -> bool: return b.visible).size(), 7, "botões na tela")
	# chegam aos poucos: nível 1 tem só o Estilhaço; o quarto espaço vem no 5
	for caso: Array in [[1, 4], [2, 5], [3, 6], [5, 7]]:
		var novo := Heroi.new()
		novo.nivel = caso[0]
		hud.heroi = novo
		hud._atualizar_heroi()
		igual(hud.find_children("*", "BotaoAcao", true, false).filter(func(b: Control) -> bool: return b.visible).size(), caso[1], "botões no nível %d" % caso[0])
	hud.queue_free()


func teste_toda_habilidade_a_mostra_tem_verbo_texto_e_animacao() -> void:
	var c := Classe.atual()
	var verbos := FileAccess.get_file_as_string("res://jogo/frade.gd")
	for id in Classe.a_mostra(c):
		var h: Dictionary = c["habilidades"][id]
		confere(verbos.contains("\"%s\":" % h["faz"]), "%s: o verbo %s não existe" % [id, h["faz"]])
		for g in 3:
			confere(not Classe.diz(h, g).contains("{"), "%s: sobrou campo no texto: %s" % [id, Classe.diz(h, g)])
	igual(Classe.diz(c["habilidades"]["estalar"], 1), "Um corpo no chão estoura: 20 de dano em 3,3 m", "texto de antes")


## Uma classe inventada, com outro nome de habilidade no mesmo verbo: o jogo a usa sem mudar código.
func teste_habilidade_de_outro_nome_funciona_pelo_verbo() -> void:
	await abrir()
	var f := p.frade as Frade
	var hs: Dictionary = f.comando.heroi.habilidades()
	hs["grito"] = (hs["avancar"] as Dictionary).duplicate(true)
	f.habilidades = ["grito"]
	var l := p.nascer_lacaio(f.position + Vector3(0, 0, 1), f.position) as Lacaio
	p.lacaios.append(l)
	await ate(func() -> bool: return l.pronto)
	f.pedir("grito")
	confere(await ate(func() -> bool: return p.avancando(), 2.0), "o verbo não valeu")
	igual(p.ordem["habilidade"], "grito", "quem mandou")
	hs.erase("grito")
	await fechar()


func teste_a_arma_diz_como_se_bate_e_com_que_elemento() -> void:
	var h := Heroi.new()
	igual([h.arma()["nome"], h.elemento_da_arma()], ["Cajado", ""], "sem peça, a da classe, de osso")
	h.equipado["arma"] = Itens.feita("arma", 10, "baculo").merged({"elemento": "frio"})
	igual([h.arma()["nome"], h.elemento_da_arma()], ["Cajado", "frio"], "a Campainha é um cajado; o elemento é o da peça")
	await abrir()
	p.heroi.equipado["arma"] = h.equipado["arma"]
	var c := p.criar_campones("cepo", p.frade.position + Vector3(0, 0, -1.2), true)
	p.frade.pedir("atacar")
	await ate(func() -> bool: return c.vida < c.vida_maxima, 2.0)
	igual([c.ultimo_elemento, c.ultimo_com], ["frio", "golpe"], "o que o golpe trazia")
	await fechar()


func teste_copia_do_simulador_e_igual_a_da_classe() -> void:
	var copia: Dictionary = Dados.tabela("rpg")["habilidades"]
	for id: String in Classe.atual()["habilidades"]:
		if id == Classe.atual()["ultimate"]["habilidade"]:  # o simulador não a tem: quem a mede é o piloto
			continue
		igual(copia[id]["por_grau"], Classe.atual()["habilidades"][id]["por_grau"], id)
