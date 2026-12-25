class_name Provas
extends RefCounted
## Põe cada defesa de cidade no ponto de ser vista, para os roteiros do robô. Só ajeita quem está onde: o resto é a regra andando.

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
	var l := j.lacaios[0]
	l.position = linha(0).centro + Vector3(0, 0, -1.6)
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
		j.decidir(false)


## Uma cidade tomada e decidida (tributo), pelo caminho das regras.
func tomada(id: String) -> void:
	var c: Conquista = j.conquistas[id]
	j.comecou = true
	c.etapa = Conquista.Etapa.TOMADA
	c.dobre_completo.emit(c)
	j.despojos.pendente.erase("itens")
	j.decidir(false)


## Falta um segundo para a fase da guerra mudar.
func apressar() -> void:
	j.sem_luta = maxf(j.sem_luta, 5.0)
	j.guerra.segura = 0.0
	j.guerra.falta = 0.05


## Longe de tudo, onde não o veem: na eira do mosteiro.
func longe() -> void:
	_por(Regiao.em3(j.regiao.inicio), Regiao.em3(j.regiao.inicio) + Vector3.FORWARD)
	j.encontros.clear()


func no_mosteiro() -> void:
	var c := Regiao.em3(j.regiao.inicio)
	_por(c + Vector3(3.6, 0, -2.4), c)


## A `m` metros do lume, com ele à vista.
func ao_fogo(m: float) -> void:
	j.encontros.clear()
	var c := j.guerra.fogo.centro
	for k in 24:
		var p := c + Vector3(0, 0, m).rotated(Vector3.UP, 0.26 * (k / 2 + k % 2) * (1 if k % 2 else -1))
		if (j.terreno as TerrenoMundo).livre(p, 0.6):
			_por(p, c)
			return


## Caem os que estão à volta do fogo, menos `ficam`.
func limpar_fogo(ficam: float) -> void:
	for i in 40:
		var b := j.guerra.fogo.bando
		if b == null or b.restam() <= int(ficam):
			return
		if b.vivos.is_empty():
			b.despertar()
			b.passo(9.0, 9.0)
		if b.vivos.is_empty():
			return
		b.vivos[0].apanhar(99999, j.frade)


func com_guarda(id: String, quantos: float, raiz: float) -> void:
	j.guerra.guarda(id).lacaios = int(quantos)
	j.guerra.guarda(id).raiz = int(raiz)


func ao_marco(id: String) -> void:
	var c: Vector2 = j.regiao.lugar(id).quarteiroes[0]["c"]
	_por(Regiao.em3(c) + Vector3(0.8, 0, 2.0), Regiao.em3(c))


func gente_no_mato(n: float) -> void:
	j.guerra.gente = int(n)
	j.guerra.conta["entraram"] = int(n)


## `s` segundos na mão da vila.
func ha_tanto(id: String, s: float) -> void:
	j.guerra.retomadas[id]["ha"] = s


func coluna_sai() -> void:
	j.guerra.tramas = 1
	marcham_ja()


## Quem trama deixa de esperar e sai.
func marcham_ja() -> void:
	j.encontros.clear()
	j.sem_luta = 99.0
	while j.guerra.fase != Guerra.Fase.MARCHAM:
		j.guerra.segura = 0.0
		j.guerra.falta = 0.0
		j.guerra.passo(1.0 / 60.0, 99.0, false)


## `m` metros à frente da coluna, no caminho dela.
func cortar(m: float) -> void:
	j.coluna.andou = maxf(j.coluna.andou, j.coluna.total * 0.5)
	var p := j.coluna.ponto(j.coluna.andou + m)
	_por(p, j.coluna.ponto(j.coluna.andou))


func derrubar_da_coluna(quantos: float) -> void:
	for c in j.coluna.bando.vivos.slice(0, int(quantos)):
		c.apanhar(99999, j.frade)


func coluna_chega() -> void:
	j.coluna.andou = j.coluna.total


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
