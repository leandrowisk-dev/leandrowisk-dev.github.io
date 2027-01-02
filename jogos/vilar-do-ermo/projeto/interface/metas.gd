class_name Metas
extends RefCounted
## As três metas de Missões: o que fazer agora, tirado do estado da partida, com qualquer save. Nada aqui se guarda: a mesma partida
## dá sempre as mesmas metas. Com as Ondas abertas: o próximo degrau, a masmorra e um poder que falta no Livro; o Tormento por abrir é a
## primeira reserva. Antes: a próxima fortaleza, a masmorra (do nível dela em diante) e o que o herói tem por crescer; evento e lugar são a
## primeira reserva. Se uma já não existe, entra uma das reservas.
##
## Uma meta: {id, qual, alvo, tipo, sinal, nome, da, conta, feitos, de (ou relogio), diz, ganha, leva, botao}.
##   id = muda quando a meta é outra; qual + alvo = com que se confere (`cumprida`); leva = para onde o botão vai ("" = não há para onde).

## Aonde o botão leva quando não é um lugar do mapa.
const TORMENTO := "tormento"
const ARVORE := "arvore"
const DO_CORPO := {"arma": "a arma", "cabeca": "a cabeça", "peito": "o peito", "bracos": "os braços", "pernas": "as pernas", "pes": "os pés"}


static func do_vale(j: Jornada) -> Array[Dictionary]:
	var saida: Array[Dictionary] = []
	var fila: Array = [_degrau, _masmorra, _poder, _tormento] if j.atividades.ondas.aberta() else [_fortaleza, _masmorra, _crescer, _novidade]
	for faz: Callable in fila + [_crescer, _lugar, _poder, _peca, _mare, _ouro, _quedas]:
		var m: Dictionary = faz.call(j)
		if not m.is_empty() and not saida.any(func(s: Dictionary) -> bool: return s["id"] == m["id"]):
			saida.append(m)
		if saida.size() >= int(_r()["quantas"]):
			break
	return saida


## O que a meta pedia já está feito. Uma meta que só deixou de servir (o evento passou, outro lugar ficou mais perto) não conta.
static func cumprida(j: Jornada, m: Dictionary) -> bool:
	var h := j.heroi
	var alvo: Variant = m["alvo"]
	match m["qual"]:
		"fortaleza":
			return j.mundo.tomado(alvo)
		"nivel":
			return h.nivel >= int(alvo)
		"pontos":
			return h.pontos <= 0
		"lugar":
			return alvo in j.usados
		"degrau", "tormento":
			return h.degrau_aberto() > int(alvo)
		"brasas":
			return int(h.recordes.get("ondas_almas", 0)) >= int(alvo)
		"achar":
			return h.ja_tem_o_poder(alvo)
		"guardar":
			return h.livro.has(alvo)
		"mais_forte":
			return float(h.livro.get(alvo[0], 0.0)) > float(alvo[1])
		"peca":
			return h.poder_vestido(alvo[0]) >= int(alvo[1])
		"encher_a_mare":
			return h.fome >= int(alvo)
		"soltar_a_mare":
			return h.fome < int(alvo)
		"ouro":
			return h.ouro >= int(alvo)
		"masmorra":
			return j.atividades.masmorra.vitorias(m["masmorra"]) > int(alvo)
		"quedas":
			return j.quedas >= int(alvo)
	return false


# --- a masmorra ---

## Nunca acaba: a Lendária certa vem na primeira vitória e depois de tantas em tantas.
static func _masmorra(j: Jornada) -> Dictionary:
	var m := j.atividades.masmorra
	var q := m.a_melhor()
	if q == "":
		return {}
	var v := m.vitorias(q)
	var faltam := m.faltam_para_a_lendaria(q)
	var cada := int(m.premio(q)["lendaria"]["a_cada"]) if v > 0 else 1
	var sala := int(m.partida(q).get("sala", 0))
	return {"id": "%s:%d" % [Masmorra.sinal_de(q), v], "masmorra": q, "qual": "masmorra", "alvo": v, "tipo": "masmorra", "sinal": "s_porta", "nome": "Vencer %s" % TextosDaMasmorra.com_artigo(m, q),
		"da": m.que_promete(q) if faltam == 1 else "Faltam %d vitórias para a Lendária certa" % faltam,
		"conta": "Vitórias para a Lendária", "feitos": cada - faltam, "de": cada,
		"diz": "Você parou na sala %d de %d." % [sala + 1, m.quantas(q)] if sala > 0 else "São %d salas, e no fim %s. Cair repete só a sala." % [m.quantas(q), m.dela(q)["chefe"]] + _quantos_faltam(j, m, q),
		"ganha": [["sobe", "Um poder seu fica mais forte"], ["suprema", "1 Lendária: %s" % m.que_da(q)]], "leva": Masmorra.sinal_de(q), "botao": "Jogar" if sala == 0 else "Continuar"}


