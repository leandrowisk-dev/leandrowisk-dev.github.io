extends "res://testes/piloto.gd"
## O mesmo piloto, no mundo aberto: vai à cidade da vez, espera os lacaios na tranqueira, volta ao marco quando o
## exército acaba, toca o dobre e fica na praça, veste o que é melhor, gasta os pontos e escolhe o prêmio.

## Ordem das cidades. Vazia = a sugestão do jogo.
var ordem: Array = []
## Pega peça, sobe de nível e escolhe sozinho. O robô desliga e faz isso com o dedo.
var cuida_de_si := true
## Só colhe e também não usa os mortos de graça do ossário.
var sem_ossario := false
var j: Jornada
## Chance de ir cortar a coluna. Uma decisão por coluna.
var corta := 0.5
## Como joga a guerra: "" (só `corta`), "impede" (corta marchas), "derruba" (apaga fogos), "maior" (só defende a maior), "nomes"
## (arranca-os sempre) ou "ignora".
var perfil := ""
## Só tenta reconquistar uma cidade perdida há tantos segundos.
var reconquista_com := 0.0
## Vai aos eventos que estão a menos de tantos metros e fica até ao fim. 0 = só apanha os que lhe calham.
var eventos_a := 220.0
## Com menos desta vida e sem poção, não se mete num evento, num fogo nem num chefe: vai antes a um Santuário encher o cinto. 0 = vai a tudo sem olhar.
var juizo := 0.5
## A build pronta que ele segue ("" = nenhum Caminho: só as passivas comuns). `so_osso`: nunca pega arma de elemento nem pá.
var build := ""
var so_osso := false
## Vai ao mosteiro gastar depois de cada cidade tomada e quando a bolsa enche.
var gasta := true
## O que fez no pátio, para as medidas.
var pateo := {"visitas": 0, "compras": 0, "melhorias": 0, "vendidas": 0, "desmanchadas": 0, "ouro_vendas": 0, "ouro_compras": 0, "ouro_melhorias": 0, "gravacoes": 0, "ouro_gravar": 0}
## Uma linha por visita: [cidades tomadas, gravações até ali, poderes vestidos que servem].
var gravou_em: Array = []
var _ir_ao_patio := false
var _volta_de := ""
var _vai_cortar := false
var _por_rever := true
var _buscando := false
var _parado_s := 0.0
var _onde := Vector3.ZERO
var _desvio_s := 0.0
## Chão aceso da linha: {centro, de, ate}, há quanto tempo, e se vai sair dele.
var _faixa: Dictionary = {}
var _faixa_s := 0.0
## Quanto espera num evento sem ninguém cair, e o evento que largou por isso.
const CANSA_S := 45.0
var _largou: EventoDoMapa
var _sem_queda_s := 0.0
var _quedas_vistas := 0
var _faixa_dura := 0.0
var _sai := false
## Trecho -> decidiu mandar os mortos na frente? Uma decisão por visita, metade das vezes; quem aprende nunca.
var _na_frente: Dictionary = {}
var _espera_trecho := 0.0


func _ready() -> void:
	Eventos.faixa_acesa.connect(func(f: Dictionary, s: float) -> void:
		_faixa = f
		_faixa_s = 0.0
		_faixa_dura = s
		_sai = _sorte.randf() < esquiva)
	Eventos.coluna_saiu.connect(func(_p: String, _n: int) -> void: _vai_cortar = _sorte.randf() < corta if perfil == "" else perfil == "impede")
	Eventos.coluna_chegou.connect(func(_p: String, _n: int) -> void: _vai_cortar = false)
	Eventos.lugar_caiu.connect(func(_l: String) -> void: _ir_ao_patio = gasta)
	Eventos.faixa_apagou.connect(func() -> void: _faixa = {})
	Eventos.voltou.connect(func() -> void: _na_frente.clear())


func preparar(qual: Luta, como: String, semente: int, habilidade := 0.65, demora := 1.0) -> void:
	super(qual, como, semente, habilidade, demora)
	j = qual as Jornada


