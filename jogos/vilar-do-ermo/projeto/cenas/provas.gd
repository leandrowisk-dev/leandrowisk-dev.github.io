class_name Provas
extends RefCounted
## Põe cada defesa de cidade no ponto de ser vista, para os roteiros do robô. Só ajeita quem está onde: o resto é a regra andando.

## Acima disto há celulares que fecham a página.
const VIDEO_MB := 155.0

var jogo: Node
var j: Jornada


func _init(o_jogo: Node, a_jornada: Jornada) -> void:
	jogo = o_jogo
	j = a_jornada


func _so(quais: Array) -> void:
	for id: String in j.conquistas:
		for b: Bando in (j.conquistas[id] as Conquista).todos():
			if b not in quais and b.fase != Bando.Fase.VENCIDO:
				b.dar_por_vencido()
	j.encontros.clear()


## Todos voltam para casa pelo grupo de cada um: apagar a figura deixaria o grupo contando com quem não existe.
func esvaziar() -> void:
	for id: String in j.conquistas:
		for b: Bando in (j.conquistas[id] as Conquista).todos():
			b.dormir_de_novo()
	for c in j.corpos.duplicate():
		c.afundar(0.05)


func _casal() -> DefesaDoCasal:
	return (j.conquistas["casal_do_souto"] as Conquista).defesa as DefesaDoCasal


func linha(n := 0) -> Linha:
	return ((j.conquistas["vilar_do_ermo"] as Conquista).defesa as DefesaDaPonte).linhas[n]


func feira() -> DefesaDaFeira:
	return (j.conquistas["pedralva"] as Conquista).defesa as DefesaDaFeira


func _por(onde: Vector3, olhando: Vector3) -> void:
	jogo.call("por_em", onde.x, -onde.z)
	j.frade.olhar_para(olhando)


## Os três do nascente acordam a 6 m; uma corre. `m` = a quantos metros do ferro ele para.
func corrida() -> void:
	var b: Bando = (j.conquistas["casal_do_souto"] as Conquista).quarteiroes[0][2]
	esvaziar()
	(j.conquistas["casal_do_souto"] as Conquista).repovoar()
	j.frade.vida = j.frade.vida_maxima
	_por(b.posto + Vector3(6, 0, 0), b.posto)
	b.montar()
	b.perceber()


## Ele aparece ao lado de quem corre.
func alcancar(m: float) -> void:
	var quem := _casal().mensageira
	if quem:
		var onde := quem.position + (quem.position - _casal().ferro).normalized() * m
		_por(onde, quem.position)


func ver_ferro() -> void:
	_por(_casal().ferro + Vector3(4, 0, 6.6), _casal().ferro)


func ponte(com_lenha: float) -> void:
	_so([linha(0).bando, linha(1).bando])
	if com_lenha == 0.0:
		j.blocos.abrir_tranqueira(linha(0).lenha)
	_por(linha(0).centro + Vector3(0, 0, 3.4 if com_lenha == 1.0 else 0.4), linha(0).centro + Vector3(0, 0, -3))
	if linha(0).bando.fase == Bando.Fase.LONGE:
		linha(0).bando.montar()
	if com_lenha == 0.0:
		linha(0).bando.perceber()


func na_faixa() -> void:
	j.frade.position = linha(0).centro + Vector3(0.3, 0, -1.3)


func fora_da_faixa() -> void:
	j.frade.position = linha(0).centro + Vector3(0, 0, 0.3)


func pelas_costas() -> void:
	_por(linha(0).centro + Vector3(0, 0, -7.5), linha(0).centro)
	if linha(0).bando.fase == Bando.Fase.LONGE:
		linha(0).bando.montar()


func sobram_dois() -> void:
	for n: int in [0, 1, 4]:
		if linha(0).guardas.has(n):
			(linha(0).guardas[n] as Campones).apanhar(9999, j.frade)


## Diante do trecho `i`, a `s` metros do meio (negativo = pelo lado -1).
func trecho(i: float, s: float) -> void:
	var e: Dictionary = feira().trechos[int(i)]
	if j.camponeses.is_empty():
		_so([e["bando"]])
	var c: Vector2 = e["t"]["c"]
	_por(Regiao.em3(c + (e["t"]["eixo"] as Vector2) * s), Regiao.em3(c))


func rearmar() -> void:
	for l in j.lacaios.duplicate():
		j.perder_lacaio(l)
		l.queue_free()
	esvaziar()
	for e in feira().trechos:
		if e["bando"] and (e["bando"] as Bando).fase != Bando.Fase.VENCIDO:
			(e["bando"] as Bando).repovoar()
	feira().repovoar()
	Eventos.voltou.emit()


