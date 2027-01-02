extends Node
## Faz cada coisa do jogo duas vezes e mede o pior quadro da primeira e da segunda.
## `medir_primeiro_uso.py` põe isto como autoload numa cópia exportada; no jogo publicado não existe.
## As listas saem dos dados: inimigo, habilidade, encaixe ou lugar novo entra sozinho.

const JS_ZERAR := "window.__zerar && window.__zerar()"
const JS_LER := "JSON.stringify(window.__ler ? window.__ler() : {})"

var _jogo: Node
var _p: Jornada
var _f: Frade
var _na_web := OS.has_feature("web")
var _antes := 0
var _pior := 0.0
var _quadros := 0
var _por_quadro := Callable()
var _quem: Campones
var _so := ""


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--so="):
			_so = a.trim_prefix("--so=")
	seed(7)
	_rodar()


func _process(_delta: float) -> void:
	var agora := Time.get_ticks_usec()
	if _antes > 0:
		_pior = maxf(_pior, (agora - _antes) / 1000.0)
		_quadros += 1
	_antes = agora
	if _por_quadro.is_valid():
		_por_quadro.call()


func _rodar() -> void:
	while _botao("Começar") == null:
		await get_tree().process_frame
	_jogo = get_tree().current_scene
	for i in 8:  # pronto é quando já se desenha no ritmo, não quando o botão existe
		await get_tree().process_frame
	print("ABRIU %d" % Time.get_ticks_msec())
	await _esperar(1.5)
	_botao("Começar").emit_signal("tocado")  # o botão de verdade: a tela de início tem de sair da frente
	await _ate(func() -> bool: return _jogo.call("estado") == "jogando", 20.0)
	_p = _jogo.get("partida")
	_f = _p.frade
	if _so in ["jogando", "nos_lugares"]:
		await _jogando()
		print("FIM")
		return
	_f.protegido = true
	_p._primeiro.dormir_de_novo()
	_p._primeiro = null
	_p.encontros.clear()
	_p.comecou = true
	await _esperar(2.5)
	for parte: Callable in [_golpe_no_ar, _varre, _vila, _grupo, _venancio, _exercito, _builds, _novas, _oficio, _pecas, _telas, _defesas, _eventos, _cidades, _paisagens, _lugares, _ondas, _avisos, _sons, _elites, _memoria, _placa, _covas, _vale, _retratos]:
		if _so == "" and parte not in [_memoria, _placa, _covas, _vale, _retratos] or parte.get_method().trim_prefix("_") in _so.split(","):
			await parte.call()
	print("FIM")
	Som.calar()
	if not _na_web:
		get_tree().quit()


# --- o que se faz ---

## Uma partida de verdade, do começo, com o piloto dos testes: nada montado à mão.
func _jogando() -> void:
	var piloto: Node = (load("res://testes/piloto_lugares.gd" if _so == "nos_lugares" else "res://testes/piloto_mundo.gd") as GDScript).new()
	if _so == "nos_lugares":  # sem a ordem das cidades ele não sabe que lugares ficam no caminho
		piloto.set("ordem", ["casal_do_souto", "vilar_do_ermo", "pedralva"])
	add_child(piloto)
	piloto.call("preparar", _p, "misturar", 7)
	(_jogo.get("controle") as Node).process_mode = Node.PROCESS_MODE_DISABLED  # senão o direcional parado manda ficar
	for i in 60:
		await _passo("Jogando: trecho %d" % (i + 1), 1, func() -> void: pass, 3.0)
		print("GRUPO trecho %d: %.0f s, %d quedas, %d lacaios, %s" % [i + 1, _p.tempo, _p.quedas, _p.lacaios.size(), _jogo.call("onde_estou")] + " feitos: %s" % [_p.usados])
	piloto.queue_free()


func _golpe_no_ar() -> void:
	await _duas("Venâncio: golpe no ar", func() -> void: _f.pedir("atacar"), 1.0)


## O golpe de cada tipo de arma (`a_vista`), em gente, com cada elemento: o que varre, de perto; o que atira, de longe; e o cabo.
func _varre() -> void:
	var ja: Array[String] = []
	for id: String in Dados.tabela("familias")["arma"]:
		var familia: Variant = Dados.tabela("familias")["arma"][id]
		if not familia is Dictionary or familia["tipo"] in ja:
			continue
		ja.append(familia["tipo"])
		var golpe: Dictionary = Dados.tabela("armas")[familia["tipo"]]["golpe"]
		var a_que: Array[float] = [1.7]
		if golpe.has("tiro"):
			a_que.assign([4.0])
		if golpe.has("cabo"):
			a_que.append(1.2)
		for longe in a_que:
			for e: String in ["", "fogo", "frio"]:
				for vez in [1, 2]:
					_jogo.call("dar_familia", "arma", id, 20)
					if e != "":  # sem elemento é não ter a chave: vazia, a bolsa pede a cor de nada
						_p.heroi.equipado["arma"]["elemento"] = e
						_p.heroi.mudou.emit()
					for i in 4:
						_por("cepo", longe).parado = true
					await _esperar(0.5)
					await _passo("Varre: %s %s a %.0f m" % [id, e, longe], vez, func() -> void: _f.pedir("atacar"), 1.2)
					await _limpar()


