extends CasoDeTeste
## Que jogo se abre e o que se aceita do servidor. A rede, o pacote e a volta atrás provam-se em `../provar_atualizacao.py`.

const ArranqueDeProva := preload("res://nucleo/arranque.gd")
const APK := {"versao": 10, "motor": "m1", "jogo": "x", "endereco": "https://a", "chave": ""}


func _ficha(por_cima := {}) -> Dictionary:
	return {"versao": 11, "motor": "m1", "jogo": "x", "pacote": "x-11.pck", "tamanho": 5, "sha256": "ab".repeat(32)}.merged(por_cima, true)


func teste_que_jogo_se_abre() -> void:
	var e := {"versao": 11.0, "tamanho": 5.0, "motor": "m1", "vaga": "a", "arrancando": false}
	igual(ArranqueDeProva.decidir({}, APK, 0), "apk", "sem pacote")
	igual(ArranqueDeProva.decidir(e, APK, 5), "pacote", "com um mais novo")
	igual(ArranqueDeProva.decidir(e.merged({"arrancando": true}, true), APK, 5), "estragado", "se não chegou ao início")
	for caso: Array in [[e.merged({"versao": 10.0}, true), APK, 5], [e.merged({"versao": 9.0, "arrancando": true}, true), APK, 5], [e, APK, 4], [e, APK, 0],
		[e, APK.merged({"motor": "m2"}, true), 5], [e, APK.merged({"endereco": ""}, true), 5]]:
		igual(ArranqueDeProva.decidir(caso[0], caso[1], caso[2]), "largar", "%s" % [caso])
	igual(ArranqueDeProva.decidir({"versao": "11", "vaga": []}, APK, 5), "apk", "estado estranho")


func teste_o_que_fazer_com_a_ficha() -> void:
	igual(Atualizador.o_que_fazer(_ficha(), APK, 10, []), "baixar", "versão maior")
	igual(Atualizador.o_que_fazer(_ficha(), APK, 11, []), "", "a mesma")
	igual(Atualizador.o_que_fazer(_ficha({"versao": 9}), APK, 10, []), "", "mais velha")
	igual(Atualizador.o_que_fazer(_ficha(), APK, 10, [11.0]), "", "a que já rebentou")
	igual(Atualizador.o_que_fazer(_ficha({"versao": 12}), APK, 10, [11.0]), "baixar", "a seguinte à que rebentou")
	igual(Atualizador.o_que_fazer(_ficha({"motor": "m2"}), APK, 10, []), "instalar", "motor novo")
	igual(Atualizador.o_que_fazer(_ficha({"motor": "m2", "versao": 10}), APK, 10, []), "", "motor novo na mesma versão")
	igual(Atualizador.o_que_fazer(_ficha({"jogo": "y"}), APK, 10, []), "", "de outro jogo")
	igual(Atualizador.o_que_fazer({}, APK, 10, []), "", "sem ficha")


func teste_ficha_estranha_nao_vale() -> void:
	igual(Atualizador.ler_ficha(JSON.stringify(_ficha()).to_ascii_buffer()), _ficha(), "a boa")
	for texto: String in ["", "{", "[]", "<html>não há</html>", "null"]:
		igual(Atualizador.ler_ficha(texto.to_utf8_buffer()), {}, "'%s'" % texto)
	for mal: Dictionary in [{"versao": "11"}, {"versao": -1}, {"versao": 1e12}, {"tamanho": 0}, {"tamanho": 2e9}, {"pacote": "../mundo.pck"}, {"pacote": "http://b/x.pck"},
		{"pacote": "x.json"}, {"pacote": "a b.pck"}, {"sha256": "ab"}, {"motor": null}]:
		igual(Atualizador.ler_ficha(JSON.stringify(_ficha(mal)).to_ascii_buffer()), {}, "%s" % mal)