func _physics_process(delta: float) -> void:
	if j == null or not is_instance_valid(j) or j.acabou():
		return
	if sem_ossario:
		for l in j.lacaios.duplicate():
			j.perder_lacaio(l)
			l.queue_free()
	if cuida_de_si:
		_cuidar()
	_faixa_s += delta
	_sem_queda_s = 0.0 if j.quedas != _quedas_vistas or j.sem_luta < 1.0 else _sem_queda_s + delta
	_quedas_vistas = j.quedas
	_espera_trecho -= delta
	if _faixa_s > _faixa_dura:
		_faixa = {}
	super(delta)
	# encalhou andando: tenta por outro lado um instante
	if _direcao != Vector3.ZERO and not j.frade.preso() and j.frade.position.distance_to(_onde) < 0.6:
		_parado_s += delta
	else:
		_parado_s = 0.0
		_onde = j.frade.position
	if _parado_s > 2.5 and j.tranqueira_perto(j.frade.position, 3.0).is_empty():
		_parado_s = 0.0
		_desvio_s = 0.8
	_desvio_s -= delta
	if _desvio_s > 0.0:
		mover.call(_direcao.rotated(Vector3.UP, 1.9))


func _cuidar() -> void:
	var h := j.heroi
	if j.despojos.pendente.has("itens"):
		var melhor := 0
		for i in (j.despojos.pendente["itens"] as Array).size():
			if _vale_vestir(j.despojos.pendente["itens"][i]) > _vale_vestir(j.despojos.pendente["itens"][melhor]):
				melhor = i
		j.despojos.ficar_com(melhor)
	elif j.despojos.pendente.has("evento"):
		var onde := Itens.ENCAIXES[0]
		for e in Itens.ENCAIXES:  # o que falta, ou o mais fraco
			if h.equipado.get(onde) != null and (h.equipado.get(e) == null or int(h.equipado[e]["poder"]) < int(h.equipado[onde]["poder"])):
				onde = e
		j.despojos.escolher_encaixe(onde)
	elif not j.despojos.pendente.is_empty():
		j.decidir(perfil == "nomes")
	if not h.mudou.is_connected(_rever):
		h.mudou.connect(_rever)
	var olhar := _por_rever  # a conta de cada peça é cara: só quando o herói mudou
	_por_rever = false
	for i in range(h.bolsa.size() - 1, -1, -1) if olhar else []:
		if _vale_vestir(h.bolsa[i]) > 0.01:
			h.vestir(i)
	if h.pontos > 0 and h.ultimate() == "":
		h.escrever(Classe.atual()["ultimate"]["habilidade"])
	if build != "" and h.pontos > 0:
		h.escrever_build(build)
	while h.pontos > 0 and build == "":
		var antes := h.pontos
		for em: String in ["fio_novo", "ossos_fortes", "mao_pesada"] if h.nivel % 2 == 0 else ["avancar", "ossos_fortes", "estalar", "fio_novo", "mao_pesada", "pano_grosso", "brasa_guardada", "cortejo"]:
			if h.escrever(em):
				break
		if h.pontos == antes:
			return


func _rever() -> void:
	_por_rever = true


## Quanto a peça melhora os números do alto da ficha, somadas as partes. Só o piloto dá nota: na tela não há.
func _ganho(item: Dictionary) -> float:
	var g := 0.0
	for m in Ficha.mudancas(j.heroi, item):
		if m["id"] in ["dano", "resistir", "exercito"]:
			g += 100.0 * log(float(m["fica"]) / float(m["era"]))  # trocar e destrocar dão contas opostas: ele não fica nisso
		elif m["id"] in ["mana_do_golpe", "habilidade_pct", "recarga_pct", "roubo_de_vida_pct"]:
			g += 0.5 * (float(m["fica"]) - float(m["era"]))
	return g


## Quanto lhe vale o poder da peça, na mesma conta: só se serve à barra e nenhuma outra peça o traz.
const VALE_UM_PODER := 9.0


func _do_poder(item: Dictionary) -> float:
	return VALE_UM_PODER if Poderes.da_peca(item) != "" and _falta_vestir(Poderes.da_peca(item), item["encaixe"]) else 0.0