func _vila() -> void:
	for tipo: String in Dados.tabela("rpg")["inimigos"]:
		if tipo.begins_with("_"):
			continue
		var nome := tipo.capitalize()
		for vez in [1, 2]:
			await _passo("%s: aparece" % nome, vez, func() -> void: _quem = _por(tipo, 3.0), 0.5)
			await _passo("%s: avista" % nome, vez, func() -> void:
				Eventos.grupo_percebeu.emit("medida")
				_quem.avisar(), 1.0)
			_quem.lutar()
			_quem.parado = true
			if _quem.ficha.has("ordem"):
				await _passo("%s: dá ordem" % nome, vez, func() -> void:
					_quem.estado = Campones.Estado.ORDENA
					_quem.agir("alert")
					Eventos.ordem_anunciada.emit(_quem, 8.0, 1.0), 1.0)
			if _quem.ficha.has("chamar_pelo_nome"):
				await _passo("%s: chama pelo nome" % nome, vez, func() -> void:
					_quem.estado = Campones.Estado.NOMEIA
					_quem.agir("alert")
					Eventos.nome_anunciado.emit(_quem, 7.0, 1.0)
					Eventos.nome_soltou.emit(_f.position), 1.0)
			await _passo("%s: golpeia" % nome, vez, func() -> void: _quem.golpear(_f), 1.4)
			if _quem.investida:
				await _passo("%s: investe" % nome, vez, func() -> void:
					Eventos.risco_anunciado.emit(_quem, 0.4, 6.0, 0.75, 0.6, 0.9)
					Eventos.investida_anunciada.emit(_quem), 1.0)
			await _passo("%s: apanha" % nome, vez, func() -> void: _quem.apanhar(1, _f), 0.6)
			await _passo("%s: cai" % nome, vez, func() -> void: _quem.apanhar(99999, _f), 1.6)
			await _limpar()


## Um grupo inteiro de uma vez, como o jogo faz: entra em cena, percebe e luta.
func _grupo() -> void:
	for vez in [1, 2, 3]:
		var b := Bando.novo(_p, "medida", Vector2(_f.position.x, _f.position.z + 5.0), 0)
		var tipos: Array[String] = ["cepo", "restolha", "ajudante", "vizinha", "ajudante", "vizinha"]
		for i in tipos.size():
			b.por(tipos[i], Vector2(_f.position.x + i - 2.5, _f.position.z + 5.0))
		await _passo("Grupo de 6: entra em cena", vez, func() -> void:
			var t := Time.get_ticks_usec()
			b.montar()
			print("GRUPO montado em %.1f ms" % ((Time.get_ticks_usec() - t) / 1000.0)), 0.8)
		await _passo("Grupo de 6: avista", vez, func() -> void: b.perceber(), 1.5)
		b.dormir_de_novo()
		await _esperar(0.5)


func _venancio() -> void:
	for vez in [1, 2]:
		_quem = _por("vizinha", 1.2)
		await _passo("Venâncio: golpe acerta", vez, func() -> void: _f.pedir("atacar"), 1.0)
		_f.protegido = false
		await _passo("Venâncio: é ferido", vez, func() -> void: _f.apanhar(5, _quem), 0.8)
		_f.vida = 20
		_f._imune = 0.0
		_f._imune_tropeco = 0.0
		await _passo("Venâncio: tropeça", vez, func() -> void: _f.apanhar(19, _quem), 0.8)
		_f.protegido = true
		_quem.apanhar(99999, _f)
		await _ate(func() -> bool: return not _p.corpos.is_empty())
		_f.vida = 60
		await _esperar(0.5)
		await _passo("Venâncio: ergue", vez, func() -> void: _f.pedir("erguer"), 2.6)
		_por("vizinha", 1.2).apanhar(99999, _f)
		await _ate(func() -> bool: return _p.corpos.any(func(c: Corpo) -> bool: return c.usavel()))
		_f.vida = 60
		await _esperar(0.3)
		await _passo("Venâncio: colhe", vez, func() -> void: _f.pedir("colher"), 1.8)
		await _limpar()


func _exercito() -> void:
	await _duas("Lacaio sai do marco", func() -> void: _p.nascer_do_marco(_f.position + Vector3(1, 0, 1)), 1.8)
	await _duas("Lacaio de elite", func() -> void: _p.nascer_do_marco(_f.position + Vector3(-1, 0, 1), true), 1.8)
	await _duas("Sobe de nível", func() -> void: _jogo.call("dar_niveis", 2), 1.2)
	_jogo.call("dar_niveis", 2)
	for h: String in Classe.atual()["habilidades"]:
		if h.begins_with("_") or not _f.habilidades.has(h):
			continue
		for vez in [1, 2]:
			while _p.contas() < 3:
				_p.nascer_do_marco(_f.position + Vector3(1.2, 0, _p.contas() - 1.0))
			for i in 3:
				var c := _por("ajudante", 2.4)
				c.position.x += i - 1.0
				if h == "cortejo":
					c.apanhar(99999, _f)
			_f.vida = _f.vida_maxima
			await _ate(func() -> bool: return _p.lacaios.all(func(l: Lacaio) -> bool: return l.pronto))
			await _esperar(1.2)
			_f.recargas.clear()
			await _passo("Habilidade: %s" % h, vez, func() -> void: _f.pedir(h), 2.2)
			await _limpar()
	await _duas("Lacaio cai", func() -> void: _p.lacaios[0].morrer(), 1.6)


## Árvore, Caminhos, armas de elemento, pá, estados e cova.
func _builds() -> void:
	_jogo.call("dar_niveis", 4)
	for aba: String in Arvore.abas().keys():
		for vez in [1, 2]:
			await _passo("Árvore: %s" % aba, vez, func() -> void: _jogo.call("abrir_arvore", aba), 0.6)
			_jogo.call("_fechar_ficha")
			await _esperar(0.3)
	for arma: Array in [["cajado", "fogo"], ["cajado", "frio"], ["pa", ""]]:
		for vez in [1, 2]:
			await _passo("Arma: %s %s" % arma, vez, func() -> void: _jogo.call("dar_arma", arma[0], arma[1], 10), 0.5)
			_quem = _por("cepo", 1.2)
			for i in 2:
				await _passo("Golpe %d com %s %s" % [i + 1, arma[0], arma[1]], vez, func() -> void: _f.pedir("atacar"), 1.3)
			await _limpar()
	for e: String in ["queimadura", "lentidao", "atordoamento", "sangramento", "congelamento"]:
		for vez in [1, 2]:
			_quem = _por("cepo", 2.0)
			await _passo("Estado: %s" % e, vez, func() -> void: _quem.por_estado(e, 30, _f), 1.0)
			await _limpar()
	_jogo.call("escrever_nos", ["cova_antiga", "estalar", "voto_mao_fria"])
	for vez in [1, 2]:
		_quem = _por("cepo", 3.0)
		_f.vida = _f.vida_maxima
		await _passo("Mão Fria: lâmina", vez, func() -> void: _f.pedir("atacar"), 1.2)
		await _passo("Cova antiga", vez, func() -> void: _jogo.call("abrir_cova_a_frente"), 1.0)
		await _limpar()
	_jogo.call("escrever_nos", ["voto_pira"])
	for vez in [1, 2]:
		_quem = _por("cepo", 2.0)
		_jogo.call("abrir_cova_a_frente")
		await _esperar(1.0)
		await _passo("Pira: estouro de fogo", vez, func() -> void: _jogo.call("estalar_ja"), 1.2)
		await _limpar()
	await _duas("Crítico", func() -> void: Eventos.critico.emit(_f), 0.6)