## Uma linha aberta no meio: um lacaio estoura no peito dos três da frente, pelo botão de verdade.
func estouro_na_linha() -> void:
	j._corpo_antigo(linha(0).centro + Vector3(0, 0, -1.6), j.comando_de(j.frade))
	j.frade.position = linha(0).centro + Vector3(0.6, 0, 1.2)
	j.frade.olhar_para(linha(0).centro + Vector3(0, 0, -3))


## No começo do rasto de quem deu a volta, com a ponte atrás.
func pegadas() -> void:
	var p := j.regiao.pecas.filter(func(q: Dictionary) -> bool: return q["oque"] == "pegada")
	_por(Regiao.em3(p[6]["c"] + Vector2(0.4, 1.6)), Regiao.em3(p[-1]["c"]))


## Diante do trecho apagado em que não mora ninguém.
func trecho_falso(s: float) -> void:
	for e in feira().trechos:
		if e["bando"] == null:
			_so([])
			var c: Vector2 = e["t"]["c"]
			_por(Regiao.em3(c + (e["t"]["eixo"] as Vector2) * s), Regiao.em3(c))


func na_estrada_de(id: String, m: float) -> void:
	var r := j.regiao.lugar(id).retangulo()
	_por(Vector3(r.get_center().x, 0, r.end.y + m), Regiao.em3(r.get_center()))


## Casal e Vilar tomadas pelo caminho das regras, sem parar nas telas de escolha.
func duas_tomadas() -> void:
	for id: String in ["casal_do_souto", "vilar_do_ermo"]:
		var c: Conquista = j.conquistas[id]
		c.etapa = Conquista.Etapa.TOMADA
		c.golpes = {"estalar": 40, "lacaios": 30, "golpe": 30}
		c.dobre_completo.emit(c)
		j.despojos.pendente = {}


## Uma fortaleza vencida e o prêmio recebido, pelo caminho das regras.
func tomada(id: String) -> void:
	var c: Conquista = j.conquistas[id]
	j.comecou = true
	c.etapa = Conquista.Etapa.TOMADA
	c.dobre_completo.emit(c)
	while not j.despojos.pendente.is_empty():
		j.despojos.ficar_com(0)


func ao_marco(id: String) -> void:
	var c: Vector2 = j.regiao.lugar(id).quarteiroes[0]["c"]
	_por(Regiao.em3(c) + Vector3(0.8, 0, 2.0), Regiao.em3(c))


## Diante da Aldara, do Rui ou do baú de uma fortaleza vencida.
func no_lugar_de(quem: String, id: String) -> void:
	var onde := j.mosteiro.onde(quem, id)
	_por(onde + Vector3(0, 0, 1.3), onde)


# --- lugares do campo ---

## A `m` metros do meio do lugar, pelo lado de quem chega, sem encontros de estrada por perto.
func lugar_de_fora(id: String, m: float) -> void:
	j.encontros.clear()
	var a := j.atividades.de(id)
	var lado := (a.ponto("usar") - a.centro).normalized()
	if lado == Vector3.ZERO:
		lado = Vector3.BACK
	for k in 24:
		var p := a.centro + lado.rotated(Vector3.UP, 0.26 * (k / 2 + k % 2) * (1 if k % 2 else -1)) * m
		if (j.terreno as TerrenoMundo).livre(p, 0.6):
			_por(p, a.centro)
			return


## Em cima de um ponto do lugar: "laje/1", "vela/0", "bau/0"... Só ele: o exército fica onde está.
func no_ponto(id: String, qual: String) -> void:
	var a := j.atividades.de(id)
	var partes := qual.split("/")
	var alvo := a.ponto(partes[0], int(partes[1]))
	j.frade.position = j.terreno.limitar(alvo.lerp(a.centro, 0.12), alvo, 0.3)
	j.frade.olhar_para(alvo if alvo.distance_to(j.frade.position) > 0.2 else a.centro)
	(jogo.get("camera") as Node).call("saltar")


func proxima_cova() -> void:
	var a := j.atividades.de("covas_dos_rocadores") as AtividadeCovas
	if a.passo_de == AtividadeCovas.Passo.PISA:
		j.frade.position = a.ponto("cova", a.ordem[a.certas])


func cova_errada() -> void:
	var a := j.atividades.de("covas_dos_rocadores") as AtividadeCovas
	for k in 7:
		if k not in a.ordem:
			j.frade.position = a.ponto("cova", k)
			return


