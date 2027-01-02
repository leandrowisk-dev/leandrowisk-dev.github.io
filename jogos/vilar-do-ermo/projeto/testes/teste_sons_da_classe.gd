extends CasoDeTeste
## O som de todos é de ferro, madeira, couro, cera e fogo; osso, cova e campainha só tocam a mando da ficha do Necromante.

const PASTAS: Array[String] = ["res://interface", "res://cenas", "res://jogo", "res://nucleo", "res://mundo", "res://arte"]


func _roteiros(pasta: String) -> Array[String]:
	var saida: Array[String] = []
	for f in DirAccess.get_files_at(pasta):
		if f.ends_with(".gd"):
			saida.append(pasta + "/" + f)
	for d in DirAccess.get_directories_at(pasta):
		saida.append_array(_roteiros(pasta + "/" + d))
	return saida


func _ha(nome: String) -> bool:
	return Som.nomes().any(func(n: String) -> bool: return n == nome or n.begins_with(nome + "_") and n.right(1).is_valid_int())


## Quem pedir no código de todos um som da pasta de uma classe, pede um que não há em `sons/`.
func teste_o_codigo_de_todos_so_pede_sons_de_todos() -> void:
	var pede := RegEx.create_from_string("(?:Som\\.tocar|_espacado)\\(\"([^\"]+)\"|_de_quem_joga\\(\"[^\"]+\", \"([^\"]+)\"|else \"([a-z_]+)\"")
	var quantos := 0
	for pasta in PASTAS:
		for r in _roteiros(pasta):
			var texto := FileAccess.get_file_as_string(r)
			confere(not texto.contains("\"necromante/"), "%s chama um som do Necromante" % r)
			for linha in texto.split("\n"):
				if not (linha.contains("Som.tocar(") or linha.contains("_espacado(") or linha.contains("_de_quem_joga(")):
					continue
				for m in pede.search_all(linha):
					var nome := m.get_string(1) + m.get_string(2) + m.get_string(3)
					if m.get_string(3) != "" and not linha.contains("Som.tocar("):
						continue
					confere(_ha(nome), "%s pede %s, que não é de todos" % [r, nome])
					quantos += 1
	confere(quantos > 80, "só achou %d pedidos" % quantos)
	for t: Dictionary in [SonsDoJogo.DA_QUEDA, SonsDoJogo.NO_LUGAR, SonsDoJogo.NO_EVENTO]:
		for k: String in t:
			confere(_ha(t[k][0]), "%s pede %s" % [k, t[k][0]])


func teste_cada_som_da_ficha_existe_e_tem_quem_o_chame() -> void:
	var codigo := FileAccess.get_file_as_string("res://interface/sons_do_jogo.gd")
	var ficha := Classe.de("necromante")
	for chave: String in ficha["sons"]:
		confere(chave.begins_with("_") or chave.begins_with("habilidade:") or codigo.contains("\"%s\"" % chave), "ninguém chama %s" % chave)
	var usados := SonsDoJogo.nomes_da_classe(ficha)
	for nome in usados:
		confere(ResourceLoader.exists("res://sons/%s.wav" % nome), "falta %s" % nome)
	for arquivo in DirAccess.get_files_at("res://sons/necromante"):
		if arquivo.ends_with(".wav"):
			confere("necromante/" + arquivo.get_basename() in usados, "%s sem uso" % arquivo)


func _tocaram(faz: Callable) -> Array:
	Som.calar()
	Som._toca.clear()
	faz.call()
	return Som._toca.values()


func _as_dele() -> void:
	Eventos.tocou_campainha.emit(Vector3.ZERO)
	Eventos.exercito_avancou.emit(Vector3.ZERO, 3.0, 1.0)
	Eventos.lacaio_erguido.emit(Vector3.ZERO)
	Eventos.lacaio_estourou.emit(Vector3.ZERO, 3.0)
	Eventos.cova_abriu.emit(Vector3.ZERO)
	Eventos.cortejo_erguido.emit(Vector3.ZERO, 3.0)
	Eventos.corpo_recolhido.emit(Vector3.ZERO, 3)
	Eventos.habilidade_pronta.emit(Classe.atual()["ultimate"]["habilidade"])


func _as_de_todos() -> void:
	Eventos.critico.emit(null)
	Eventos.nivel_subiu.emit(2)
	Eventos.lugar_usado.emit("", "")
	Eventos.noticia.emit("")
	Eventos.quarteirao_caiu.emit("", 0)
	Eventos.evento_avisou.emit("")
	Eventos.evento_pedido.emit("")
	Eventos.patio_abriu.emit("bau")


func teste_uma_classe_nova_traz_os_seus() -> void:
	var s := SonsDoJogo.new()
	add_child(s)
	var dele := _tocaram(_as_dele)
	confere(dele.has("necromante/campainha") and dele.has("necromante/caixa_de_ossos") and dele.has("necromante/mortos_correm") and dele.has("necromante/cova") and dele.has("necromante/trevas_prontas"), "o Necromante tem os dele: %s" % [dele])
	s._de_novo.clear()
	var comuns := _tocaram(_as_de_todos)
	igual(comuns, ["critico", "nivel", "achado", "aviso", "tomado", "evento", "acende", "bau"], "os de todos")
	ClasseDeProva.vestir()
	s._de_novo.clear()
	var batida := "res://testes/classe_de_prova/batida"
	var novos := _tocaram(_as_dele)
	igual(novos, [batida, "machado_preso", batida, "corno"], "os da classe de prova, e nada do Necromante")
	s._de_novo.clear()
	igual(_tocaram(_as_de_todos), comuns, "os de todos não mudam com a classe")
	s._de_novo.clear()
	igual(_tocaram(func() -> void: Eventos.golpe_no_ar.emit(null)), ["pa"], "a arma dela no lugar da de todos")
	igual(_tocaram(func() -> void: Eventos.habilidade_saiu.emit("carga", Vector3.ZERO)), [batida], "uma habilidade que só ela tem")
	confere(Som._buscar(batida) != null, "o som dela, fora da pasta de todos")
	ClasseDeProva.despir()
	s.queue_free()
	Som.calar()