func _falta_vestir(id: String, fora: String) -> bool:
	return j.heroi.serve_o_poder(id) and not Itens.ENCAIXES.any(func(e: String) -> bool: return e != fora and Poderes.da_peca(j.heroi.equipado.get(e, {})) == id)


## A arma da build vale mais que qualquer número; sem build, a de osso ou a que vier.
func _vale_vestir(item: Dictionary) -> float:
	var g := _ganho(item) + _do_poder(item) - _do_poder(j.heroi.equipado.get(item["encaixe"], {}))
	if item["encaixe"] != "arma":
		return g
	var veste: Dictionary = j.heroi.equipado.get("arma", {})
	return g + 100.0 * (_serve_a_build(item) - (_serve_a_build(veste) if not veste.is_empty() else 0))


func _serve_a_build(item: Dictionary) -> int:
	if build == "":
		return 0 if so_osso and (item.has("elemento") or Itens.tipo(item) == "pa") else 1
	var quer: Dictionary = Arvore.builds()[build]["arma"]
	return int(String(Itens.familias("arma")[quer["familia"]]["tipo"]) == Itens.tipo(item)) * 2 + int(quer.has("elemento") and item.get("elemento", "") == quer["elemento"])


func _alvo_da_ordem() -> String:
	for id: String in ordem:
		if not j.mundo.tomado(id) and (not j.guerra.retomadas.has(id) or float(j.guerra.retomadas[id]["ha"]) >= reconquista_com):
			return id
	return ""


func _seguir() -> Vector3:
	if _pensa_caminho > 0.0:
		return Vector3.ZERO
	var f := j.frade
	# exército: sem ele não se abre lenha nem se dobra; volta ao marco mais perto e espera o ossário
	var quer := 0 if sem_ossario or not j.comecou else mini(3, j.contas_maximas)
	if j.lacaios.size() >= quer:
		_buscando = false
	elif j.lacaios.size() < mini(2, quer) or _buscando:
		_buscando = true
		var m := _marco_mais_perto()
		return _ate(m) if f.position.distance_to(m) > 3.0 else Vector3.ZERO
	var as_compras := _ao_patio()
	if as_compras != Vector3.INF:
		return as_compras
	for n in j.despojos.no_chao:
		if (n["onde"] as Vector3).distance_to(f.position) < 12.0 and j.heroi.cabe_na_bolsa():
			return _ate(n["onde"])
	j.destino = _alvo_da_ordem()
	var c := j.conquista_aqui()
	if _vai_cortar and j.coluna.marcha() and (c == null or c.etapa not in [Conquista.Etapa.DOBRE, Conquista.Etapa.DOBRANDO]):
		j.destino = Coluna.ID
		var la := j.proximo_destino()
		return _ate(la) if la.distance_to(f.position) > 1.0 else Vector3.ZERO
	var fraco := _encher_antes(c)
	if fraco != Vector3.INF:
		return fraco
	var da_guerra := _na_guerra(c)
	if da_guerra != Vector3.INF:
		return da_guerra
	var do_evento := _no_evento(c)
	if do_evento != Vector3.INF:
		return do_evento
	if j.destino == "" and not ordem.is_empty() and j.mundo.vale_inteiro() or not ordem.is_empty() and _alvo_da_ordem() == "":  # nada por tomar: espera num marco
		var casa := _marco_mais_perto()
		return _ate(casa) if f.position.distance_to(casa) > 3.0 else Vector3.ZERO
	if c and c.etapa in [Conquista.Etapa.DOBRE, Conquista.Etapa.DOBRANDO]:
		if j.uso_aqui() == "Dobre" and _apertou <= 0.0:
			_apertou = 1.5
			apertar.call("usar")
		return _ate(c.praca()) if f.position.distance_to(c.praca()) > 1.5 else Vector3.ZERO
	var alvo := j.proximo_destino()
	return _ate(alvo) if alvo != Vector3.INF and f.position.distance_to(alvo) > 1.0 else Vector3.ZERO


