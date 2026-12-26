class_name AtividadeArraial
extends Atividade
## Arraial: os vigias cochilam e um faz a ronda. Devagar, o exército espera na borda e ninguém ouve. Barulho cheio ou o
## olhar da ronda acordam todos, e o baú vale menos.

var ruido := 0.0
var acordou := false
var parados: Bando
var ronda: Bando


func bandos() -> Array[Bando]:
	var saida := chamados.duplicate()
	for b: Bando in [parados, ronda]:
		if b:
			saida.append(b)
	return saida


func largar() -> void:
	super()
	parados = null
	ronda = null
	acordou = false


func rotulo() -> String:
	return "Abrir" if estado in [Estado.LIVRE, Estado.ANDANDO] and ponto_perto("bau", 1.6) >= 0 else ""


func gesto() -> Dictionary:
	var c := float(luta.heroi_perto(centro).ator.ficha["impactos"]["cast"])
	return {"anim": "cast", "ritmo": c / float(regra()["bau_segurar_s"]), "efeito": c}


func valer() -> void:
	if rotulo() != "":
		acabar()


## O prêmio depende de como foi.
func regra() -> Dictionary:
	var r := super()
	if not acordou:
		return r
	r = r.duplicate()
	r["premio"] = r["premio_se_acordar"]
	return r


## Vai no passo de quem não quer ser ouvido? Parado também vale.
func devagar() -> bool:
	var f := luta.heroi_perto(centro)
	var h := luta.comando_de(f).heroi
	return f.direcao == Vector3.ZERO or f.velocidade <= float(h.da_classe()["corpo"]["velocidade_andar"]) * h.vezes("velocidade_ao_andar_pct") + 0.01


func passo(delta: float, sem_luta: float) -> void:
	super(delta, sem_luta)
	for b: Bando in [parados, ronda]:
		if b == null:
			continue
		if b.fase == Bando.Fase.LONGE and estado == Estado.FEITA:  # não há mais o que guardar
			largar()
			return
		if b.fase == Bando.Fase.LONGE:  # já à vista também cochila: não sai de casa correndo
			if not b.membros.is_empty() and distancia() < float(Dados.tabela("mundo")["conquista"]["bando"]["monta_a"]) \
					and luta.camponeses.size() + b.restam() <= int(luta.regras["limites"]["inimigos_vivos"]):
				b.montar()
		else:
			b.passo(delta, sem_luta)


func _esperar(_delta: float) -> void:
	if parados == null and chamados.is_empty():
		_por_vigias()
	if distancia() <= raio and parados and parados.fase == Bando.Fase.DORMINDO:
		comecar()


func _por_vigias() -> void:
	acordou = false
	ruido = 0.0
	var v: Dictionary = regra()["vigias"]
	var f := mundo.conquistas()
	var fogo := Planta.para_fora(local, Vector2(0.3, 0.6))
	parados = Bando.novo(luta, id + "_vigias", local["c"], f)
	parados.acorda_a = float(regra()["acorda_a_m"])
	var pontos: Array[Vector2] = local["pontos"]["vigia"]
	var tipos := Bando.compor(luta.sorte, luta.sorte.randi_range(int(v["parados"][0]), int(v["parados"][1])), f, false, [], luta.quer_especiais())
	for i in tipos.size():
		parados.por(tipos[i], pontos[i % pontos.size()])
		parados.membros[-1]["olha"] = fogo
	parados.acordou.connect(_acordar.unbind(1))
	ronda = null
	if int(v["ronda"]) > 0:
		ronda = Bando.novo(luta, id + "_ronda", local["c"], f)
		ronda.acorda_a = parados.acorda_a
		ronda.rota = PackedVector2Array(local["pontos"]["ronda"] as Array[Vector2])
		ronda.por("ajudante", ronda.rota[0])
		ronda.acordou.connect(_acordar.unbind(1))


func _acordar() -> void:
	if acordou:
		return
	acordou = true
	ruido = float(regra()["ruido_maximo"])
	for b: Bando in [parados, ronda]:
		if b and b.fase == Bando.Fase.DORMINDO:
			b.perceber()
	Eventos.no_lugar.emit("acordou", centro)


func _andar(delta: float, _sem_luta: float) -> void:
	if acordou:
		return
	var r := regra()
	var antes := ruido
	if distancia() <= raio:
		if not devagar():
			ruido += float(r["ruido_por_s"]["andar_depressa"]) * delta
		for l: Lacaio in luta.lacaios:
			if l.pronto and l.position.distance_to(centro) < raio - 0.6:
				ruido += float(r["ruido_por_s"]["lacaio_dentro"]) * delta
	if visto():
		ruido += float(r["visao"]["ruido_por_s"]) * delta
	if ruido == antes:
		ruido = maxf(ruido - float(r["ruido_cai_por_s"]) * delta, 0.0)
	Eventos.andamento.emit(luta.heroi_perto(centro).position + Vector3(0, 2.3, 0), ruido / float(r["ruido_maximo"]), ERRADO if ruido > 0.6 * float(r["ruido_maximo"]) else CONVITE)
	if ruido >= float(r["ruido_maximo"]):
		_acordar()


## Quem faz a ronda, de pé e ainda sem ter percebido nada.
func olho() -> Campones:
	return ronda.voz if ronda and ronda.fase == Bando.Fase.DORMINDO and is_instance_valid(ronda.voz) else null


## O que o chão mostra é o que ele vê, sem desconto de tenda no meio.
func visto() -> bool:
	var q := olho()
	if q == null:
		return false
	var v: Dictionary = regra()["visao"]
	return q.distancia(luta.heroi_perto(centro)) <= float(v["alcance"]) and q.no_cone(luta.heroi_perto(centro), cos(deg_to_rad(float(v["graus"]) / 2.0)))


func zerar(segundos: float = -1.0, como := "saiu") -> void:
	# saiu sem acordar ninguém: pode voltar já
	super(segundos if segundos >= 0.0 or acordou else 0.0, como)


func _limpar() -> void:
	ruido = 0.0
	if estado == Estado.ANDANDO and acordou:  # os que lutam seguem lutando; os próximos vigias são outros
		for b: Bando in [parados, ronda]:
			if b and b.fase == Bando.Fase.ACORDADO:
				chamados.append(b)
		parados = null
		ronda = null


func acabar() -> void:
	super()
	acordou = false


## Até alguém acordar, os lacaios esperam fora; se ele corre lá dentro, vão atrás.
func cerca() -> Dictionary:
	var vale: bool = estado in [Estado.LIVRE, Estado.ANDANDO] and not acordou and perto() and regra()["lacaio_espera_na_borda_se_devagar"] and (distancia() > raio or devagar())
	return {"c": centro, "raio": raio, "entrada": entrada} if vale else {}


func frase() -> String:
	match estado:
		Estado.LIVRE:
			return "Entre devagar e abra o baú"
		Estado.FECHADA:
			return "Eles voltam a dormir em %s" % relogio()
		Estado.ANDANDO:
			if acordou:
				return "Acordaram! O baú ainda está lá"
			return "Devagar até o baú. Fuja do olhar da ronda" if ruido < 40.0 else "Barulho demais: ande devagar"
	return ""


func marcas() -> Array[Dictionary]:
	return convite("bau") if estado in [Estado.LIVRE, Estado.ANDANDO] else ([] as Array[Dictionary])