## Fica ao pé de um veio que ainda aguenta.
func ao_pe_do_veio() -> void:
	var a := j.atividades.de("pedreira_da_ponte") as AtividadePedreira
	for i in a.restam.size():
		if a.restam[i] > 0:
			var v := a.ponto("veio", i)
			j.frade.position = j.terreno.limitar(a.centro, v + (a.centro - v).normalized() * 1.5, 0.3)
			return


func no_meio(id: String) -> void:
	j.frade.position = j.terreno.limitar(j.frade.position, j.atividades.de(id).centro, 0.3)


## Falta uma pedra só.
func quase_tudo_quebrado() -> void:
	(j.atividades.de("pedreira_da_ponte") as AtividadePedreira).restam.assign([0, 0, 1])


func comporta_quase() -> void:
	var a := j.atividades.de("moinho_do_passadico")
	j.frade.position = j.terreno.limitar(a.centro, a.ponto("comporta") + Vector3(-1.5, 0, 1.0), 0.3)
	j.atividades.ferir("moinho_do_passadico", 58)


func forno_quase() -> void:
	(j.atividades.de("carvoaria_do_cepo") as AtividadeCarvoaria).tempo = 18.5


func sem_guarda() -> void:
	for b in j.atividades.bandos():
		if b.fase == Bando.Fase.ACORDADO or b.fase == Bando.Fase.DORMINDO:
			b.dar_por_vencido()


## O vale já andado: três feitos, um fechado, dois por fazer e um só visto de longe.
func mapa_andado() -> void:
	for a in j.atividades.todas:
		j.mundo.visitas[a.id] = EstadoDoMundo.Visita.VISITADO
	for id: String in ["covas_dos_rocadores", "ermida_da_charneca", "moinho_do_passadico"]:
		if id not in j.usados:
			j.usados.append(id)
		j.atividades.de(id).estado = Atividade.Estado.FEITA
	j.mundo.visitas["arraial_da_vigia"] = EstadoDoMundo.Visita.DESCOBERTO
	j.atividades.de("moinho_do_passadico").zerar(270.0)


func no_mapa(id: String) -> void:
	(jogo.get("mapa") as Mapa).escolher(id)


## Virado para a ronda, dentro do que ela enxerga.
func na_vista_da_ronda() -> void:
	var q := (j.atividades.de("arraial_da_vigia") as AtividadeArraial).olho()
	if q:
		j.frade.position = j.terreno.limitar(q.position, q.position + q.global_basis.z * 3.4, 0.3)


## Só um deles em cena, a `m` metros, já na luta; o Venâncio fica parado e inteiro.
static var _em_prova_ref: WeakRef

var _em_prova: Campones:
	get:
		return _em_prova_ref.get_ref() if _em_prova_ref else null
	set(c):
		_em_prova_ref = weakref(c)


## A horda a sério, no campo: ele chega ao posto `posto`, com este teto, e acordam tantos bandos dos que estão mais perto.
func horda(posto: String, teto: int, bandos: int) -> void:
	esvaziar()
	j.horda.ritmo.por_teto(teto)
	var todos: Array[Bando] = []
	for e in j.encontros:
		todos.append(e["bando"])
	var qual: Bando = todos.filter(func(b: Bando) -> bool: return b.id == posto)[0]
	todos.sort_custom(func(a: Bando, b: Bando) -> bool: return a.posto.distance_to(qual.posto) < b.posto.distance_to(qual.posto))
	j.levar_para(j.terreno.limitar(qual.posto, qual.posto + Vector3(0.5, 0, 6.5), 0.4))
	j.frade.vida = j.frade.vida_maxima
	(j.frade as Frade).protegido = true  # a foto é da horda, não da morte dele
	for b in todos.slice(0, bandos):
		b.despertar(true)


## Um bando com elite no campo, com estes poderes ("brasa,muro"), acordado ao pé dele.
func elite(poderes: String, receita := "milicia", tipo := "") -> void:
	esvaziar()
	var qual: Dictionary = j.encontros.filter(func(e: Dictionary) -> bool: return (e["dados"]["id"] as String) == "posto_9")[0]
	var o: Vector3 = (qual["bando"] as Bando).posto
	j.levar_para(j.terreno.limitar(o, o + Vector3(0.5, 0, 6.5), 0.4))
	j.frade.vida = j.frade.vida_maxima
	(j.frade as Frade).protegido = true
	var b := Bando.novo(j, "elite_%d" % randi(), Vector2(o.x, o.z), 3)
	b.formar(Bando.de_receita(Dados.tabela("horda")["receitas"][receita], j.sorte, 3), j.sorte)
	var quais: Array[String] = []
	quais.assign(poderes.split(","))
	b.trazer_elite(quais)
	for m in b.membros:
		if m.has("elite") and tipo != "":
			m["tipo"] = tipo
	b.repartir_o_premio(5)
	b.montar()
	j.encontros.append({"dados": {"id": b.id, "c": Vector2(o.x, o.z)}, "tipo": {"bau": false}, "volta": 0.0, "bando": b})
	b.perceber(true)


