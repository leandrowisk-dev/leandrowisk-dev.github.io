class_name AtividadeAnta
extends Atividade
## Anta: com peso nas três lajes a pedra da entrada desce. A que ele pisa fica em baixo `pisada_s`: sozinho, pisa-as todas a tempo.
## Um ajudante parado numa delas segura-a enquanto lá estiver. Sem peso bastante, a pedra sobe em 3 s.
## Por dentro ela sempre abre: com ele no corredor ou lá no fundo, a pedra não sobe.

## Laje -> quem está nela.
var postos: Dictionary = {}
## Laje -> quantos segundos fica ainda em baixo, das que ele pisou.
var pisadas: Dictionary = {}
var aberta := false
## Lacaios a caminho de fora do corredor.
var _saindo: Array = []
var _segura := 0.0
var _solta := 0.0
var _vieram := false


func porta() -> String:
	return id + "_porta"


func rotulo() -> String:
	if estado in [Estado.FEITA, Estado.FECHADA]:
		return ""
	if aberta:
		return "Pegar" if ponto_perto("dentro", 1.5) >= 0 else ""
	var i := ponto_perto("laje")
	var na_boca := ponto_perto("usar") >= 0
	if i >= 0 and not postos.has(i) and _livre_para(i) != null and (not na_boca or _ate_ele(ponto("laje", i)) < _ate_ele(ponto("usar"))):
		return "Deixar"
	return "Abrir" if na_boca else ""


func _ate_ele(p: Vector3) -> float:
	return luta.heroi_perto(centro).position.distance_to(p)


func gesto() -> Dictionary:
	if rotulo() != "Pegar":
		return {}
	var c: Dictionary = luta.heroi_perto(centro).ator.ficha["impactos"]
	return {"anim": "cast", "ritmo": float(c["cast"]) / float(regra()["pegar_s"]), "efeito": float(c["cast"])}


func valer() -> void:
	match rotulo():
		"Pegar":
			acabar()
		"Deixar":
			_deixar(ponto_perto("laje"))
		"Abrir":
			_recusar(faltam())


func faltam() -> int:
	return maxi(int(regra()["minimo_de_lajes"]) - em_baixo().size(), 0)


## As lajes que têm peso agora.
func em_baixo() -> Array:
	return range((local["pontos"]["laje"] as Array).size()).filter(func(i: int) -> bool: return postos.has(i) or pisadas.has(i))


func _recusar(quantos: int) -> void:
	Eventos.recusou.emit("pedra")
	Eventos.aviso.emit("A pedra não se mexe: %s" % _quantos(quantos), 3.0)


static func _quantos(n: int) -> String:
	return "falta peso em %d %s" % [n, "laje" if n == 1 else "lajes"]


## O ajudante livre mais perto desta laje, ou `null`.
func _livre_para(i: int) -> Lacaio:
	var onde := ponto("laje", i)
	var melhor: Lacaio = null
	for l: Lacaio in luta.lacaios:
		if l.pronto and l.posto == Vector3.INF and l.dura == INF and (melhor == null or l.position.distance_to(onde) < melhor.position.distance_to(onde)):
			melhor = l
	return melhor


func _deixar(i: int) -> void:
	var onde := ponto("laje", i)
	var melhor := _livre_para(i)
	if melhor == null:
		return
	if estado == Estado.LIVRE:
		comecar()
	melhor.posto = onde
	postos[i] = melhor
	Eventos.no_lugar.emit("laje", onde)


func _esperar(_delta: float) -> void:
	_pisar()


## A laje debaixo dos pés dele desce, e fica em baixo um bom bocado.
func _pisar() -> void:
	var i := ponto_perto("laje", float(regra()["pisada_a_m"]))
	if i < 0:
		return
	if estado == Estado.LIVRE:
		comecar()
	if not pisadas.has(i) and not postos.has(i):
		Eventos.no_lugar.emit("laje", ponto("laje", i))
	pisadas[i] = float(regra()["pisada_s"])


func _andar(delta: float, _sem_luta: float) -> void:
	for i: int in pisadas.keys():
		pisadas[i] = float(pisadas[i]) - delta
		if float(pisadas[i]) <= 0.0:
			pisadas.erase(i)
			if not postos.has(i):
				Eventos.no_lugar.emit("laje_solta", ponto("laje", i))
	_pisar()
	for i: int in postos.keys():
		if not is_instance_valid(postos[i]) or not (postos[i] as Lacaio).vivo():
			postos.erase(i)
			Eventos.no_lugar.emit("laje_solta", ponto("laje", i))
	for b in chamados:
		for c in b.vivos:
			c.prefere = em_postos()
	var pesam := em_baixo().filter(func(i: int) -> bool: return pisadas.has(i) or (postos[i] as Lacaio).position.distance_to((postos[i] as Lacaio).posto) < 0.8).size()
	if pesam >= int(regra()["minimo_de_lajes"]):
		_solta = 0.0
		for l: Variant in _saindo.duplicate():
			_soltar_quem_saiu(l)
		_segura += delta
		if not aberta:
			Eventos.andamento.emit(_boca() + Vector3(0, 2.4, 0), _segura / float(regra()["abre_s"]), CERTO)
		if _segura >= float(regra()["abre_s"]) and not aberta:
			abrir()
	else:
		_segura = 0.0
		if aberta and not _la_dentro():
			_solta += delta
			var fecha := float(regra()["fecha_apos_soltar_s"])
			if _solta >= fecha:
				_chamar_para_fora()
				if _saindo.is_empty() or _solta >= fecha * 2.0:
					_esvaziar()
					_fechar()


