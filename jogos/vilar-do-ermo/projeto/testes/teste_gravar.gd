extends CasoDeTeste
## O Livro de poderes e Gravar no Rui (livro/lendarios-e-ultimate.md, 5 a 8, e critérios 4 e 5).


func _heroi(ouro := 9999, ferro := 99) -> Heroi:
	var h := Heroi.new()
	h.ouro = ouro
	h.ferro = ferro
	return h


func _peca(rara: String, poder: int, encaixe := "peito", extras := {}) -> Dictionary:
	return Itens.feita(encaixe, poder, "couro_do_coveiro", rara, extras)


func _com(id: String, sorte: float, encaixe := "peito", poder := 20) -> Dictionary:
	return Poderes.por(_peca("lendario", poder, encaixe), id, sorte)


func teste_desmanchar_uma_lendaria_poe_o_poder_no_livro_com_a_melhor_sorte() -> void:
	var h := _heroi(0, 0)
	for s: float in [0.4, 0.8, 0.2]:
		h.guardar(_com("ferro_preso", s))
		igual(Oficina.desmanchar(h, h.bolsa[0]), 12, "o Ferro de sempre")
	igual(h.livro, {"ferro_preso": 0.8}, "fica a melhor")


func teste_gravar_numa_rara_de_poder_30_custa_750_e_6_e_o_livro_nao_gasta() -> void:
	var h := _heroi(750, 6)
	h.livro = {"ferro_preso": 0.5}
	var item := _peca("raro", 30, "peito", {"vida_maxima": 20.0, "dano_pct": 5.0})
	h.guardar(item)
	confere(Oficina.gravar(h, item, "ferro_preso"), "gravou")
	igual([h.ouro, h.ferro, h.livro], [0, 0, {"ferro_preso": 0.5}], "preço, e o poder continua no Livro")
	igual([item["raridade"], item["nasceu"], item["poder_lendario"], item["extras"]], ["lendario", "raro", {"id": "ferro_preso", "sorte": 0.5}, {"vida_maxima": 20.0, "dano_pct": 5.0}], "Lendária, com as duas linhas")
	confere(not Oficina.gravar(h, item, "ferro_preso"), "sem ouro não grava")


func teste_rara_gravada_tem_os_precos_de_rara() -> void:
	var h := _heroi()
	h.livro = {"ferro_preso": 0.5}
	var item := _peca("raro", 20)
	h.guardar(item)
	var antes := [Precos.venda(item), Precos.desmancha(item), Precos.melhorar(item), Precos.trocar(item)]
	Oficina.gravar(h, item, "ferro_preso")
	igual([Precos.venda(item), Precos.desmancha(item), Precos.melhorar(item), Precos.trocar(item)], antes, "vender, desmanchar, melhorar e trocar")
	h.ferro = 0
	igual([Oficina.desmanchar(h, item), h.ferro], [5, 5], "o Ferro de uma Rara")


func teste_gravar_por_cima_manda_o_antigo_para_o_livro() -> void:
	var h := _heroi()
	h.livro = {"ferro_preso": 0.5}
	var item := _com("passo_de_claustro", 0.9)
	h.guardar(item)
	h.vestir(0)
	h.trancar(item, true)
	confere(Oficina.gravar(h, item, "ferro_preso"), "vestida e trancada: grava-se")
	igual([Poderes.da_peca(item), h.livro], ["ferro_preso", {"ferro_preso": 0.5, "passo_de_claustro": 0.9}], "o antigo no Livro")
	confere(h.registro.ligado("poder:ferro_preso") and not h.registro.ligado("poder:passo_de_claustro"), "e já vale o novo")
	confere(not item.has("nasceu"), "nasceu Lendária")
	igual(Oficina.desmanchar(h, item), 0, "trancada ou vestida não se desmancha")


func teste_o_que_nao_se_grava() -> void:
	var h := _heroi()
	h.livro = {"ferro_preso": 0.5, "lamina_larga": 0.5}
	igual(Oficina.porque_nao_grava(h, _peca("magico", 20), "ferro_preso"), "Só em peça Rara ou Lendária", "Mágica")
	igual(Oficina.porque_nao_grava(h, _peca("raro", 20), "lamina_larga"), "Não vai nesta peça", "de ataque no peito")
	igual(Oficina.porque_nao_grava(h, _peca("raro", 20), "fila_sem_fim"), "Ainda não está no Livro", "não o tem")
	igual(Oficina.porque_nao_grava(h, _com("ferro_preso", 0.5), "ferro_preso"), "Já está aqui", "o mesmo número")
	igual(Oficina.porque_nao_grava(h, _com("ferro_preso", 0.3), "ferro_preso"), "", "o do Livro é melhor")
	igual(Oficina.do_livro_para(h, _peca("raro", 20)), ["ferro_preso"], "os que vão no peito")


func teste_lendaria_antiga_sem_poder_aceita_gravar() -> void:
	var h := _heroi()
	h.livro = {"ferro_preso": 0.5}
	var item := _peca("lendario", 20)
	h.guardar(item)
	igual([Poderes.da_peca(item), Itens.serve(item)], ["", true], "sem poder, continua a ser peça")
	igual(Oficina.desmanchar(_heroi(), item), 0, "")
	confere(Oficina.gravar(h, item, "ferro_preso"), "grava")


func teste_livro_e_poderes_voltam_do_save() -> void:
	var h := _heroi()
	h.livro = {"ferro_preso": 0.5}
	h.equipado["pernas"] = _com("fila_sem_fim", 0.33, "pernas")
	h.nivel = 9
	h.pontos = 1
	h.escrever(Poderes.de("fila_sem_fim")["muda"])
	var d: Dictionary = JSON.parse_string(JSON.stringify(h.to_dict()))
	d["livro"]["coisa_nova"] = 0.2
	d["bolsa"] = [_com("ferro_preso", 0.1).merged({"poder_lendario": {"id": "coisa_nova", "sorte": 0.2}}, true)]
	var outro := Heroi.new()
	outro.from_dict(d)
	igual([outro.livro, outro.equipado["pernas"]["poder_lendario"]], [{"ferro_preso": 0.5}, {"id": "fila_sem_fim", "sorte": 0.33}], "Livro e peça")
	confere(outro.registro.ligado("poder:fila_sem_fim"), "ligado ao abrir")
	igual([outro.bolsa.size(), outro.guardadas.size()], [0, 1], "peça com poder que este jogo não conhece espera guardada")