## Três bandos à volta de um lugar do campo ou da praça de uma povoação, já na luta: `quantos` ao todo, com ele de pé no meio.
func luta_no_lugar(id: String, quantos: int) -> void:
	esvaziar()
	var meio: Vector3
	if j.regiao.lugar(id):  # povoação: na praça, só com quem esta prova chama
		_so([])
		meio = Regiao.em3(j.regiao.lugar(id).praca["c"])
		j.levar_para(j.terreno.limitar(meio + Vector3(0, 0, 3.0), meio + Vector3(0, 0, 2.0), 0.4))
	else:
		meio = j.atividades.de(id).centro
		j.levar_para(j.atividades.de(id).ponto("usar"))
	j.frade.vida = j.frade.vida_maxima
	(j.frade as Frade).protegido = true
	j.horda.ritmo.por_teto(maxi(quantos, 24))
	for i in 3:
		var o := meio + Vector3(5.5, 0, 0).rotated(Vector3.UP, -0.5 + i * TAU / 3.0)
		var b := Bando.novo(j, "lugar_%d_%d" % [i, randi()], Vector2(o.x, o.z), 3)
		b.formar(Bando.de_receita(Dados.tabela("horda")["receitas"][["milicia", "ceifa", "milicia"][i]], j.sorte, 3, quantos / 3), j.sorte)
		b.montar()
		j.encontros.append({"dados": {"id": b.id, "c": Vector2(o.x, o.z)}, "tipo": {"bau": false}, "volta": 0.0, "bando": b})
		b.perceber(true)


func elite_cai() -> void:
	for c: Campones in j.camponeses.duplicate():
		if not c.poderes.is_empty():
			c.apanhar(99999, j.frade)


## Uma peça de cada raridade no chão, em leque à frente dele.
func pecas_no_chao() -> void:
	j.despojos.no_chao.clear()
	var i := 0
	for r: String in Dados.tabela("pecas")["raridades"]:
		var item := j.despojos.sortear(r)
		for k in 200:
			if item["raridade"] == r:
				break
			item = j.despojos.sortear(r)
		j.despojos.largar(item, j.frade.position + Vector3(-3.4 + 2.2 * i, 0, -2.4))
		i += 1


## Põe o mundo `n` conquistas adiante, para virem os tipos que só aparecem depois.
func com_conquistas(n: int) -> void:
	for id: String in ["casal_do_souto", "vilar_do_ermo"].slice(0, n):
		if not j.mundo.tomado(id):
			tomada(id)


func inimigo_novo(tipo: String, m: float) -> void:
	if _em_prova:
		j.camponeses.erase(_em_prova)
		_em_prova.queue_free()
	esvaziar()
	_so([])
	j.frade.vida = j.frade.vida_maxima
	na_estrada_de("pedralva", 14.0)
	_em_prova = Campones.novo(j, tipo, j.frade.position + Vector3(-0.85, 0, 0.5) * m)
	j.receber_campones(_em_prova)
	_em_prova.lutar()


## A Garça parada à espera, sem fôlego para correr, com ele a `m` metros: recua de frente, e depois atira.
func garca_recua(m: float) -> void:
	inimigo_novo("garca", m)
	_em_prova.estado = Campones.Estado.CERCA
	_em_prova._pausa = 1.0
	for par: Array in [["_folego", 30.0], ["_ponto", _em_prova.position], ["_procura", 30.0]]:
		_em_prova.jeito.set(par[0], par[1])


## O gesto que se vê no lugar do golpe da regra. "" = o de sempre.
func gesto_do_novo() -> String:
	return _em_prova.ator.gesto if _em_prova and is_instance_valid(_em_prova) else ""


func derrubar_o_novo() -> void:
	_em_prova.apanhar(9999, j.frade)


## Em que ponto do golpe está quem se prova: "", "aviso" (na pose), "golpe" (já acertou), "queda".
func ponto_do_golpe() -> String:
	if _em_prova == null:
		return ""
	if not _em_prova.vivo():
		return "queda"
	if not _em_prova.golpeando():
		return ""
	if _em_prova.ator.tempo >= float(_em_prova.ator.ficha["impactos"]["attack"]):
		return "golpe"
	return "aviso" if _em_prova.ator.segurando() else "comeca"