## Etapa 2b: Sopro, gelo que parte, Vela, Apagar, chão em brasa e o Tenebrário de fogo e de frio.
func _novas() -> void:
	_jogo.call("dar_niveis", 5)
	_jogo.call("dar_exercito", 3)
	_jogo.call("levar", ["sopro", "vela_posta", "apagar", "estilhaco"], ["estilhaco_em_leque"])
	for vez in [1, 2]:
		_jogo.call("montar_leque", 5, 2.6, 80.0)
		_jogo.call("repor_tudo")
		await _passo("Sopro frio", vez, func() -> void: _f.pedir("sopro"), 1.5)
		_jogo.call("repor_tudo")
		await _passo("Sopro frio: congela", vez, func() -> void: _f.pedir("sopro"), 0.9)
		await _passo("O gelo parte", vez, func() -> void: _jogo.call("partir_o_gelo"), 1.0)
		await _passo("Vela posta", vez, func() -> void: _f.pedir("vela_posta"), 4.0)
		await _passo("Apagar", vez, func() -> void: _f.pedir("apagar"), 1.5)
		_jogo.call("repor_tudo")
		await _passo("Estilhaço em leque", vez, func() -> void: _f.pedir("estilhaco"), 1.2)
		await _passo("Chão em brasa", vez, func() -> void: Eventos.chao_ardeu.emit(_f.position, 2.0, 1.0), 1.3)
		await _limpar()
	await _escolhas()
	for e: String in ["", "frio"]:
		_jogo.call("dar_familia", "arma", "castical_de_trevas", 20)
		if e != "":
			_p.heroi.equipado["arma"]["elemento"] = e
			_p.heroi.mudou.emit()
		for vez in [1, 2]:
			_jogo.call("montar_leque", 4, 2.0, 80.0)
			await _passo("Tenebrário %s: acende" % e, vez, func() -> void: _f.pedir("atacar"), 1.2)
			_jogo.call("acender_na_arma", 7)
			await _passo("Tenebrário %s: apaga as sete" % e, vez, func() -> void: _f.pedir("atacar"), 1.8)
			await _limpar()


## Os efeitos da árvore livre: a Corrente, o sopro de brasa, a vela que acende e a de gelo, o exército com elemento, a lasca de gelo e a marca.
func _escolhas() -> void:
	_jogo.call("levar", ["corrente", "sopro", "vela_posta", "estilhaco"], ["corrente_longa", "sopro_de_brasa", "vela_acende", "mortos_de_gelo", "estilhaco_de_gelo", "cova_antiga", "cova_longe"])
	for vez in [1, 2]:
		_jogo.call("montar_leque", 6, 3.0, 100.0)
		_jogo.call("repor_tudo")
		await _passo("Corrente do livro", vez, func() -> void: _f.pedir("corrente"), 1.2)
		await _passo("Sopro de brasa", vez, func() -> void: _f.pedir("sopro"), 1.5)
		await _passo("Vela que acende à volta", vez, func() -> void: _f.pedir("vela_posta"), 2.5)
		_jogo.call("repor_tudo")
		await _passo("Estilhaço de gelo", vez, func() -> void: _f.pedir("estilhaco"), 1.2)
		await _passo("Quem ele marca", vez, func() -> void: _p.camponeses[0].marcar(20.0, 0.9), 1.0)
		await _passo("Cova que puxa", vez, func() -> void: _jogo.call("abrir_cova_a_frente"), 1.2)
		await _limpar()
	_jogo.call("escrever_nos", ["vela_de_gelo", "mortos_de_brasa"])
	for vez in [1, 2]:
		_jogo.call("montar_leque", 6, 3.0, 100.0)
		_jogo.call("repor_tudo")
		await _passo("Vela de gelo", vez, func() -> void: _f.pedir("vela_posta"), 2.5)
		await _passo("Exército de brasa bate", vez, func() -> void: _p.mandar_avancar(_p.camponeses[0].position, _p.camponeses[0], _f.regra_de("avancar"), _f), 2.0)
		await _limpar()


## Do toque ao estrondo; o segundo uso é a medida do que custa sempre. E as telas das Lendárias.
func _oficio() -> void:
	_jogo.call("dar_niveis", 5)
	_jogo.call("escrever_nos", ["oficio_de_trevas"])
	for vez in [1, 2]:
		_f.vida = _f.vida_maxima
		_jogo.call("montar_roda", 6, 3)
		await _passo("Ofício: as velas", vez, func() -> void: _f.pedir("oficio_de_trevas"), 2.0)
		await _passo("Ofício: a contagem", vez, func() -> void: pass, 4.0)
		await _passo("Ofício: silêncio e estrondo", vez, func() -> void: pass, 3.5)
		_f.recargas.erase("oficio_de_trevas")
		await _limpar()
	_jogo.call("escrever_nos", ["ossario_aberto"])
	for vez in [1, 2]:
		_f.vida = _f.vida_maxima
		_jogo.call("montar_roda", 6, 5)
		await _passo("Besta: sai da terra", vez, func() -> void: _f.pedir("ossario_aberto"), 3.0)
		await _passo("Besta: pisa", vez, func() -> void: pass, 3.0)
		await _passo("Besta: desfaz-se", vez, func() -> void: _p.meu.besta.cair(), 3.0)
		_f.recargas.erase("ossario_aberto")
		await _limpar()
	for e: String in ["", "fogo", "frio"]:
		_jogo.call("dar_familia", "arma", "varinha_de_osso", 20)
		if e != "":
			_p.heroi.equipado["arma"]["elemento"] = e
			_p.heroi.mudou.emit()
		for vez in [1, 2]:
			_jogo.call("montar_leque", 5, 5.0, 60.0)
			_f.segurando = true
			await _passo("Varinha %s" % e, vez, func() -> void: _f.pedir("atacar"), 2.0)
			_f.segurando = false
			await _limpar()
	for vez in [1, 2]:
		await _passo("Árvore: brasa", vez, func() -> void: _jogo.call("abrir_arvore", "brasa"), 0.6)
		_jogo.call("_fechar_ficha")
		await _esperar(0.3)
		_jogo.call("dever_lendaria", "casal_do_souto")
		await _passo("Prêmio: três Lendárias", vez, func() -> void: _p.despojos.escolha_devida(), 0.8)
		_jogo.call("_escolheu_cartao", 0)
		await _esperar(0.5)
		_jogo.call("por_no_livro", ["terceira_badalada"])
		await _passo("Rui: Gravar", vez, func() -> void:
			_jogo.call("abrir_patio", "rui")
			(_jogo.get("hud").patio["rui"].find_child("Aba Gravar", true, false) as Button).pressed.emit(), 0.8)
		_jogo.call("_fechar_patio")
		await _esperar(0.3)