func teste_so_vale_a_assinatura_da_chave_certa() -> void:
	var c := Crypto.new()
	var chave := c.generate_rsa(2048)
	var publica := chave.save_to_string(true)
	var cru := JSON.stringify(_ficha()).to_ascii_buffer()
	var assinatura := c.sign(HashingContext.HASH_SHA256, _soma(cru), chave)
	confere(Atualizador.assinada(cru, assinatura, publica), "a certa vale")
	confere(not Atualizador.assinada(cru + PackedByteArray([32]), assinatura, publica), "ficha mexida")
	confere(not Atualizador.assinada(cru, assinatura, c.generate_rsa(2048).save_to_string(true)), "outra chave")
	confere(not Atualizador.assinada(cru, PackedByteArray(), publica), "sem assinatura")
	confere(not Atualizador.assinada(cru, assinatura, ""), "sem chave")


func _soma(cru: PackedByteArray) -> PackedByteArray:
	var h := HashingContext.new()
	h.start(HashingContext.HASH_SHA256)
	h.update(cru)
	return h.finish()


## Aqui não há `atualizacao.json`, como na página: nada se liga e a tela de início não mostra botão.
func teste_sem_ajustes_nao_existe() -> void:
	confere(not Arranque.ligado(), "desligado")
	igual([Arranque.versao, Arranque.estado], [0, {}], "não leu nem escreveu")
	var t := TelaDeInicio.new()
	add_child(t)
	t.abrir()
	confere(not t._versao.visible, "sem botão")
	t.queue_free()


## Fechar ainda a carregar não é avaria, mas só uma vez: um pacote que nunca abre não pode viver de ser fechado.
func teste_fechar_com_pressa_perdoa_se_uma_vez() -> void:
	var a: Node = ArranqueDeProva.new()
	a.pasta = "user://atualizacao-de-teste"
	a._em_uso = "a"
	a._pressa_ms = Time.get_ticks_msec() + 9999
	a.estado = {"versao": 11, "vaga": "a", "arrancando": true}
	a.notification(NOTIFICATION_APPLICATION_PAUSED)
	igual(ArranqueDeProva.ler(a.pasta + "/estado.json").get("arrancando"), false, "gravado ao fechar")
	a._adormeceu = true
	a.notification(NOTIFICATION_APPLICATION_RESUMED)
	igual(a.estado["arrancando"], true, "de volta")
	a.estado["perdoada"] = true
	a.notification(NOTIFICATION_APPLICATION_PAUSED)
	igual(ArranqueDeProva.ler(a.pasta + "/estado.json").get("arrancando"), true, "à segunda conta")
	DirAccess.remove_absolute(a.pasta + "/estado.json")
	DirAccess.remove_absolute(a.pasta)
	a.free()


## Em plena luta o pedido fica parado, e depois segue de onde ia.
func teste_em_luta_nao_baixa() -> void:
	var servidor := TCPServer.new()
	igual(servidor.listen(0, "127.0.0.1"), OK, "servidor")
	var a := Atualizador.new()
	add_child(a)
	Arranque.ajustes = {"endereco": "http://127.0.0.1:%d" % servidor.get_local_port()}
	var saiu: Array[PackedByteArray] = []
	(func() -> void: saiu.append(await a._pedir("x", 2000000))).call()
	Arranque.ajustes = {}
	var ligado: StreamPeerTCP
	for i in 600:
		await get_tree().process_frame
		if ligado == null and servidor.is_connection_available():
			ligado = servidor.take_connection()
		if ligado and ligado.get_available_bytes() > 0:
			break
	a.calar(true)
	ligado.put_data("HTTP/1.1 200 OK\r\nContent-Length: 300000\r\n\r\n".to_ascii_buffer())
	var resto := PackedByteArray()
	resto.resize(300000)
	for i in 60:
		if not resto.is_empty():
			resto = resto.slice(ligado.put_partial_data(resto)[1])
		await get_tree().process_frame
	igual((a.get_child(0) as HTTPRequest).get_downloaded_bytes(), 0, "baixado em luta")
	a.calar(false)
	for i in 600:
		if not resto.is_empty():
			resto = resto.slice(ligado.put_partial_data(resto)[1])
		if not saiu.is_empty():
			break
		await get_tree().process_frame
	igual(saiu.map(func(b: PackedByteArray) -> int: return b.size()), [300000], "baixado depois")
	a.queue_free()