## O que os roteiros perguntam.
func estado() -> Dictionary:
	var corre := _casal().mensageira
	return {"corre": is_instance_valid(corre) and corre.estado == Campones.Estado.CORRE, "bate": is_instance_valid(corre) and corre.estado == Campones.Estado.BATE, "tocou": _casal().tocou}


# --- as Ondas ---

## O vale todo dele, o herói vestido e com exército, e a apresentação já vista. `apresenta` = deixa-a por ver.
func vale_todo(apresenta := false) -> void:
	jogo.set("_venceu", true)
	for id: String in j.conquistas:
		if not j.mundo.tomado(id):
			tomada(id)
	j.despojos.pendente = {}
	j.heroi.a_escolher.clear()
	j.heroi.nivel = maxi(j.heroi.nivel, 10)
	for e in Itens.ENCAIXES:
		j.heroi.equipado[e] = Itens.de_raridade(j.sorte, e, 30, "raro")
	j.heroi.ondas["apresentado"] = not apresenta
	jogo.call("dar_exercito", 7)
	j.heroi.mudou.emit()


## Todos os degraus até `n` abertos, com um recorde a condizer. `avisa` = o jogo ainda tem de dizer que Tormentos se abriram.
func degraus(n: int, avisa := false) -> void:
	j.heroi.ondas["degrau_aberto"] = n
	j.heroi.tormento_aberto = 0 if avisa else Dificuldade.tormentos().find(Dificuldade.maior_tormento(n)) + 1
	j.heroi.recordes["ondas_degrau"] = n - 1
	j.heroi.recordes["ondas_almas"] = 84


## Tudo o que tem fim já feito: nível, Tormentos, Livro, lugares e peças no teto.
func tudo_feito() -> void:
	vale_todo()
	degraus(41)
	var h := j.heroi
	h.nivel = int(Dados.tabela("rpg")["nivel"]["maximo"])
	h.pontos = 0
	h.recordes["ondas_almas"] = 137
	for id: String in Poderes.itens():
		h.livro[id] = 1.0
	for e in Itens.ENCAIXES:
		h.equipado[e] = Itens.de_raridade(j.sorte, e, Oficina.teto(h), "raro")
	for a in j.atividades.todas:
		if a.id not in j.usados:
			j.usados.append(a.id)
	j.regente.conheceu = true
	j.destino = ""
	h.fome = 23
	h.mudou.emit()
	j.frade.vida = j.frade.vida_maxima


## Só este lugar do campo por fazer.
func so_falta(id: String) -> void:
	j.usados.clear()
	for a in j.atividades.todas:
		if a.id != id:
			j.usados.append(a.id)


## O Livro com todos os poderes, este quase sem força.
func livro_cheio(menos: String) -> void:
	for id: String in Poderes.itens():
		j.heroi.livro[id] = 0.1 if id == menos else 0.6


## O chefe que vem a seguir nas Ondas.
func chefe_das_ondas(quem: String) -> void:
	Dados.tabela("ondas")["chefe"]["quem"] = [quem]


func no_adro() -> void:
	j.levar_para(j.atividades.ondas.centro)
	Eventos.viajou.emit(Ondas.ID)


## Salta para a onda `n` (6 = o chefe) da partida que corre.
func onda(n: int) -> void:
	var o := j.atividades.ondas
	o._dispersar()
	for c in j.camponeses.duplicate():
		c.queue_free()
	j.camponeses.clear()
	o.onda = n - 1
	o._nova_onda()


## 40 de pé, seja qual for o aparelho que o robô finge ter.
func quarenta() -> void:
	j.horda.ritmo.por_teto(40)
	j.atividades.ondas.aparelho = 40


func onda_resta(s: float) -> void:
	j.atividades.ondas.resta = s


func dar_almas(n: int) -> void:
	j.atividades.ondas._ganhar(n, j.frade.global_position)


func com_ofertas(quais: String) -> void:
	j.atividades.ondas.ofertas.assign(quais.split(","))


func ondas_caem() -> void:
	(j.frade as Frade).protegido = false
	j.frade.apanhar(99999, null)


## O chefe das Ondas cai pelas mãos dele.
func ondas_chefe_cai() -> void:
	for c: Campones in j.camponeses.duplicate():
		if c.tipo in j.atividades.ondas._chefes and c.vivo():
			c.apanhar(99999, j.frade)


## O herói não cai: para as fotos.
func intocavel(sim: bool) -> void:
	(j.frade as Frade).protegido = sim


func ele_cai() -> void:
	j.frade.morrer()