func _pecas() -> void:
	for r: String in Dados.tabela("pecas")["raridades"]:
		await _duas("Peça no chão: %s" % r, func() -> void: _p.despojos.largar(Itens.sortear(_p.sorte, 10, r), _f.position + Vector3(2, 0, -2)), 0.5)
	for e in Itens.ENCAIXES:
		for id: String in Itens.familias(e):
			for vez in [1, 2]:
				await _passo("Veste %s: %s" % [e, id], vez, func() -> void:
					_p.heroi.equipado[e] = Itens.feita(e, 10, id)
					_p.heroi.mudou.emit(), 0.4)
				_p.heroi.equipado.erase(e)
				_p.heroi.mudou.emit()
				await _esperar(0.3)


func _telas() -> void:
	for qual: String in ["bolsa", "mapa", "pausar"]:
		for vez in [1, 2]:
			if qual == "bolsa":
				_jogo.call("dar_peca", "peito", 20, "raro")
			await _passo("Abre %s" % qual, vez, func() -> void: _jogo.call("_escolher", qual), 0.7)
			match qual:
				"bolsa":
					_jogo.call("_fechar_ficha")
				"mapa":
					_jogo.call("_fechar_mapa")
				_:
					_jogo.call("_comecar")
			await _esperar(0.4)


## Cada defesa duas vezes, com `Provas`: a corrida, a linha e a emboscada.
func _defesas() -> void:
	var prova := func(qual: String, a: Variant = null, b: Variant = null) -> void: _jogo.call("prova", qual, a, b)
	_jogo.call("dar_exercito", 3)
	for vez in [1, 2]:
		_f.protegido = true
		await _passo("Defesa: vê o ferro da eira", vez, func() -> void: prova.call("ver_ferro"), 1.0)
		await _passo("Defesa: ela corre", vez, func() -> void: prova.call("corrida"), 3.5)
		await _passo("Defesa: ela bate no ferro", vez, func() -> void:
			var d := (_p.conquistas["casal_do_souto"] as Conquista).defesa as DefesaDoCasal
			if d.mensageira:
				d.mensageira.position = d.ferro + Vector3(0.9, 0, 0), 4.0)
	await _passo("Defesa: linha na ponte", 1, func() -> void: prova.call("ponte", 0.0), 1.5)
	for vez in [1, 2]:
		await _passo("Defesa: chão aceso e golpe junto", vez, func() -> void: prova.call("na_faixa"), 5.0)
	await _passo("Defesa: segunda linha", 1, func() -> void: prova.call("sobram_dois"), 2.0)
	for vez in [1, 2]:
		await _passo("Defesa: rua apagada", vez, func() -> void:
			prova.call("esvaziar")
			prova.call("trecho", 0.0, -8.0), 1.5)
		await _passo("Defesa: emboscada e carro", vez, func() -> void: prova.call("trecho", 0.0, -0.3), 3.0)
		prova.call("rearmar")
		await _esperar(0.5)
	prova.call("esvaziar")


func _cidades() -> void:
	var vez := 0
	for l in _p.regiao.lugares:
		vez += 1
		var c: Conquista = _p.conquistas[l.id]
		_jogo.call("ir_para_quarteirao", l.id, 0)
		_f.protegido = true
		await _esperar(1.5)
		for t in l.tranqueiras.slice(0, 1):
			_jogo.call("por_em", t["c"].x + 2.0, -t["c"].y)
			await _esperar(1.0)
			await _passo("Cidade: tranqueira ferida", vez, func() -> void: c.ferir_tranqueira(t["id"], 1), 0.6)
			await _passo("Cidade: tranqueira abre", vez, func() -> void: c.ferir_tranqueira(t["id"], 99999), 1.6)
		_jogo.call("ir_para_quarteirao", l.id, 0)
		await _esperar(0.6)
		await _passo("Cidade: sino de rebate", vez, func() -> void: Eventos.sino_tocou.emit(_f.position), 0.8)
		await _passo("Cidade: quarteirão cai", vez, func() -> void: _jogo.call("vencer_quarteiroes", l.id), 2.5)
		_jogo.call("ir_para_lugar", l.id)
		await _esperar(0.6)
		c.chefes.dormir_de_novo()
		await _passo("Cidade: chefe em cena", vez, func() -> void: c.chefes.montar(), 0.6)
		await _passo("Cidade: chefe avista", vez, func() -> void: c.chefes.perceber(), 1.0)
		await _passo("Cidade: chefe cai", vez, func() -> void: _jogo.call("vencer_chefe", l.id), 1.0)
		_p.sem_luta = 99.0
		while _p.lacaios.size() < 3:
			_p.nascer_do_marco(_f.position + Vector3(1.0, 0, _p.lacaios.size() - 1.0))
		await _esperar(2.0)
		await _passo("Cidade: dobre", vez, func() -> void: c.comecar_dobre(), 2.0)
		await _passo("Cidade: tomada", vez, func() -> void: c.dobre = 1.0, 2.0)
		await _ate(func() -> bool: return _jogo.call("estado") == "escolha", 6.0)
		while _jogo.call("estado") == "escolha":  # na primeira cidade há também o báculo
			await _passo("Cidade: escolha do prêmio", vez, func() -> void: _jogo.call("_escolheu_cartao", 0), 0.7)
		await _esperar(1.0)
		if _jogo.call("estado") != "jogando":
			_jogo.call("_comecar")