## Na que dá o poder que falta, quantos são. Vazio nas outras, ou sem nenhum a faltar.
static func _quantos_faltam(j: Jornada, m: Masmorra, q: String) -> String:
	var n := Premios.que_faltam(j.heroi).size() if m.premio(q)["lendaria"].get("poder", "") == "falta" else 0
	return "" if n == 0 else (" Falta 1 poder." if n == 1 else " Faltam %d poderes." % n)


# --- com o vale tomado ---

static func _degrau(j: Jornada) -> Dictionary:
	if not j.atividades.ondas.aberta():
		return {}
	var d := j.heroi.degrau_aberto()
	var abre := Dificuldade.proxima(d)
	var tambem := " e o %s" % Dificuldade.nome(abre) if abre != "" and Dificuldade.pede(abre) == d else ""
	var da := "Abre o degrau %d%s" % [d + 1, tambem]
	return {"id": "degrau:%d" % d, "qual": "degrau", "alvo": d, "tipo": "ondas", "sinal": "s_fogo", "nome": "Vencer o degrau %d das Ondas" % d, "da": da,
		"conta": "Degraus vencidos", "feitos": d - 1, "de": d, "diz": "Aguente cinco ondas na Ermida e derrube o chefe.",
		"ganha": [["sobe", da], ["bau", "Brasas para abrir os baús"]], "leva": Ondas.ID, "botao": "Jogar"}


## O próximo Tormento por abrir. Com todos abertos, bater o próprio recorde: não acaba.
static func _tormento(j: Jornada) -> Dictionary:
	if not j.atividades.ondas.aberta():
		return {}
	var d := j.heroi.degrau_aberto()
	var id := Dificuldade.proxima(d)
	if id == "":
		return _recorde(j)
	var pede := Dificuldade.pede(id)
	return {"id": id, "qual": "tormento", "alvo": pede, "tipo": "tormento", "sinal": TextosDaDificuldade.sinal(id), "nome": "Abrir o %s" % Dificuldade.nome(id), "da": "Peças até Poder %d" % Dificuldade.teto_do_poder(id),
		"conta": "Degraus vencidos", "feitos": mini(d - 1, pede), "de": pede, "diz": "%s. O vale fica mais duro e paga melhor." % TextosDaDificuldade.falta(id),
		"ganha": [["bau", TextosDaDificuldade.pecas(id)]], "leva": TORMENTO, "botao": "Ver Tormentos"}


static func _recorde(j: Jornada) -> Dictionary:
	var tem := int(j.heroi.recordes.get("ondas_almas", 0))
	var bau := int(j.atividades.ondas.regra()["baus"]["lendario"]["almas"])
	var passo := int(_r()["brasas_de"])
	var alvo := bau if tem < bau else (tem / passo + 1) * passo
	return {"id": "brasas:%d" % alvo, "qual": "brasas", "alvo": alvo, "tipo": "recorde", "sinal": "s_coroa", "nome": "Juntar %d Brasas numa partida" % alvo, "da": "Chega para o baú Lendário" if alvo == bau else "Mais Brasas, mais baús",
		"conta": "O seu recorde", "feitos": tem, "de": alvo, "diz": "Elites, ofertas com perigo e degraus altos dão mais Brasas.",
		"ganha": [["suprema", "Baú Lendário: %d Brasas" % bau], ["bau", "O que sobra abre os outros"]], "leva": Ondas.ID, "botao": "Jogar"}


# --- a campanha ---