## Escreve no registro quanta memória de vídeo está em uso e quantos estão de pé. O robô só desenha nas fotos: desenha-se aqui, porque
## há memórias que só nascem no primeiro quadro.
func memoria(onde: String) -> void:
	for i in 2:
		RenderingServer.force_draw(false)
	var em_uso := Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0
	if em_uso > VIDEO_MB:
		push_error("%s: %.1f MB de vídeo, o teto é %.0f" % [onde, em_uso, VIDEO_MB])
	print("GRUPO MEMORIA %s: vídeo %.1f MB, texturas %.1f, %d vivos, folhas %s" % [onde, em_uso,
		Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0, j.camponeses.size(), Folhas.lidas()])


## Quanto demora o primeiro quadro do mundo depois de uma tela que tapa tudo, ao lado dos seguintes (ms), e se veio inteiro: a média
## da diferença entre a imagem de antes e a de depois, de 0 a 1.
func volta_do_mundo() -> void:
	var v := jogo.get_viewport()
	var desenha := func() -> float:
		var de := Time.get_ticks_usec()
		RenderingServer.force_draw(false)
		v.get_texture().get_image()  # espera que a placa acabe
		return (Time.get_ticks_usec() - de) / 1000.0
	for i in 3:
		desenha.call()
	var antes := v.get_texture().get_image()
	var primeiros: Array = []
	var firmes: Array = []
	var pior := 0.0
	for i in 5:
		MundoCoberto.cobrir(v)
		desenha.call()
		MundoCoberto.descobrir(v, j.horda.ritmo.escala())
		primeiros.append(roundi(desenha.call()))
		var depois := v.get_texture().get_image()
		pior = maxf(pior, float(antes.compute_image_metrics(depois, false)["mean"]) / 255.0)
		firmes.append(roundi(desenha.call()))
	print("GRUPO VOLTA primeiro quadro %s ms, seguinte %s ms, diferença %.4f" % [primeiros, firmes, pior])


# --- a masmorra ---

static var _duas := ""


## As peças do baú à espera, para ver se são as mesmas depois de fechar o jogo.
func lembra_as_pecas() -> void:
	_duas = JSON.stringify(j.despojos.pendente["itens"].map(Itens.nome))


static func sao_as_mesmas(itens: Array) -> bool:
	return _duas != "" and JSON.stringify(itens.map(Itens.nome)) == _duas


## Encosta-se à candeia desta fila, do lado de onde se vem, e acende-a.
func acende_fila(qual: int) -> void:
	var fardos := j.atividades.masmorra.agora.fardos
	j.levar_para(fardos.candeia_de(fardos.filas[int(qual)]) + Vector3(0, 0, 1.1))
	j.frade.olhar_para(j.frade.position + Vector3.FORWARD)
	fardos.acender(int(qual))


## A Cisterna ainda está escondida para quem joga: os roteiros abrem-na.
func abre_a_cisterna() -> void:
	Dados.tabela("masmorras")["cisterna"]["escondida"] = false
	j.heroi.nivel = maxi(j.heroi.nivel, int(Dados.tabela("masmorras")["cisterna"]["nivel"]))


## Encosta-se a esta roda e gira-a.
func gira_a_roda(qual: int) -> void:
	var a := j.atividades.masmorra.agora.agua
	j.levar_para(Regiao.em3(a.rodas[int(qual)]["c"]) + Vector3(0, 0, 1.0))
	j.frade.olhar_para(j.frade.position + Vector3.FORWARD)
	a.girar(a.rodas[int(qual)]["par"])


## Mudar a água já, sem aviso nem espera: cada par fica com ela em `lado` (0 ou 1).
func agua_em(lado: int) -> void:
	var a := j.atividades.masmorra.agora.agua
	for p in a.pares:
		p.merge({"foi": float(lado), "para": int(lado)}, true)
	a._contar_os_niveis()


## O Almotacé no meio do tanque cheio (ou do seco), sozinho com o Cravo.
func almotace_em(cheio: bool) -> void:
	var s := j.atividades.masmorra.agora as SalaDaCisterna
	var qual := s.agua.tanques.find_custom(func(q: Dictionary) -> bool: return (float(q["nivel"]) >= 0.5) == cheio)
	s.chefe().position = Regiao.em3((s.agua.tanques[qual]["caixa"] as Rect2).get_center())


## Ferido, com o braço a subir já.
func almotace_manda(parte := 0.6) -> void:
	var s := j.atividades.masmorra.agora as SalaDaCisterna
	s.chefe().vida = roundi(s.chefe().vida_maxima * parte)
	s._falta = 0.0