## Do aviso ao fim do rasto, e os dois pequenos.
func _eventos() -> void:
	var chama := func(qual: String, a: Variant = null) -> void:
		if a == null:
			_jogo.call(qual)
		else:
			_jogo.call(qual, a)
	_jogo.call("prova", "tomada", "casal_do_souto")
	_p.sem_luta = 99.0
	_p.levar_para(Regiao.em3(_p.regiao.lugar("casal_do_souto").quarteiroes[0]["c"]))
	await _esperar(6.0)
	await _passo("Evento: a praça, antes de tudo", 1, func() -> void: pass, 4.0)
	await _duas("Evento: aviso, veios na terra", chama.bind("comecar_evento", "transbordo"), 4.0)
	await _passo("Evento: a terra transborda", 1, chama.bind("faltam_ao_evento", 0.1), 6.0)
	_f.protegido = true
	await _passo("Evento: nomes", 1, chama.bind("dar_nomes", 60), 1.0)
	await _passo("Evento: a cova", 1, chama.bind("ir_ao_alvo_do_evento"), 2.0)
	await _passo("Evento: dá os nomes", 1, func() -> void: _p.regente.agora.valer(), 1.5)
	await _passo("Evento: escolhe o encaixe", 1, func() -> void: _jogo.call("_escolheu_cartao", 2), 1.0)
	chama.call("encher_o_espanto")
	await _passo("Evento: vem gente", 1, func() -> void: pass, 14.0)
	await _passo("Evento: no mapa", 1, func() -> void: _jogo.call("_escolher", "mapa"), 0.7)
	_jogo.call("_fechar_mapa")
	await _passo("Evento: assenta e fica o rasto", 1, chama.bind("faltam_ao_evento", 0.1), 8.0)
	await _passo("Evento: o rasto some", 1, chama.bind("falta_ao_rasto", 0.1), 6.0)
	await _limpar()
	_jogo.call("por_em", 90, 105)
	await _esperar(3.0)
	await _passo("Evento: nevoeiro", 1, chama.bind("comecar_evento", "nevoeiro"), 6.0)
	await _passo("Evento: uma batida", 1, chama.bind("ir_ao_alvo_do_evento"), 3.0)
	await _passo("Evento: nevoeiro acaba", 1, chama.bind("faltam_ao_evento", 0.1), 5.0)
	await _limpar()


## Quanto pesa na memória de vídeo: aberto o jogo, na pior luta, e com um Transbordo por cima.
func _memoria() -> void:
	var dizer := func(onde: String) -> void:
		print("GRUPO MEMORIA %s: vídeo %.1f MB, texturas %.1f, malhas %.1f" % [onde, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0,
			Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0, Performance.get_monitor(Performance.RENDER_BUFFER_MEM_USED) / 1048576.0])
	dizer.call("aberto")
	_jogo.call("prova", "tomada", "pedralva")
	_jogo.call("comecar_evento", "transbordo")
	_jogo.call("faltam_ao_evento", 0.1)
	_p._primeiro = Bando.novo(_p, "x", Vector2.ZERO, 0)  # o atalho espera um por desfazer
	_jogo.call("montar_pior_quadro")
	await _esperar(4.0)
	dizer.call("pior luta com Transbordo")
	_jogo.call("mostrar_familias", "garras_do_abismo", "voz_do_abismo")
	await _esperar(3.0)
	dizer.call("pior luta, Venâncio cheio")
	_jogo.call("escrever_nos", ["ossario_aberto"])
	_p.erguer_a_besta(_f.regra_de("ossario_aberto"), _f)
	_jogo.call("dar_arma", "varinha")
	await _esperar(3.0)
	dizer.call("pior luta, com a Besta e a Varinha")
	_letras()
	await _limpar()
	await _esperar(3.0)
	dizer.call("depois")


## De quem são as imagens e as malhas que o jogo segura agora, somadas por dono. As feitas pela Godot (letras, telas) ficam de fora.
func _donos() -> void:
	var conta := {}
	var vistos := {}
	var fila: Array = [Dados._cenas.values(), Dados._montados.values(), Folhas._lidas.values(), _jogo]
	while not fila.is_empty():
		var x: Variant = fila.pop_back()
		if x is Array:
			fila.append_array(x)
			continue
		if x is Dictionary:
			fila.append_array((x as Dictionary).values())
			continue
		if x is not Object or not is_instance_valid(x) or vistos.has(x):
			continue
		vistos[x] = true
		if x is Node:
			fila.append_array((x as Node).get_children())
		if x is PackedScene:
			var st := (x as PackedScene).get_state()
			for i in st.get_node_count():
				for k in st.get_node_property_count(i):
					fila.append(st.get_node_property_value(i, k))
			continue
		if x is Texture2D or x is TextureLayered:
			var bytes := 0
			var tam := ""
			if x is TextureLayered:
				var img := (x as TextureLayered).get_layer_data(0)
				bytes = img.get_data_size() * (x as TextureLayered).get_layers()
				tam = "%dx%dx%d" % [img.get_width(), img.get_height(), (x as TextureLayered).get_layers()]
			elif x is AtlasTexture:
				fila.append((x as AtlasTexture).atlas)
			elif x is not ViewportTexture and x is not GradientTexture2D:
				var img := (x as Texture2D).get_image()
				if img != null:
					bytes = img.get_data_size()
					tam = "%dx%d %d" % [img.get_width(), img.get_height(), img.get_format()]
			_somar_dono(conta, "imagem", x, bytes, tam)
			continue
		if x is ArrayMesh:
			var bytes := 0
			for i in (x as ArrayMesh).get_surface_count():
				var d := RenderingServer.mesh_get_surface((x as ArrayMesh).get_rid(), i)
				for k: String in ["vertex_data", "attribute_data", "skin_data", "index_data", "blend_shape_data"]:
					bytes += (d.get(k, PackedByteArray()) as PackedByteArray).size()
			_somar_dono(conta, "malha", x, bytes, "")
		for p in (x as Object).get_property_list():
			if int(p["type"]) in [TYPE_OBJECT, TYPE_ARRAY, TYPE_DICTIONARY] and not String(p["name"]) in ["owner", "script", "multiplayer"] and int(p["usage"]) & (PROPERTY_USAGE_STORAGE | PROPERTY_USAGE_SCRIPT_VARIABLE):
				if x is Node and not (int(p["usage"]) & PROPERTY_USAGE_STORAGE):
					continue
				var v: Variant = (x as Object).get(p["name"])
				if v is Resource or v is Array or v is Dictionary:
					fila.append(v)
	var nomes := conta.keys()
	nomes.sort_custom(func(a: String, b: String) -> bool: return conta[a][0] > conta[b][0])
	for n: String in nomes.slice(0, 60):
		print("GRUPO DONO %.2f MB %d x %s %s" % [conta[n][0] / 1048576.0, conta[n][1], n, " ".join((conta[n][2] as Dictionary).keys().slice(0, 4))])


