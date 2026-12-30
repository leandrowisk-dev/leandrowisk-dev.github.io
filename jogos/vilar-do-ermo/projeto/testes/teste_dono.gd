extends "res://testes/caso_de_partida.gd"
## Lacaio, alvo e recurso têm dono. Aqui entram dois heróis em cena, para provar que nada procura "o" herói.

var outro: Frade


func _dois() -> void:
	await abrir()
	var c := Comando.new()
	c.heroi.nos = {"golpe": 3}
	outro = Frade.novo(p, p.frade.position + Vector3(0, 0, -7), c)
	c.quem = outro
	p.receber_comando(c)
	p.add_child(outro)
	await passos(1)


func _lacaio_de(quem: Lutador) -> Lacaio:
	var l := p.nascer_lacaio(quem.position + Vector3(0, 0, 1.2), quem.position, false, quem) as Lacaio
	p.lacaios.append(l)
	await ate(func() -> bool: return l.pronto)
	return l


func teste_lacaio_tem_dono_e_segue_o_dele() -> void:
	await _dois()
	var meu := await _lacaio_de(p.frade)
	var dele := await _lacaio_de(outro)
	igual([meu.dono, dele.dono], [p.frade, outro] as Array, "donos")
	igual([p.contas(), p.contas(outro)], [1, 1], "contas de cada um")
	outro.position += Vector3(0, 0, -5)
	await jogar(3.0)
	confere(dele.distancia(outro) < 3.5, "o lacaio do outro não o seguiu: %.1f m" % dele.distancia(outro))
	confere(meu.distancia(p.frade) < 3.5, "o meu lacaio foi embora")
	await fechar()


func teste_ordem_vale_so_para_os_lacaios_de_quem_mandou() -> void:
	await _dois()
	var meu := await _lacaio_de(p.frade)
	var dele := await _lacaio_de(outro)
	var regra := (outro as Frade).regra_de("avancar")
	p.mandar_avancar(outro.position + Vector3(0, 0, -6), null, regra, outro)
	igual([meu.comando.avancando(), dele.comando.avancando(), p.avancando()], [false, true, false], "quem avança")
	await jogar(0.2)
	confere(dele.velocidade > meu.velocidade, "só o mandado corre")
	await fechar()


func teste_mana_por_queda_e_estalo_vao_para_o_dono() -> void:
	await _dois()
	var dele := await _lacaio_de(outro)
	await _lacaio_de(p.frade)
	for c in p.comandos:
		c.heroi.equipado["bracos"] = Itens.feita("bracos", 10, "couro_do_coveiro", "magico", {"mana_por_abate": 3})
	(p.frade as Frade).mana = 50.0
	(outro as Frade).mana = 50.0
	var c := p.criar_campones("restolha", dele.position + Vector3(0, 0, -1), true)
	c.apanhar(999, dele)
	igual([roundi((p.frade as Frade).mana), roundi((outro as Frade).mana)], [50, 53], "a mana da queda")
	p._corpo_antigo(outro.position + Vector3(0, 0, -2), p.comando_de(outro))
	var gastos: Array = []
	p.corpos[-1].sumiu.connect(func(_c: Corpo) -> void: gastos.append(true))
	(outro as Frade).comando.heroi.nos.merge({"estalar": 1, "estalar_mana": 1})
	for x in 3:
		p.criar_campones("cepo", outro.position + Vector3(x - 1, 0, -2.5), true).vida = 900
	p.meu.mana_devolvida = Torneira.new(5.0)
	(outro as Frade).mana = 50.0
	p.estalar_corpo((outro as Frade).regra_de("estalar"), outro)
	igual([p.contas(outro), p.contas(), gastos.size(), roundi((outro as Frade).mana)], [1, 1, 1, 59], "estala um corpo, e a mana dele é do outro")
	await fechar()


func teste_inimigo_escolhe_o_heroi_mais_perto() -> void:
	await _dois()
	var c := p.criar_campones("restolha", outro.position + Vector3(0, 0, -3), true)
	igual(c._escolher_alvo(), outro, "alvo de quem está ao lado do outro")
	outro.apanhar(9999, c)
	igual(c._escolher_alvo(), p.frade, "com o outro caído")
	confere(p.e_heroi(outro) and not p.e_heroi(c) and not p.e_heroi(null), "quem é herói")
	await fechar()


func teste_corpo_fica_com_quem_o_usa_ate_largar() -> void:
	await abrir()
	var corpo := await por_corpo("restolha")
	igual(corpo.dono, null, "caído é de quem chegar")
	corpo.usar(p.frade)
	igual([corpo.dono, corpo.usavel()], [p.frade, false] as Array, "em uso")
	corpo.devolver()
	igual([corpo.dono, corpo.usavel()], [null, true], "largado")
	await fechar()


## A regra escrita: fora do ponto único (Palco e quem monta a partida), ninguém cita o herói deste aparelho.
func teste_ninguem_procura_o_heroi_por_fora() -> void:
	for pasta: String in ["res://jogo", "res://jogo/jeitos", "res://jogo/lugares", "res://jogo/eventos"]:
		for arq in DirAccess.get_files_at(pasta):
			if not arq.ends_with(".gd") or arq in ["palco.gd", "partida.gd", "jornada.gd", "controle.gd", "despojos.gd"]:
				continue
			var texto := FileAccess.get_file_as_string(pasta.path_join(arq))
			for proibido: String in ["partida.frade", "luta.frade", "partida.heroi.", "luta.heroi."]:
				confere(not texto.contains(proibido), "%s usa %s" % [arq, proibido])


## Quem gasta passa por `pagar`, quem cura por `curar`: assim a vida e o recurso podem ser separados num lugar só.
func teste_custo_e_cura_passam_por_um_lugar_so() -> void:
	var fora: Array[String] = []
	for pasta: String in ["res://jogo", "res://jogo/lugares", "res://interface"]:
		for arq in DirAccess.get_files_at(pasta):
			if not arq.ends_with(".gd") or arq in ["frade.gd", "atividade_ermida.gd"]:  # a ermida é frio que fere, não custo
				continue
			if FileAccess.get_file_as_string("%s/%s" % [pasta, arq]).contains(".mudar_vida("):
				fora.append(arq)
	igual(fora, [] as Array[String], "mexem na vida por conta própria")