## Com ele ao lado, e sem que o larguem: o carro anda sem piloto.
func com_o_carro() -> void:
	var s := j.atividades.masmorra.agora as SalaDoCarro
	j.levar_para(Regiao.em3(s.onde) + Vector3(0, 0, 1.6))


## A Caseira vai já chamar, e ele pega fogo ao monte onde ela chama.
func caseira_vai() -> void:
	(j.atividades.masmorra.agora as SalaDaCaseira)._falta = 0.0


func fogo_no_monte() -> void:
	var s := j.atividades.masmorra.agora as SalaDaCaseira
	s.fardos.acender(s.monte)


## Gente já de pé e a lutar à volta deste ponto da sala, sem esperar que entre pelas bocas.
func gente_aqui(quantos: int, x: float, avanco: float) -> void:
	var m := j.atividades.masmorra
	for k in ceili(quantos / 12.0):
		var b := m.agora.novo_grupo("aqui%d" % k, "milicia", 12, m.galeria.na_sala(m.sala, x + 3.0 * (k % 3 - 1), avanco + 2.0 * (k / 3)), false)
		m.agora.grupos.append(b)
		b.montar()
		b.perceber(true)


func na_boca(qual := "galeria") -> void:
	j.atividades.masmorra.escolher(qual)
	j.levar_para(j.atividades.masmorra.frente())
	Eventos.viajou.emit(Masmorra.ID)


func na_galeria(qual := "") -> void:
	j._masmorra_pedida = qual
	j._entrar_na_masmorra()


func sai_da_galeria() -> void:
	j._sair_da_masmorra()


## O pior caso de peso: 40 de pé lá dentro, mais do que a regra deixa.
func galeria_com_quarenta() -> void:
	var d: Dictionary = Dados.tabela("masmorras")
	for de: Dictionary in [d] + Masmorra.todas().map(func(q: String) -> Dictionary: return d[q]):
		if de.get("regra", {}).has("em_cena"):
			(de["regra"]["em_cena"] as Dictionary)["normal"] = 40
	j.horda.ritmo.por_teto(40)


## Mais gente do que a sala traz, a entrar pelas bocas: para medir o peso com o teto cheio.
func encher_a_sala(quantos: int) -> void:
	var s := j.atividades.masmorra.agora
	for k in ceili(quantos / 12.0):
		var b := s.novo_grupo("cheia%d" % k, "milicia", 12, Vector2(s.planta["centro"].x, s.planta["centro"].z), false)
		s.grupos.append(b)
		b.despertar(true)


## À porta desta sala (a primeira é 1; ou o id dela, com as salas pela ordem da planta), com as de trás vencidas.
func na_sala(qual: Variant) -> void:
	var m := j.atividades.masmorra
	var n := int(qual) if not qual is String else 1 + (m.dela()["salas"] as Array).find_custom(func(s: Dictionary) -> bool: return s["id"] == qual)
	if m.andando():
		j._sair_da_masmorra()
	m.cavar()  # começa uma partida, se não havia
	if _como.is_empty():  # sem outra ordem pedida, as salas pela ordem da planta
		m.partida().merge({"ordem": 0, "espelho": false, "listas": 0}, true)
	m.partida()["sala"] = int(n) - 1
	m.partida()["pagos"] = []
	j._entrar_na_masmorra()
	j.atividades.masmorra.partida()["sala"] = int(n) - 1


## Estática: cada prova nasce num `Provas` novo, e `na_sala` tem de saber o que a anterior pediu.
static var _como := {}


## Uma partida com esta ordem (0 a 5), este lado, estas listas (um bit por sala) e estas regras ("a,b"). Entra-se com `na_sala` ou pela boca.
func galeria_como(ordem: int, espelho: bool, listas: int, regras := "") -> void:
	var m := j.atividades.masmorra
	if m.andando():
		j._sair_da_masmorra()
	j.heroi.masmorras["partida"] = {}
	m.cavar()
	_como = {"ordem": int(ordem), "espelho": espelho, "listas": int(listas), "regras": Array(regras.split(",", false))}
	m.partida().merge(_como, true)


## Já venceu esta masmorra tantas vezes.
func venceu_a(qual: String, vezes: int) -> void:
	j.heroi.masmorras["vitorias"][qual] = int(vezes)
	j.heroi.mudou.emit()


## Três quedas aqui: o jogo pergunta se quer seguir sem a regra da vez.
func tres_quedas() -> void:
	j.atividades.masmorra.partida()["quedas_aqui"] = 2
	j._voltar_a_sala()