func _somar_dono(conta: Dictionary, que: String, x: Resource, bytes: int, tam: String) -> void:
	var onde := x.resource_path.get_slice("::", 0).trim_prefix("res://")
	var nome := que + " " + (onde if onde != "" else "sem ficheiro")
	if not conta.has(nome):
		conta[nome] = [0, 0, {}]
	conta[nome][0] += bytes
	conta[nome][1] += 1
	conta[nome][2][tam] = true


## Cada tamanho de letra (e de contorno) ocupa pelo menos uma folha inteira na placa, por poucas letras que tenha.
func _letras() -> void:
	var total := 0
	for nome: String in ResourceLoader.list_directory("res://interface/letras"):
		var fonte := load("res://interface/letras/" + nome) as FontFile
		if fonte == null:
			continue
		var linhas: Array[String] = []
		for t in fonte.get_size_cache_list(0):
			var folhas := fonte.get_texture_count(0, t)
			total += folhas
			linhas.append("%d/%d:%d(%d)" % [t.x, t.y, folhas, fonte.get_glyph_list(0, t).size()])
		linhas.sort()
		print("GRUPO LETRAS %s, tamanho/contorno:folhas(letras): %s" % [nome, " ".join(linhas)])
	print("GRUPO LETRAS %d folhas" % total)


func _paisagens() -> void:
	var vistas := {}
	for l: Dictionary in _p.regiao.locais.lista:
		var b: String = _p.regiao.paisagem_em(l["c"])
		if not vistas.has(b):
			vistas[b] = l
	for b: String in vistas:
		var onde: Vector2 = vistas[b]["c"]
		await _duas("Paisagem: %s" % b, func() -> void: _jogo.call("por_em", onde.x, -onde.y), 1.0, func() -> void: _jogo.call("por_em", _p.regiao.inicio.x, -_p.regiao.inicio.y))


## Cada atividade do campo: chegar, começar, tudo o que pode acontecer nela e o prêmio.
func _lugares() -> void:
	_jogo.call("dar_exercito", 7)
	var nomes := {"cemiterio": ["cova_acende", "cova_certa", "cova_errada"], "carvoaria": ["vem_gente"], "anta": ["laje", "laje_solta", "porta_abre", "porta_fecha"],
		"ermida": ["vela_apaga", "vela_acende"], "arraial": ["acordou"], "pedreira": ["pedra_avisa", "pedra_cai", "veio_racha", "veio_quebra"], "moinho": ["comporta", "marca_passa", "compasso_certo", "compasso_errado"]}
	for a in _p.atividades.todas:
		_f.protegido = true
		var nome: String = a.local["nome"]
		await _passo("%s: ao longe" % nome, 1, func() -> void: _jogo.call("prova", "lugar_de_fora", a.id, 30.0), 3.0)
		await _passo("%s: chega" % nome, 1, func() -> void: _jogo.call("prova", "lugar_de_fora", a.id, 9.0), 2.0)
		await _passo("%s: no meio" % nome, 1, func() -> void:
			_jogo.call("prova", "no_ponto", a.id, "usar/0")
			if a is AtividadeCovas or a is AtividadeCarvoaria:
				a.valer()
			elif a is AtividadeMoinho:
				a.ferir(a.id, 999), 7.0)
		for que: String in nomes[a.local["tipo"]]:
			await _passo("%s: %s" % [nome, que], 1, func() -> void: Eventos.no_lugar.emit(que, a.ponto("usar")), 0.8)
		await _passo("%s: prêmio" % nome, 1, func() -> void: a.acabar(), 3.0)
		_jogo.call("prova", "sem_guarda")  # pelo grupo: apagar a figura (`_limpar`) deixa o grupo com quem não existe, e a página cai
		await _esperar(1.0)


## Uma partida de Ondas inteira: cada tela, cada frase, a onda cheia e o chefe.
func _ondas() -> void:
	_f.protegido = true
	_jogo.call("prova", "vale_todo")
	_jogo.call("prova", "no_adro")
	var o := _p.atividades.ondas
	var tela: TelaDasOndas = (_jogo.get("hud") as Hud).ondas
	await _passo("Ondas: a entrada", 1, func() -> void: Eventos.ondas_abriram.emit(), 1.0)
	await _passo("Ondas: onda 1", 1, func() -> void: tela.jogar.emit(1), 12.0)
	await _passo("Ondas: onda vencida", 1, func() -> void: o.resta = 0.1, 4.0)
	await _passo("Ondas: a oferta", 1, func() -> void: tela.aceitou.emit(0), 6.0)
	_jogo.call("prova", "com_ofertas", "procissao,matilha_solta,campas_abertas")
	await _passo("Ondas: onda 5", 1, func() -> void: _jogo.call("prova", "onda", 5), 40.0)
	await _passo("Ondas: o chefe", 1, func() -> void: _jogo.call("prova", "onda", 6), 14.0)
	_jogo.call("prova", "dar_almas", 200)
	await _passo("Ondas: vencida", 1, func() -> void: _jogo.call("prova", "ondas_chefe_cai"), 6.0)
	await _passo("Ondas: um baú", 1, func() -> void: tela.abriu.emit("ferro"), 1.0)
	await _passo("Ondas: acabar", 1, func() -> void: tela.acabar.emit(), 1.0)
	await _limpar()