## Viaja ao mosteiro, arruma a bolsa, gasta, e volta à cidade mais perto do que falta. INF = não há compras a fazer.
func _ao_patio() -> Vector3:
	if gasta and not j.heroi.cabe_na_bolsa() and j.conquista_aqui() == null:  # a meio de um cerco a peça fica no chão: sair é perder a cidade
		_ir_ao_patio = true
	if _ir_ao_patio and j.conquista_aqui() and j.conquista_aqui().etapa in [Conquista.Etapa.DOBRE, Conquista.Etapa.DOBRANDO] or not _ir_ao_patio and _volta_de == "":
		return Vector3.INF
	var onde := j.mosteiro.onde("rui") + Vector3(1.0, 0, 1.2)
	var la := j.frade.position.distance_to(onde) < 22.0
	if not j.despojos.pendente.is_empty() or j.sem_viagem() != "":
		return _ate(onde) if la and _ir_ao_patio else Vector3.INF
	if _ir_ao_patio and not la:
		return Vector3.ZERO if j.viajar(Jornada.MOSTEIRO) else Vector3.INF
	if _ir_ao_patio:
		if j.frade.position.distance_to(onde) > 1.8:
			return _ate(onde)
		arrumar()
		_ir_ao_patio = false
		_volta_de = Jornada.MOSTEIRO
	var para := j.regiao.lugar(_alvo_da_ordem()) if _alvo_da_ordem() != "" else null
	_volta_de = ""
	if para:
		var melhor := Jornada.MOSTEIRO
		for l in j.regiao.lugares:
			if j.mundo.tomado(l.id) and j.onde_fica(l.id).distance_to(j.onde_fica(para.id)) < (j.frade.position if melhor == Jornada.MOSTEIRO else j.onde_fica(melhor)).distance_to(j.onde_fica(para.id)):
				melhor = l.id
		if melhor != Jornada.MOSTEIRO:
			j.viajar(melhor)
			return Vector3.ZERO
	return Vector3.INF


## Como um jogador simples: arruma o que não é Raro, para saber quanto tem; veste a Rara que ganha com o poder que lhe pode gravar;
## guarda no Livro os poderes que não tem, desmancha enquanto lhe falta Ferro para o ouro que tem e vende o resto;
## grava os poderes que servem à barra, compra o que melhora os números, e melhora o que veste.
func arrumar() -> void:
	var h := j.heroi
	var b := j.mosteiro.banca
	pateo["visitas"] += 1
	_despejar(false)
	for item in h.bau.duplicate():  # o que o chão mandou para o baú
		if h.cabe_na_bolsa():
			h.mudar_de_monte(item)
	for i in range(h.bolsa.size() - 1, -1, -1):
		if _vale_vestir(h.bolsa[i]) > 0.01:
			h.vestir(i)
	_vestir_para_gravar()
	_despejar()
	b.vendidas.clear()
	_gravar_o_que_falta()
	gravou_em.append([j.mundo.conquistas(), int(pateo["gravacoes"]), h.poderes_vestidos().keys().filter(h.serve_o_poder).size()])
	while true:
		var qual := -1
		var melhor := 6.0  # menos do que isto não vale o ouro
		for i in b.pecas.size():
			if not b.pecas[i].is_empty() and h.pode_pagar(Precos.compra(b.pecas[i])) and _vale_vestir(b.pecas[i]) > melhor:
				melhor = _vale_vestir(b.pecas[i])
				qual = i
		if qual < 0:
			break
		pateo["ouro_compras"] += Precos.compra(b.pecas[qual])
		b.comprar(h, qual)
		h.vestir(h.bolsa.size() - 1)
		pateo["compras"] += 1
	var mexeu := true
	while mexeu:
		mexeu = false
		for e: String in ["arma", "peito", "cabeca", "bracos", "pernas", "pes"]:
			var item: Dictionary = h.equipado.get(e, {})
			if not item.is_empty() and Oficina.pode_melhorar(h, item):
				pateo["ouro_melhorias"] += Precos.melhorar(item).x
				Oficina.melhorar(h, item)
				pateo["melhorias"] += 1
				mexeu = true