static func _fortaleza(j: Jornada) -> Dictionary:
	var qual := j.mais_facil()
	if qual == "":
		return {}
	var l := j.regiao.lugar(qual)
	var total := l.quarteiroes.size()
	var feitos := total - j.mundo.faltam(l.id)
	return {"id": l.id, "qual": "fortaleza", "alvo": l.id, "tipo": "fortaleza", "nome": "Vencer %s" % TextosDosLugares.com_artigo(l.id, l.nome), "da": "1 Lendária, à escolha entre 3", "conta": "Quarteirões vencidos", "feitos": feitos, "de": total,
		"diz": "Vença cada quarteirão e derrube quem manda lá." if feitos < total else "Falta quem manda lá.",
		"ganha": [["suprema", "1 Lendária, à escolha entre 3"], ["vela", "Ponto de viagem"]], "leva": l.id, "botao": "Ir até lá"}


## Ponto na mão: usá-lo, sem dizer em quê. Senão, o nível seguinte. No topo, nada.
static func _crescer(j: Jornada) -> Dictionary:
	var h := j.heroi
	if h.pontos > 0:
		var total := h.pontos + h.gastos()
		return {"id": "pontos:%d" % total, "qual": "pontos", "alvo": 0, "tipo": "pontos", "sinal": "s_rolo", "nome": "Usar %s na árvore" % TextosDaArvore.pontos(h.pontos), "da": "Habilidade nova ou mais forte",
			"conta": "Pontos usados", "feitos": h.gastos(), "de": total, "diz": "Escolha o que quiser na árvore. Trocar é grátis fora da luta.",
			"ganha": [["sobe", "Habilidade nova ou mais forte"]], "leva": ARVORE, "botao": "Ver a árvore"}
	if h.no_topo():
		return {}
	var n := h.nivel + 1
	var sobe: Dictionary = Dados.tabela("rpg")["nivel"]["por_nivel"]
	var pontos := TextosDaArvore.pontos(Arvore.pontos_no(n) - Arvore.pontos_no(h.nivel))
	var ganha: Array = [["rolo", "%s na árvore" % pontos], ["mais", "+%d de vida, +%d%% de dano" % [int(sobe["vida_maxima"]), int(sobe["dano_pct"])]]]
	return {"id": "nivel:%d" % n, "qual": "nivel", "alvo": n, "tipo": "nivel", "sinal": "s_sobe", "nome": "Chegar ao nível %d" % n, "da": "%s e mais vida" % pontos,
		"conta": "Experiência", "feitos": h.xp, "de": h.xp_para_subir(), "diz": "Toda luta dá experiência. Lugares e fortalezas dão mais.", "ganha": ganha, "leva": ARVORE, "botao": "Ver a árvore"}


## O evento que corre, ou um lugar por descobrir.
static func _novidade(j: Jornada) -> Dictionary:
	var ev := j.regente.agora
	if ev == null or ev.fase == EventoDoMapa.Fase.AVISO:
		return _lugar(j)
	var ganha: Array = TextosDosEventos.ganha(ev)
	return {"id": EventoDoMapa.ID, "qual": "evento", "alvo": ev.id, "tipo": "evento", "nome": "Enfrentar a Maré Negra" if ev.grande() else "Entrar no %s" % ev.nome(), "da": ganha[0][1], "conta": "Daqui até lá", "relogio": "%d m" % roundi(ev.centro().distance_to(j.frade.position)),
		"diz": " ".join(TextosDosEventos.no_mapa(ev).slice(1)), "ganha": ganha, "leva": EventoDoMapa.ID, "botao": "Ir até lá"}