## O que chega à placa nos quadros cheios: o contador da Godot não soma a passada de profundidade. Cada um 3 s, para as fotos.
## As elites de bando, com os quatro poderes, e a queda de cada raridade.
func _elites() -> void:
	for vez in [1, 2]:
		for poderes: String in ["brasa,muro", "elo,estouro"]:
			await _passo("Elite: %s" % poderes, vez, func() -> void: _jogo.call("prova", "elite", poderes), 5.0)
			await _passo("Elite cai: %s" % poderes, vez, func() -> void: _jogo.call("prova", "elite_cai"), 2.0)
			await _limpar()
		await _passo("Quedas das quatro raridades", vez, func() -> void: _jogo.call("prova", "pecas_no_chao"), 2.0)


func _placa() -> void:
	_f.protegido = true
	_jogo.call("dar_exercito", 7)
	for lugar: String in ["moinho_do_passadico", "carvoaria_do_cepo", "ermida_da_charneca"]:
		_jogo.call("prova", "lugar_de_fora", lugar, 7.0)
		await _esperar(1.5)
		await _passo("%s: só o exército" % lugar, 1, func() -> void: pass, 3.0)
	_jogo.call("prova", "lugar_de_fora", "moinho_do_passadico", 7.0)
	await _esperar(1.0)
	_jogo.call("_abrir_mapa")
	await _esperar(1.0)
	await _passo("moinho_do_passadico: mapa aberto", 1, func() -> void: pass, 3.0)
	_escolher("fechar")
	await _ate(func() -> bool: return _jogo.call("estado") == "jogando")
	await _esperar(1.0)
	_luta_cheia("")
	await _ate(func() -> bool: return _p.corpos.size() >= 15, 20.0)
	print("GRUPO em cena: %d vivos, %d corpos, %d lacaios" % [_p.camponeses.size(), _p.corpos.size(), _p.lacaios.size()])
	await _passo("moinho_do_passadico: luta cheia", 1, func() -> void: pass, 3.0)
	await _limpar()
	for vivos: int in [24, 40]:
		_luta_cheia("pedralva", vivos)
		await _ate(func() -> bool: return _p.corpos.size() >= 15, 20.0)
		print("GRUPO em cena: %d vivos, %d corpos, %d lacaios" % [_p.camponeses.size(), _p.corpos.size(), _p.lacaios.size()])
		await _passo("pedralva: luta com %d" % vivos, 1, func() -> void: pass, 3.0)
		await _limpar()


## O lugar com cenário novo: chegar a pé, luta com 24 e com 40, luta a sério com avisos de golpe, já tomado, e a memória no fim.
func _covas() -> void:
	const COVAS := "covas_dos_rocadores"
	_f.protegido = true
	_jogo.call("dar_exercito", 7)
	await _passo("covas: ao longe", 1, func() -> void: _jogo.call("prova", "lugar_de_fora", COVAS, 30.0), 3.0)
	await _passo("covas: chega", 1, func() -> void: _jogo.call("prova", "lugar_de_fora", COVAS, 6.0), 4.0)
	await _passo("covas: só o exército", 1, func() -> void: pass, 3.0)
	await _passo("covas: luta a sério", 1, func() -> void: _jogo.call("prova", "luta_no_lugar", COVAS, 24), 6.0)
	await _limpar()
	for vivos: int in [24, 40]:
		_jogo.call("prova", "lugar_de_fora", COVAS, 5.5)
		_luta_cheia("", vivos)
		await _ate(func() -> bool: return _p.corpos.size() >= 15, 20.0)
		print("GRUPO em cena: %d vivos, %d corpos, %d lacaios" % [_p.camponeses.size(), _p.corpos.size(), _p.lacaios.size()])
		await _passo("covas: luta com %d" % vivos, 1, func() -> void: pass, 3.0)
		if vivos == 40:
			print("GRUPO MEMORIA covas, 40 vivos: vídeo %.1f MB, texturas %.1f, malhas %.1f" % [Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0,
				Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0, Performance.get_monitor(Performance.RENDER_BUFFER_MEM_USED) / 1048576.0])
			_donos()
		await _limpar()
	await _passo("covas: o lugar é tomado", 1, func() -> void: _jogo.call("prova", "com_conquistas", 2), 7.0)


## Cada lugar do campo e cada povoação, com 40 vivos e 15 corpos à volta dele: o que chega à placa e a memória.
func _vale() -> void:
	# a nitidez presa: ao descer sozinha, a Godot muda de caminho de desenho e volta a montar cada material sem APPLY_TONEMAPPING.
	# Aqui o processador desenha e ela desce sempre; o que se quer saber é o que o cenário monta.
	_p.horda.ritmo.escala_escolhida = 1.0
	_f.protegido = true
	_jogo.call("dar_exercito", 7)
	var sitios: Array[String] = []
	for l in _p.regiao.locais.lista:
		sitios.append(l["id"])
	for l in _p.regiao.lugares:
		sitios.append(l.id)
	for id in sitios:
		var praca := _p.regiao.lugar(id)
		if praca:
			await _passo("%s: chega" % id, 1, func() -> void: _jogo.call("ir_para_quarteirao", id, 0), 3.0)
			_jogo.call("prova", "esvaziar")
			_p.levar_para(Regiao.em3(praca.praca["c"]) + Vector3(0, 0, 3))
		else:
			await _passo("%s: chega" % id, 1, func() -> void: _jogo.call("prova", "lugar_de_fora", id, 5.0), 3.0)
		await _passo("%s: vazio" % id, 1, func() -> void: pass, 1.5)
		_luta_cheia("", 40)
		await _ate(func() -> bool: return _p.corpos.size() >= 15, 20.0)
		await _passo("%s: 40 vivos" % id, 1, func() -> void: pass, 2.0)
		print("GRUPO MEMORIA %s: vídeo %.1f MB, texturas %.1f, malhas %.1f" % [id, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0,
			Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0, Performance.get_monitor(Performance.RENDER_BUFFER_MEM_USED) / 1048576.0])
		await _limpar()