## `raras`: também vende as Raras.
func _despejar(raras := true) -> void:
	var h := j.heroi
	for item in h.bolsa.duplicate():
		if not raras and item["raridade"] == "raro":
			continue
		var ensina := Poderes.da_peca(item) != "" and Poderes.sorte_da_peca(item) > float(h.livro.get(Poderes.da_peca(item), -1.0))
		if ensina or item["raridade"] != "raro" and item["raridade"] != "lendario" and (h.ferro < 12 or h.ouro > 60 * h.ferro):  # com ouro de sobra, o que falta é Ferro
			pateo["desmanchadas"] += int(Oficina.desmanchar(h, item) > 0)
		else:
			var rende := j.mosteiro.banca.vender(h, item)
			pateo["vendidas"] += int(rende > 0)
			pateo["ouro_vendas"] += rende


## O poder do Livro que esta peça levaria já, se estivesse no corpo. "" = nenhum, ou não há com que pagar.
func _gravavel(item: Dictionary) -> String:
	var h := j.heroi
	if item.is_empty() or not Oficina.aceita_poder(item) or _do_poder(item) > 0.0:
		return ""
	for id: String in Oficina.do_livro_para(h, item):
		if _falta_vestir(id, item["encaixe"]) and Oficina.pode_gravar(h, item, id):
			return id
	return ""


## Antes de vender uma Rara, conta o poder que se podia gravar nela, e o que a do corpo também podia levar.
func _vestir_para_gravar() -> void:
	var h := j.heroi
	for i in range(h.bolsa.size() - 1, -1, -1):
		var item := h.bolsa[i]
		if item["raridade"] == "raro" and _gravavel(item) != "":
			var na_do_corpo := VALE_UM_PODER if _gravavel(h.equipado.get(item["encaixe"], {})) != "" else 0.0
			if _vale_vestir(item) + VALE_UM_PODER - na_do_corpo > 0.01:
				h.vestir(i)


## Rara ou Lendária vestida sem um poder que sirva à barra leva o primeiro do Livro que lhe falte.
func _gravar_o_que_falta() -> void:
	var h := j.heroi
	for item: Dictionary in h.equipado.values():
		var id := _gravavel(item)
		if id != "":
			pateo["ouro_gravar"] += Precos.gravar(item).x
			Oficina.gravar(h, item, id)
			pateo["gravacoes"] += 1


## Fraco e sem poção, com um evento, um fogo ou um chefe à espera, vai primeiro ao Santuário: ali o cinto enche, e ele bebe. INF = está bem.
func _encher_antes(c: Conquista) -> Vector3:
	var f := j.frade
	var ev := j.regente.agora
	var chamam := ev != null and ev.correndo() and ev.distancia(f.position) <= eventos_a and eventos_a > 0.0 \
			or j.guerra.fogo.aceso() and (perfil == "derruba" or perfil == "nomes" and j.guerra.ultima)
	chamam = chamam or c != null and c.etapa == Conquista.Etapa.CHEFE and j.sem_luta > 3.0
	if not chamam or (f as Frade).pocoes > 0 or f.vida >= f.vida_maxima * juizo or c and c.etapa in [Conquista.Etapa.DOBRE, Conquista.Etapa.DOBRANDO]:
		return Vector3.INF
	var m := _marco_mais_perto()
	return _ate(m) if f.position.distance_to(m) > 3.0 else Vector3.ZERO