## O mais perto que ainda não deu o prêmio e está aberto.
static func _lugar(j: Jornada) -> Dictionary:
	var por_fazer := j.atividades.todas.filter(func(a: Atividade) -> bool: return a.id not in j.usados and a.estado != Atividade.Estado.FECHADA)
	if por_fazer.is_empty():
		return {}
	var a: Atividade = por_fazer.reduce(func(um: Atividade, outro: Atividade) -> Atividade: return outro if outro.distancia() < um.distancia() else um)
	var ganha := TextosDosLugares.ganha(a.local["tipo"])
	var todos := j.atividades.todas.size()
	return {"id": a.id, "qual": "lugar", "alvo": a.id, "tipo": "lugar", "lugar": a.local["tipo"], "nome": "Explorar %s" % TextosDosLugares.com_artigo(a.local["tipo"], a.local["nome"]), "da": ganha[0][1],
		"conta": "Lugares do vale", "feitos": j.atividades.todas.filter(func(q: Atividade) -> bool: return q.id in j.usados).size(), "de": todos,
		"diz": "%s Fica a %d m daqui." % [TextosDosLugares.TEXTOS[a.local["tipo"]]["mapa"], roundi(a.distancia())], "ganha": ganha, "leva": a.id, "botao": "Ir até lá"}


# --- o Livro e as peças ---

## Um poder que falta no Livro. Primeiro o que já está na mão e só pede para ser desmanchado; depois um que ele ainda não achou, a começar
## pelos que já lhe podem cair; por fim o que ele veste. Com o Livro cheio, o mesmo poder com mais força.
static func _poder(j: Jornada) -> Dictionary:
	var h := j.heroi
	var todos: Array = Poderes.itens().keys()
	var faltam := todos.filter(func(id: String) -> bool: return not h.livro.has(id))
	if faltam.is_empty():
		return _mais_forte(j, todos)
	var soltas: Array = (h.bolsa + h.bau).filter(func(i: Dictionary) -> bool: return not Itens.trancada(i)).map(Poderes.da_peca)
	for id: String in faltam:
		if id in soltas:
			return _do_livro(h, id, "guardar", "A peça está com você. Desmanche-a no Ferreiro: o poder fica no Livro.")
	var por_achar := faltam.filter(func(id: String) -> bool: return not h.ja_tem_o_poder(id))
	if por_achar.is_empty():
		return _do_livro(h, faltam[0], "guardar", "Está numa peça que você usa. Quando a trocar, desmanche-a no Ferreiro.")
	var podem := por_achar.filter(h.abre_o_poder)
	if podem.is_empty():
		return _do_livro(h, por_achar[0], "achar", _porque_ainda_nao(h, por_achar[0]), j)
	return _do_livro(h, podem[0], "achar", "Pode vir em qualquer Lendária%s. Desmanche-a no Ferreiro e o poder fica no Livro." % (", e o baú Lendário das Ondas dá 1 de 3" if j.atividades.ondas.aberta() else ""), j)


static func _do_livro(h: Heroi, id: String, qual: String, diz: String, j: Jornada = null) -> Dictionary:
	var tem := Poderes.itens().keys().filter(func(p: String) -> bool: return h.livro.has(p)).size()
	var nas_ondas := j != null and j.atividades.ondas.aberta()
	var nome := ("Achar o poder %s" if qual == "achar" else "Guardar o poder %s") % Poderes.nome(id)
	return {"id": "%s:%s" % [qual, id], "qual": qual, "alvo": id, "tipo": "poder", "sinal": "s_suprema", "nome": nome, "da": Poderes.de(id)["curto"], "conta": "Poderes no Livro", "feitos": tem, "de": Poderes.itens().size(),
		"diz": diz, "ganha": [["suprema", Poderes.de(id)["curto"]]], "leva": Jornada.MOSTEIRO if qual == "guardar" else (Ondas.ID if nas_ondas else ""), "botao": "Ir ao Ferreiro" if qual == "guardar" else "Jogar Ondas"}


static func _porque_ainda_nao(h: Heroi, id: String) -> String:
	var muda: String = Poderes.de(id)["muda"]
	if h.habilidades().has(muda):
		return "Só cai a partir do nível %d." % Arvore.nivel(muda)
	return "Só cai depois de você achar a primeira arma destas: %s." % Dados.tabela("armas")[muda]["nome"]


