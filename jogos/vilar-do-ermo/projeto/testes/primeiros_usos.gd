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
	_escolher("Começar")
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
	for parte: Callable in [_golpe_no_ar, _vila, _grupo, _venancio, _exercito, _builds, _novas, _oficio, _pecas, _telas, _defesas, _guerra, _eventos, _cidades, _paisagens, _lugares, _avisos, _sons, _memoria]:
		if _so == "" and parte != _memoria or parte.get_method().trim_prefix("_") in _so.split(","):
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
	for aba: String in ["tronco", "mortos", "osso", "cova", "frio", "builds"]:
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
	_jogo.call("escrever_nos", ["mao_pesada", "mao_pesada", "cinza_fina", "cova_antiga", "voto_mao_fria"])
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
		await _passo("Cidade: escolha do destino", vez, func() -> void: _jogo.call("_escolheu_cartao", 0), 0.7)
		while _jogo.call("estado") == "escolha":  # na primeira cidade há também o báculo
			_jogo.call("_escolheu_cartao", 0)
			await _esperar(0.7)
		await _esperar(1.0)
		if _jogo.call("estado") != "jogando":
			_jogo.call("_comecar")
		if vez == 2:
			await _coluna()


## Só há coluna com duas cidades dele e uma livre: é a hora entre a segunda e a terceira.
func _coluna() -> void:
	await _passo("Coluna: aviso, ponta e som", 1, func() -> void: _jogo.call("prova", "coluna_sai"), 2.0)
	await _ate(func() -> bool: return _p.coluna.marcha(), 8.0)
	if not _p.coluna.marcha():
		print("GRUPO a coluna não saiu: %d conquistas, sem luta há %.1f s, escolha %s, etapas %s, fase %d, estado %s" % [_p.mundo.conquistas(), _p.sem_luta, _p.despojos.pendente,
			_p.conquistas.values().map(func(c: Conquista) -> int: return c.etapa), _p.coluna.fase, _jogo.call("estado")])
		return
	await _passo("Coluna: ponto no mapa", 1, func() -> void: _jogo.call("_escolher", "mapa"), 0.7)
	_jogo.call("_fechar_mapa")
	await _esperar(0.4)
	_f.protegido = true
	await _passo("Coluna: vista na estrada", 1, func() -> void: _jogo.call("prova", "cortar", 13.0), 2.0)
	await _passo("Coluna: luta", 1, func() -> void: _jogo.call("prova", "cortar", 6.0), 3.0)
	await _passo("Coluna: cai", 1, func() -> void: _jogo.call("prova", "derrubar_da_coluna", 8.0), 2.0)
	await _limpar()


## A guerra inteira: trama, fogo, queda, reconquista, última reunião, trégua e leva.
func _guerra() -> void:
	var prova := func(qual: String, a: Variant = null, b: Variant = null) -> void: _jogo.call("prova", qual, a, b)
	var fecha := func() -> void:
		if _jogo.call("estado") != "jogando":
			_jogo.call("_comecar")
	prova.call("tomada", "vilar_do_ermo")
	prova.call("tomada", "casal_do_souto")
	_p.sem_luta = 99.0
	for i in 5:
		_p.nascer_do_marco(_f.position + Vector3(1.0, 0, i - 1.0))
	prova.call("longe")
	await _passo("Guerra: juntam-se", 1, func() -> void: prova.call("apressar"), 3.0)
	await _passo("Guerra: círculo no mapa", 1, func() -> void: _jogo.call("_escolher", "mapa"), 0.7)
	_jogo.call("_fechar_mapa")
	_f.protegido = true
	await _passo("Guerra: vê o fogo", 1, func() -> void: prova.call("ao_fogo", 14.0), 2.0)
	await _passo("Guerra: armam-se", 1, func() -> void: prova.call("apressar"), 2.0)
	await _passo("Guerra: luta no fogo", 1, func() -> void: prova.call("ao_fogo", 7.0), 3.0)
	await _passo("Guerra: caem", 1, func() -> void: prova.call("limpar_fogo", 0.0), 1.5)
	prova.call("ao_fogo", 2.0)
	await _esperar(1.0)
	await _passo("Guerra: apaga", 1, func() -> void: _p.guerra.fogo.apagar(), 3.0)
	await _limpar()
	prova.call("longe")
	prova.call("coluna_sai")
	await _passo("Guerra: tomam", 1, func() -> void: prova.call("coluna_chega"), 2.0)
	var perdida: String = _p.guerra.alvo
	_p.guerra.guarda(perdida).lacaios = 0
	await _passo("Guerra: a cidade cai", 1, func() -> void: prova.call("apressar"), 3.0)
	await _passo("Guerra: cidade murada no mapa", 1, func() -> void: _jogo.call("_escolher", "mapa"), 0.7)
	_jogo.call("_fechar_mapa")
	await _passo("Guerra: a cidade outra vez deles", 1, func() -> void: _jogo.call("ir_para_lugar", perdida), 2.5)
	_f.protegido = true
	await _passo("Guerra: quem manda agora", 1, func() -> void: _jogo.call("vencer_quarteiroes", perdida), 2.0)
	await _passo("Guerra: reconquista", 1, func() -> void: prova.call("tomada", perdida), 2.0)
	print("GRUPO perdida %s, agora %s" % [perdida, _p.mundo.dono_de(perdida)])
	await _limpar()
	prova.call("tomada", "pedralva")
	await _esperar(3.0)
	fecha.call()
	prova.call("longe")
	await _passo("Guerra: vêm todos", 1, func() -> void: prova.call("apressar"), 3.0)
	print("GRUPO fase %s, última %s" % [_jogo.call("guerra_fase"), _p.guerra.ultima])
	_f.protegido = true
	await _passo("Guerra: o fogo de todos", 1, func() -> void: prova.call("ao_fogo", 8.0), 3.0)
	prova.call("limpar_fogo", 0.0)
	await _esperar(1.0)
	await _passo("Guerra: o vale cala-se, cartão", 1, func() -> void: _p.guerra.fogo.apagar(), 3.0)
	await _passo("Guerra: trégua", 1, fecha, 2.0)
	prova.call("no_mosteiro")
	await _esperar(1.5)
	await _passo("Guerra: outra leva", 1, func() -> void: _p.guerra.chegar_leva(), 2.0)
	print("GRUPO leva %d, estado %s" % [_p.guerra.leva, _jogo.call("estado")])
	await _limpar()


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
	await _passo("Evento: lumes à janela", 1, chama.bind("comecar_evento", "lumes"), 5.0)
	chama.call("ir_ao_alvo_do_evento")
	await _passo("Evento: apaga uma janela", 1, func() -> void: _p.regente.agora.valer(), 1.5)
	await _passo("Evento: lumes acabam", 1, chama.bind("faltam_ao_evento", 0.1), 2.0)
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
	await _limpar()
	await _esperar(3.0)
	dizer.call("depois")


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


func _avisos() -> void:
	var textos: Array[String] = TextosDosLugares.frases()
	for k: String in Conselhos.TEXTOS:
		textos.append_array(Conselhos.TEXTOS[k])
	for vez in [1, 2]:
		var fila := textos.duplicate()
		await _passo("Avisos e nomes na tela", vez, func() -> void: _por_quadro = func() -> void:
			if not fila.is_empty():
				var t: String = fila.pop_front()
				Eventos.aviso.emit(t, 1.0)
				(_jogo.get("hud") as Hud).anunciar(t), 3.0)


func _sons() -> void:
	var nomes: Array[String] = []
	for a in ResourceLoader.list_directory("res://sons"):
		nomes.append(a.get_basename())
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