## O que o perfil faz agora da guerra: apagar o fogo ou segurar a praça. INF = nada.
func _na_guerra(c: Conquista) -> Vector3:
	var g := j.guerra
	var f := j.frade
	if c and c.etapa in [Conquista.Etapa.CHEFE, Conquista.Etapa.DOBRE, Conquista.Etapa.DOBRANDO]:
		return Vector3.INF
	if g.fogo.aceso() and (perfil == "derruba" or perfil == "nomes" and g.ultima):
		if j.uso_aqui() == "Apagar" and _apertou <= 0.0:
			_apertou = 1.5
			apertar.call("usar")
			return Vector3.ZERO
		j.destino = FogoDeReuniao.ID
		var la := g.onde_e_o_fogo(f.position)
		return _ate(la) if f.position.distance_to(la) > 1.8 else Vector3.ZERO
	if perfil == "maior" and g.tramando() and g.alvo != "" and g.fase in [Guerra.Fase.MARCHAM, Guerra.Fase.TOMAM] and _e_a_maior(g.alvo):
		var praca := j.lugar_do_marco("%s/0" % g.alvo) if g.fase == Guerra.Fase.MARCHAM else g.coluna.onde()
		return _ate(praca) if f.position.distance_to(praca) > 3.0 else Vector3.ZERO
	return Vector3.INF


## Nomes para a cova, passos para a batida, mão na janela. Sem nomes que cheguem, espera na zona por quem venha. INF = nada.
func _no_evento(c: Conquista) -> Vector3:
	var ev := j.regente.agora
	var f := j.frade
	j.fazer_no_santuario("mare")
	if ev == null or not ev.correndo() or ev.distancia(f.position) > eventos_a or c and c.etapa in [Conquista.Etapa.CHEFE, Conquista.Etapa.DOBRE, Conquista.Etapa.DOBRANDO]:
		return Vector3.INF
	if ev == _largou or _sem_queda_s > CANSA_S:  # não vem ninguém: segue a vida, como gente faria
		_largou = ev
		return Vector3.INF
	if ev is Transbordo and (ev as Transbordo).faltam() < 0:
		return Vector3.INF
	if ev.rotulo() != "" and j.uso_aqui() == ev.rotulo():
		if _apertou <= 0.0:
			_apertou = 1.5
			apertar.call("usar")
		return Vector3.ZERO
	j.destino = EventoDoMapa.ID
	var la := ev.alvo()
	if la != Vector3.INF:
		return _ate(la) if f.position.distance_to(la) > 0.8 else Vector3.ZERO
	return _ate(ev.centro()) if not ev.dentro(f.position) or ev.distancia(f.position) > 0.0 else Vector3.ZERO


func _e_a_maior(id: String) -> bool:
	return j.mundo.forcas_tomadas.keys().all(func(o: String) -> bool: return j.regiao.lugar(o).quarteiroes.size() <= j.regiao.lugar(id).quarteiroes.size())


## Marcos que ele tem, o do quarteirão mais perto primeiro.
func _marco_mais_perto() -> Vector3:
	var melhor := Regiao.em3(j.regiao.inicio + Vector2(3.6, -4.2))
	for l in j.regiao.lugares:
		for i in l.quarteiroes.size():
			var p := Regiao.em3(l.quarteiroes[i]["c"])
			if j.mundo.quarteiroes[l.id][i] and p.distance_to(j.frade.position) < melhor.distance_to(j.frade.position):
				melhor = p
	return melhor


## Os emprestados dão lugar enquanto faltam mortos dele para o dobre.
func _cabe() -> bool:
	return super() or j.tem_emprestado() and j.lacaios.filter(func(l: Lacaio) -> bool: return not l.emprestado).size() < 3


## Sai do chão aceso (se viu a tempo), corre atrás da mensageira, manda os mortos no trecho apagado.
func _responder() -> Vector3:
	var f := j.frade as Frade
	if not _faixa.is_empty() and _sai and _faixa_s >= REACAO:
		var d := (_faixa["centro"] as Vector3) - f.position
		d.y = 0.0
		if d.length() > float(_faixa["de"]) - 0.2 and d.length() < float(_faixa["ate"]) + 0.5:
			contagem["desvios"] += 1
			return d.normalized()
		return Vector3.ZERO
	var c := j.conquista_aqui()
	if c == null:
		return Vector3.INF
	if c.defesa is DefesaDoCasal:
		var m := (c.defesa as DefesaDoCasal).mensageira
		if is_instance_valid(m) and m.vivo():
			if f.pode_usar("avancar") and j.contas() >= 1 and _pensa_habilidade <= 0.0:
				_pensa_habilidade = 1.0
				apertar.call("avancar")
				return Vector3.ZERO
			if f.distancia(m) <= 1.5 and f.no_cone(m, -0.2):
				_batendo = true
				return Vector3.ZERO
			return _ate(m.position)
	if c.defesa is DefesaDaFeira and c.etapa == Conquista.Etapa.QUARTEIROES and j.sem_luta > 0.5:
		return _ver_trecho(c.defesa as DefesaDaFeira)
	return Vector3.INF