func em_postos() -> Array[Lutador]:
	var saida: Array[Lutador] = []
	for l: Lacaio in postos.values():
		if is_instance_valid(l) and l.vivo():
			saida.append(l)
	return saida


func _boca() -> Vector3:
	return Regiao.em3(local["passagens"][0]["c"])


## No corredor ou debaixo da pedra grande.
func _la_dentro() -> bool:
	return luta.heroi_perto(centro).position.distance_to(ponto("dentro")) < 3.4


## Dentro do corredor ou da câmara, atrás de onde a pedra assenta?
func no_corredor(onde: Vector3) -> bool:
	var d := Vector2(onde.x, onde.z) - (local["c"] as Vector2)
	var g: float = local["giro"]
	var p := Vector2(d.x * cos(g) - d.y * sin(g), d.x * sin(g) + d.y * cos(g))
	return p.length() < 1.9 or absf(p.x) < 1.0 and p.y > 0.0 and p.y < 3.7


## Antes de a pedra assentar, os lacaios que estão no corredor saem andando.
func _chamar_para_fora() -> void:
	for l: Lacaio in luta.lacaios:
		if l not in _saindo and l.posto == Vector3.INF and no_corredor(l.position):
			_saindo.append(l)
			l.posto = ponto("usar") + (ponto("usar") - ponto("dentro")).normalized() * 1.2
	for l: Variant in _saindo.duplicate():
		if not is_instance_valid(l) or not (l as Lacaio).vivo() or not no_corredor((l as Lacaio).position):
			_soltar_quem_saiu(l)


func _soltar_quem_saiu(l: Variant) -> void:
	_saindo.erase(l)
	if is_instance_valid(l):
		(l as Lacaio).posto = Vector3.INF


## Quem ainda ficou (não achou passagem, ou o Venâncio já vai longe) é posto para fora.
func _esvaziar() -> void:
	for l: Variant in _saindo.duplicate():
		_soltar_quem_saiu(l)
	for l: Lutador in luta.lacaios + luta.camponeses:
		if no_corredor(l.position):
			l.position = ponto("usar") + Vector3(luta.sorte.randf_range(-0.6, 0.6), 0, luta.sorte.randf_range(-0.4, 0.4))


func abrir() -> void:
	aberta = true
	for i: int in pisadas:  # tempo de chegar à entrada
		pisadas[i] = float(regra()["pisada_s"])
	luta.terreno.abrir(porta())
	Eventos.no_lugar.emit("porta_abre", _boca())
	if not _vieram:
		_vieram = true
		var g: Dictionary = regra()["guarda"]
		chamar(luta.sorte.randi_range(int(g["grupo"][0]), int(g["grupo"][1])), float(g["vem_de_m"]), false, g["so_tipos"])


func _fechar() -> void:
	aberta = false
	luta.terreno.fechar(porta())
	Eventos.no_lugar.emit("porta_fecha", _boca())


func acabar() -> void:
	super()
	aberta = true
	luta.terreno.abrir(porta())


func _limpar() -> void:
	for l: Variant in postos.values():
		if is_instance_valid(l):
			(l as Lacaio).posto = Vector3.INF
	postos.clear()
	pisadas.clear()
	_segura = 0.0
	_solta = 0.0
	_vieram = false
	if aberta and not _la_dentro():
		_esvaziar()
		_fechar()


func frase() -> String:
	match estado:
		Estado.LIVRE:
			return "Ponha peso nas lajes: 0 de %d" % int(regra()["minimo_de_lajes"])
		Estado.FECHADA:
			return "A pedra assenta: %s" % relogio()
		Estado.ANDANDO:
			if aberta:
				return "Aberta. Entre e pegue" if _solta <= 0.0 else "Fecha em %d s: falta peso" % maxi(ceili(float(regra()["fecha_apos_soltar_s"]) - _solta), 1)
			var sobe := INF
			for i: int in pisadas:
				if not postos.has(i):
					sobe = minf(sobe, float(pisadas[i]))
			return "Lajes com peso: %d de %d%s" % [em_baixo().size(), int(regra()["minimo_de_lajes"]), "" if sobe == INF else ". Sobe em %d s" % ceili(sobe)]
	return ""


func marcas() -> Array[Dictionary]:
	var saida: Array[Dictionary] = []
	if estado not in [Estado.LIVRE, Estado.ANDANDO]:
		return saida
	for i in (local["pontos"]["laje"] as Array).size():
		var cheia := postos.has(i) or pisadas.has(i)
		if cheia or faltam() > 0:
			saida.append({"c": ponto("laje", i), "raio": 1.0, "cor": CERTO if cheia else CONVITE, "alto": 1.4 if cheia else (7.0 if estado == Estado.LIVRE and i == 1 else 2.4)})
	if aberta:
		saida.append({"c": ponto("usar"), "raio": 0.9, "cor": CERTO, "alto": 4.0})
	return saida