## Encosta-se à pipa parada `i` desta sala e empurra-a para este ponto da sala.
func empurra_pipa(i: int, x: float, avanco: float) -> void:
	var m := j.atividades.masmorra
	var q: Dictionary = m.agora.pipas.paradas[int(i)]
	var para := (m.galeria.na_sala(m.sala, x, avanco) - (q["c"] as Vector2)).normalized()
	j.levar_para(Regiao.em3((q["c"] as Vector2) - para * 1.3))
	j.frade.olhar_para(Regiao.em3(q["c"]))
	m.agora.pipas._empurrar(q)


## No meio da sala, a tantos metros do meio da parede sul.
func na_sala_em(x: float, avanco: float) -> void:
	var m := j.atividades.masmorra
	j.levar_para(Regiao.em3(m.galeria.na_sala(m.sala, x, avanco)))
	Eventos.viajou.emit(Masmorra.ID)


## O Cravo cai: a partida acaba, com o baú.
func masmorra_vence() -> void:
	sala_cai()
	for b in j.atividades.masmorra.bandos():
		b.dar_por_vencido()
	for c: Campones in j.camponeses.duplicate():
		if c.vivo():
			c.apanhar(9999999, j.frade)


## Uma pedra já em cima do Cravo.
func pedra_no_chefe() -> void:
	var s := j.atividades.masmorra.agora as SalaDaForja
	s.pedra = {"c": s.chefe().position, "t": 0.9}


## Uma pipa empurrada já a chegar ao Cepo.
func pipa_no_chefe() -> void:
	var s := j.atividades.masmorra.agora as SalaDaAdega
	var q: Dictionary = s.pipas.paradas[0]
	q["c"] = Vector2(s.chefe().position.x - 2.4, s.chefe().position.z)
	s.pipas._empurrar(q)
	q["rumo"] = Vector2.RIGHT


func poderes_no_livro(quantos: int) -> void:
	for id: String in Poderes.itens().keys().slice(0, int(quantos)):
		j.heroi.livro[id] = 0.35 + 0.05 * (j.heroi.livro.size() % 8)


## Os de pé caem pelas mãos dele, e quem dorme percebe.
func sala_cai() -> void:
	for b in j.atividades.masmorra.bandos():
		if b.fase == Bando.Fase.DORMINDO:
			b.perceber(true)
	for c: Campones in j.camponeses.duplicate():
		if c.na_luta():
			c.apanhar(9999999, j.frade)


## Os três sinais do golpe que vai cair, parados a meio, à volta dele: a roda, a fatia e o risco. Para ver se se leem em cada chão.
func avisos_parados(cheio: float) -> void:
	apagar_avisos()
	var o := j.frade.position
	for q: Array in [[AvisoNoChao._fatia(1.5, PI), Vector3(-2.3, 0.045, -1.3), 0.0], [AvisoNoChao._fatia(2.4, acos(0.6)), Vector3(0, 0.045, -0.9), PI], [AvisoNoChao._tira(0.4, 5.0, 0.55), Vector3(2.0, 0.045, 1.2), PI]]:
		var a := AvisoNoChao.new()
		jogo.add_child(a)
		a.set_process(false)
		a.add_to_group("avisos_da_prova")
		a.mesh = q[0]
		a.position = o + q[1]
		a.rotation.y = q[2]
		(a.material_override as ShaderMaterial).set_shader_parameter("cheio", float(cheio))
		a.show()


func apagar_avisos() -> void:
	for a in jogo.get_tree().get_nodes_in_group("avisos_da_prova"):
		a.queue_free()


## Ele, um de elite e um chefe lado a lado, de aro à vista, e `comuns` atrás.
func aros(comuns: int) -> void:
	for velho in jogo.get_tree().get_nodes_in_group("gente_da_prova"):  # só os desta prova: os outros são dos bandos deles
		j.camponeses.erase(velho)
		velho.queue_free()
	j.em_paz = true
	(j.frade as Frade).protegido = true
	var o := j.frade.position
	for q: Array in [["cravo", Vector3(-2.3, 0, -0.9)], ["domingos", Vector3(2.5, 0, -0.9)]]:
		_de_prova(q[0], o + q[1])
	for i in int(comuns):
		_de_prova(["ajudante", "vizinha", "restolha"][i % 3], o + Vector3(-4.4 + 1.1 * (i % 9), 0, -2.9 - 1.2 * floorf(i / 9.0)))


func _de_prova(tipo: String, onde: Vector3) -> void:
	var c: Campones = jogo.call("_boneco", tipo, onde)
	c.add_to_group("gente_da_prova")
	c.olhar_para(j.frade.position)