func _ver_trecho(d: DefesaDaFeira) -> Vector3:
	var f := j.frade as Frade
	for s in d.sinais():
		var t: Dictionary = s["t"]
		var c := Regiao.em3(t["c"])
		var longe := d.fora_do_trecho(t, f.position)
		if not s["armado"] or f.position.distance_to(c) > 11.0 or longe < 3.1:
			continue
		if not _na_frente.has(t["id"]):
			_na_frente[t["id"]] = vagar < 1.5 and j.contas() >= 2 and _sorte.randf() < 0.5
			_espera_trecho = 9.0
		if not _na_frente[t["id"]] or _espera_trecho <= 0.0:
			continue
		if j.mira_da_ordem(null, Vector3.INF)["ponto"] == Vector3.INF:  # ainda não está de frente
			return (c - f.position).normalized() * 0.3
		if f.pode_usar("avancar") and not j.avancando():
			apertar.call("avancar")
		return Vector3.ZERO
	return Vector3.INF


## Quem dorme longe fica para quando ele chegar lá: não corre atrás de quem ainda não o viu.
func _serve(c: Campones) -> bool:
	return c.acordado() or j.frade.distancia(c) < 11.0 and j.destino not in [Coluna.ID, FogoDeReuniao.ID]


func _ate(ponto: Vector3) -> Vector3:
	if j.frade.position.distance_to(_onde_estava) > 2.0:
		_onde_estava = j.frade.position
		_desde = j.tempo
	elif j.sem_luta > 3.0 and j.tempo - _desde > 3.0:  # anda e não sai do lugar: em linha reta não dá
		_pelo_caminho_ate = j.tempo + 12.0
		_rota.clear()
		_desde = j.tempo
	if ponto.distance_to(j.frade.position) > (6.0 if j.tempo < _pelo_caminho_ate else 30.0):  # viagem longa: segue o caminho da seta
		var t := j.terreno as TerrenoMundo
		if _rota.is_empty() or _rota[-1].distance_to(ponto) > 2.0 or _rota[0].distance_to(j.frade.position) > 9.0:
			_rota = _por_fora(t, ponto) if j.destino in [Coluna.ID, FogoDeReuniao.ID] else t.caminho(j.frade.position, ponto)
		while _rota.size() > 1 and _rota[0].distance_to(j.frade.position) < 3.0:
			_rota.remove_at(0)
		if not _rota.is_empty():
			return super(_rota[0])
	return super(ponto)


var _rota := PackedVector3Array()
var _onde_estava := Vector3.INF
var _desde := 0.0
var _pelo_caminho_ate := -1.0


## Quem vai à guerra não atravessa lenha fechada de outra cidade: dá a volta, como gente faria.
func _por_fora(t: TerrenoMundo, ponto: Vector3) -> PackedVector3Array:
	if t._grossa == null:
		t._montar_grossa()
	var antes := {}
	for id: String in t.fechadas:
		var c: Vector2 = t._centros[t._tranqueiras[id]]
		for x in range(-3, 4):
			for y in range(-3, 4):
				var q := t._celula(Vector3(c.x, 0, c.y)) / 2 + Vector2i(x, y)
				if t._grossa.is_in_boundsv(q) and not antes.has(q):
					antes[q] = t._grossa.get_point_weight_scale(q)
					t._grossa.set_point_weight_scale(q, 80.0)
	var r := t.caminho(j.frade.position, ponto)
	for q: Vector2i in antes:
		t._grossa.set_point_weight_scale(q, antes[q])
	return r
