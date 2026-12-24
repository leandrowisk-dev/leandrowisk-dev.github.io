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


func coluna_sai() -> void:
	j.encontros.clear()
	j.sem_luta = 99.0
	j.coluna.espera = 999.0


## `m` metros à frente da coluna, no caminho dela.
func cortar(m: float) -> void:
	j.coluna.andou = maxf(j.coluna.andou, 30.0)
	var p := j.coluna.ponto(j.coluna.andou + m)
	_por(p, j.coluna.ponto(j.coluna.andou))


func derrubar_da_coluna(quantos: float) -> void:
	for c in j.coluna.bando.vivos.slice(0, int(quantos)):
		c.apanhar(99999, j.frade)


func coluna_chega() -> void:
	j.coluna.andou = j.coluna.total


## O que os roteiros perguntam.
func estado() -> Dictionary:
	var corre := _casal().mensageira
	return {"corre": is_instance_valid(corre) and corre.estado == Campones.Estado.CORRE, "bate": is_instance_valid(corre) and corre.estado == Campones.Estado.BATE, "tocou": _casal().tocou}
