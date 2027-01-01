class_name AtividadePedreira
extends Atividade
## Pedreira: a pedra cai onde ele estava no aviso. Parar ao pé de um veio e sair faz a pedra quebrá-lo. Fere todos.

## Quantas pedras cada veio ainda aguenta.
var restam: Array[int] = []
## A pedra que vem: {c, t}. Vazio = nenhuma.
var pedra: Dictionary = {}
var _falta := 0.0
var _vieram := false


func _init(da_luta: Luta, o_mundo: EstadoDoMundo, o_local: Dictionary) -> void:
	super(da_luta, o_mundo, o_local)
	_limpar()


func _esperar(_delta: float) -> void:
	if distancia() <= float(regra()["comeca_a_m"]):
		_falta = 1.5
		comecar()


func _andar(delta: float, _sem_luta: float) -> void:
	if not pedra.is_empty():
		pedra["t"] = float(pedra["t"]) + delta
		if float(pedra["t"]) >= float(regra()["aviso_s"]):
			_cair()
		return
	if distancia() > float(regra()["comeca_a_m"]):
		return
	_falta -= delta
	if _falta <= 0.0:
		_falta = float(regra()["pedra_a_cada_s"]) - float(regra()["aviso_s"])
		pedra = {"c": luta.heroi_perto(centro).position, "t": 0.0}
		luta.perigo = {"c": pedra["c"], "raio": float(regra()["raio_da_pedra"])}
		Eventos.no_lugar.emit("pedra_avisa", pedra["c"])


func _cair() -> void:
	var onde: Vector3 = pedra["c"]
	pedra = {}
	luta.perigo = {}
	var ate := float(regra()["raio_da_pedra"])
	Eventos.no_lugar.emit("pedra_cai", onde)
	var forte := 1.0 + float(Dados.tabela("mundo")["dificuldade"]["dano_por_forca"]) * mundo.conquistas()
	for c: Campones in luta.camponeses.duplicate():
		if c.vivo() and c.position.distance_to(onde) <= ate:
			c.apanhar(roundi(float(regra()["dano_em_inimigo"]) * forte), null)
	for l: Lacaio in luta.lacaios.duplicate():
		if l.pronto and l.position.distance_to(onde) <= ate:
			l.apanhar(roundi(float(regra()["dano_em_lacaio"])), null)
	var f := luta.heroi_perto(centro) as Frade
	if f.vivo() and f.position.distance_to(onde) <= ate:
		f.ultimo_agressor = "a pedra"
		f.apanhar(roundi(float(regra()["dano"]) * forte), null)
	for i in restam.size():
		if restam[i] > 0 and ponto("veio", i).distance_to(onde) <= float(regra()["veio_a_m"]):
			restam[i] -= 1
			Eventos.no_lugar.emit("veio_racha" if restam[i] > 0 else "veio_quebra", ponto("veio", i) + Vector3(0, 1.0, 0))
			if restam[i] == 0 and not _vieram and not regra().get("guarda_desligada", false):
				_vieram = true
				var g: Dictionary = regra()["guarda"]
				chamar(luta.sorte.randi_range(int(g["grupo"][0]), int(g["grupo"][1])), float(g["vem_de_m"]))
			break
	if restam.count(0) == restam.size() and f.vivo():
		acabar()


func _limpar() -> void:
	restam.clear()
	for i in int(local["regra"]["veios"]):
		restam.append(int(local["regra"]["pedras_por_veio"]))
	pedra = {}
	luta.perigo = {}
	_vieram = false


func frase() -> String:
	match estado:
		Estado.LIVRE:
			return "Leve as pedras até os veios escuros"
		Estado.FECHADA:
			return "A pedreira assenta: %s" % relogio()
		Estado.ANDANDO:
			return "Pare junto ao veio e saia. Veios: %d de %d" % [restam.count(0), restam.size()]
	return ""


func marcas() -> Array[Dictionary]:
	var saida: Array[Dictionary] = []
	if estado not in [Estado.LIVRE, Estado.ANDANDO]:
		return saida
	for i in restam.size():
		if restam[i] > 0:
			saida.append({"c": ponto("veio", i), "raio": 1.7, "cor": CONVITE if restam[i] > 1 else Color(1.0, 0.93, 0.72), "alto": 7.0 if estado == Estado.LIVRE else 3.0})
	return saida