static func _mais_forte(j: Jornada, todos: Array) -> Dictionary:
	var h := j.heroi
	var id: String = todos.reduce(func(a: String, b: String) -> String: return b if float(h.livro[b]) < float(h.livro[a]) else a)
	var sorte := float(h.livro[id])
	if sorte >= 1.0:
		return {}
	var onde := j.atividades.masmorra.a_melhor()
	return {"id": "mais_forte:%s:%.2f" % [id, sorte], "qual": "mais_forte", "alvo": [id, sorte], "tipo": "livro", "sinal": "s_suprema", "nome": "Melhorar o poder %s" % Poderes.nome(id), "da": "O Livro guarda sempre o melhor",
		"conta": "Força no Livro", "feitos": roundi(sorte * 100.0), "de": 100, "diz": "Agora: %s. Firme-o no fim d%s." % [Poderes.texto(id, sorte), TextosDaMasmorra.com_artigo(j.atividades.masmorra, onde)] if onde != "" else "Agora: %s. Uma peça com mais força sobe o número." % Poderes.texto(id, sorte),
		"ganha": [["suprema", Poderes.de(id)["curto"]]], "leva": Masmorra.sinal_de(onde) if onde != "" else "", "botao": "Jogar"}


## O encaixe mais atrasado, até ao Poder que ele já pode ter.
static func _peca(j: Jornada) -> Dictionary:
	var h := j.heroi
	var e: String = Itens.ENCAIXES.reduce(func(a: String, b: String) -> String: return b if h.poder_vestido(b) < h.poder_vestido(a) else a)
	var teto := Oficina.teto(h)
	var tem := h.poder_vestido(e)
	if tem >= teto:
		return {}
	return {"id": "peca:%s:%d" % [e, teto], "qual": "peca", "alvo": [e, teto], "tipo": "peca", "sinal": "s_martelo", "nome": "Melhorar %s até Poder %d" % [DO_CORPO[e], teto], "da": "É a sua peça mais fraca",
		"conta": "Poder de agora", "feitos": tem, "de": teto, "diz": "Vista uma melhor, ou melhore a sua no Ferreiro.", "ganha": [["mais", "Números maiores nas linhas dela"]], "leva": Jornada.MOSTEIRO, "botao": "Ir ao Ferreiro"}


# --- as que não acabam ---

static func _mare(j: Jornada) -> Dictionary:
	if not j.regente.ligado() or not j.regente.conheceu or j.mundo.conquistas() == 0:
		return {}
	var cheia := int(Dados.tabela("eventos")["fome"]["cheia"])
	var tem := mini(j.heroi.fome, cheia)
	var ha := tem >= cheia
	return {"id": "soltar_a_mare" if ha else "encher_a_mare", "qual": "soltar_a_mare" if ha else "encher_a_mare", "alvo": cheia, "tipo": "mare", "sinal": "s_mare", "nome": "Soltar a Maré Negra" if ha else "Encher a Maré", "da": "Peças no lugar que você escolher",
		"conta": "Maré", "feitos": tem, "de": cheia, "diz": TextosDosEventos.fome(tem, cheia)[1], "ganha": [["bau", "Peças no lugar que você escolher"]], "leva": Jornada.MOSTEIRO if ha else "", "botao": "Ir até lá"}


static func _ouro(j: Jornada) -> Dictionary:
	var passo := int(_r()["ouro_de"])
	var alvo := (j.heroi.ouro / passo + 1) * passo
	return {"id": "ouro:%d" % alvo, "qual": "ouro", "alvo": alvo, "tipo": "ouro", "sinal": "s_moeda", "nome": "Juntar %d de ouro" % alvo, "da": "Paga o Ferreiro e a banca", "conta": "Ouro", "feitos": j.heroi.ouro, "de": alvo,
		"diz": "Cai de quem você derruba. Vender peças também dá.", "ganha": [["moeda", "Melhorar, gravar e comprar"]], "leva": "", "botao": ""}


static func _quedas(j: Jornada) -> Dictionary:
	var passo := int(_r()["quedas_de"])
	var alvo := (j.quedas / passo + 1) * passo
	return {"id": "quedas:%d" % alvo, "qual": "quedas", "alvo": alvo, "tipo": "quedas", "sinal": "s_laminas", "nome": "Derrubar %d inimigos" % alvo, "da": "Experiência, ouro e peças", "conta": "Já derrubou", "feitos": j.quedas, "de": alvo,
		"diz": "Contam todos os que caem em qualquer lugar do vale.", "ganha": [["bau", "Experiência, ouro e peças"]], "leva": "", "botao": ""}


static func _r() -> Dictionary:
	return Dados.tabela("metas")