## Tudo parado: a mesma cena com cada nitidez, e de perto o herói, a gente de corpo inteiro, a multidão e o chão.
func _retratos() -> void:
	_f.protegido = true
	_jogo.call("dar_exercito", 5)
	_jogo.call("prova", "lugar_de_fora", "covas_dos_rocadores", 7.0)
	await _esperar(2.0)
	for tipo: String in ["vizinha", "restolha", "cepo", "capataz", "miliciano", "garca"]:
		if Campones.existe(tipo):
			_por(tipo, 3.5)
	await _esperar(1.0)
	get_tree().paused = true
	for e: float in [1.0, 0.85, 0.7]:
		get_viewport().scaling_3d_scale = e
		await _passo("retrato: nitidez %.2f" % e, 1, func() -> void: pass, 0.6)
		await _esperar(5.0)  # a foto é tirada de fora
	get_viewport().scaling_3d_scale = 1.0
	var perto := Camera3D.new()
	perto.fov = 34.0
	add_child(perto)
	perto.make_current()
	var alvos: Array = [["herói", _f, 1.0, 3.2], ["chão", _f, 0.0, 2.0], ["lacaio", _p.lacaios[0], 1.0, 3.2]]
	for c: Campones in _p.camponeses.slice(0, 6):
		alvos.append([c.tipo, c, 1.0, 3.2])
	for a: Array in alvos:
		var onde: Vector3 = (a[1] as Node3D).global_position + Vector3(0, a[2], 0)
		perto.global_position = onde + (a[1] as Node3D).global_basis.z * a[3] * 0.8 + Vector3(0, a[3] * 0.6, 0)
		perto.look_at(onde)
		await _passo("retrato: %s" % a[0], 1, func() -> void: pass, 0.6)
		await _esperar(5.0)  # a foto é tirada de fora
	perto.queue_free()
	get_tree().paused = false


func _luta_cheia(lugar: String, vivos := 40) -> void:
	for l: Lacaio in _p.lacaios.duplicate():
		l.apanhar(9999, null)
	_jogo.call("montar_pior_quadro", lugar, vivos)


func _avisos() -> void:
	var textos: Array[String] = TextosDosLugares.frases()
	for k: String in Conselhos.TEXTOS.keys() + (Classe.atual()["cara"]["conselhos"] as Dictionary).keys():
		textos.append_array(Conselhos.texto(k))
	for vez in [1, 2]:
		var fila := textos.duplicate()
		await _passo("Avisos e nomes na tela", vez, func() -> void: _por_quadro = func() -> void:
			if not fila.is_empty():
				var t: String = fila.pop_front()
				Eventos.aviso.emit(t, 1.0)
				(_jogo.get("hud") as Hud).anunciar(t), 3.0)


func _sons() -> void:
	var nomes := Som.nomes() + SonsDoJogo.nomes_da_classe(Classe.atual())
	for vez in [1, 2]:
		var fila := nomes.duplicate()
		await _passo("Sons, um por quadro", vez, func() -> void: _por_quadro = func() -> void:
			if not fila.is_empty():
				Som.tocar(fila.pop_front(), -20.0), 2.5)


# --- medir ---

func _duas(nome: String, faz: Callable, por := 1.0, volta := Callable()) -> void:
	for vez in [1, 2]:
		await _passo(nome, vez, faz, por)
		if volta.is_valid():
			volta.call()
		await _esperar(0.6)


func _passo(nome: String, vez: int, faz: Callable, por: float) -> void:
	for i in 3:
		await get_tree().process_frame
	if _na_web:
		JavaScriptBridge.eval(JS_ZERAR)
	_pior = 0.0
	_quadros = 0
	_antes = Time.get_ticks_usec()
	faz.call()
	await _esperar(por)
	_por_quadro = Callable()
	var m := {"o_que": nome, "vez": vez, "pior_ms": snappedf(_pior, 0.1), "quadros": _quadros}
	if _na_web:
		m["js"] = JSON.parse_string(str(JavaScriptBridge.eval(JS_LER)))
	print("MEDIDA %s" % JSON.stringify(m))


func _esperar(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _ate(condicao: Callable, limite := 8.0) -> void:
	while not condicao.call() and limite > 0.0:
		limite -= get_process_delta_time()
		await get_tree().process_frame


func _por(tipo: String, longe: float) -> Campones:
	var c := Campones.novo(_p, tipo, _f.position + Vector3(0.0, 0, longe))
	_p.receber_campones(c)
	c.olhar_para(_f.position)
	c.parado = true
	return c


## Quem ainda está na lista de um bando sai dela antes: sem isso o jogo lia gente já solta, e a página quebrava no meio da medida.
func _limpar() -> void:
	var bandos: Array = _p._todos_os_bandos()
	for c in _p.camponeses.duplicate():
		for b: Object in bandos:
			(b.get("vivos") as Array).erase(c)
		_p.vez.soltar(c)
		_p.camponeses.erase(c)
		c.queue_free()
	for c in _p.corpos.duplicate():
		c.afundar(0.05)
	_f.recargas.clear()
	_f.vida = _f.vida_maxima
	await _esperar(0.4)


func _botao(texto: String) -> Button:
	if get_tree().current_scene == null:
		return null
	for b: Button in get_tree().current_scene.find_children("*", "Button", true, false):
		if b.text == texto and b.is_visible_in_tree():
			return b
	return null


func _escolher(texto: String) -> void:
	_jogo.call("_escolher", texto)
