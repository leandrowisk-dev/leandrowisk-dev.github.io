class_name AtividadeErmida
extends Atividade
## Ermida: ele entra sozinho, a vida foge, e as cinco velas têm de ficar apagadas ao mesmo tempo. Cada uma reacende
## 12 s depois de apagada. Um homem guarda a porta.

## Quanto falta para cada vela reacender (0 = acesa).
var apagadas: Array[float] = []
var guarda: Bando
var _frio_s := 0.0


func _init(da_luta: Luta, o_mundo: EstadoDoMundo, o_local: Dictionary) -> void:
	super(da_luta, o_mundo, o_local)
	apagadas.resize((local["pontos"]["vela"] as Array).size())
	apagadas.fill(0.0)


func bandos() -> Array[Bando]:
	return chamados + ([guarda] as Array[Bando] if guarda else [] as Array[Bando])


func largar() -> void:
	super()
	if guarda and guarda.fase != Bando.Fase.VENCIDO:
		guarda = null


func _vela() -> int:
	var i := ponto_perto("vela", float(regra()["alcance"]) + 0.3)
	return i if i >= 0 and apagadas[i] <= 0.0 else -1


func rotulo() -> String:
	return "Apagar" if estado in [Estado.LIVRE, Estado.ANDANDO] and _vela() >= 0 else ""


func gesto() -> Dictionary:
	var c := float(luta.heroi_perto(centro).ator.ficha["impactos"]["cast"])
	return {"anim": "cast", "ritmo": c / float(regra()["apagar_s"]), "efeito": c}


func valer() -> void:
	var i := _vela()
	if i < 0:
		return
	if estado == Estado.LIVRE:
		comecar()
	apagadas[i] = float(regra()["reacende_s"])
	Eventos.no_lugar.emit("vela_apaga", ponto("vela", i) + Vector3(0, 1.0, 0))
	if guarda and guarda.fase == Bando.Fase.DORMINDO:
		guarda.perceber()
	if acesas() == 0:
		acabar()


func acesas() -> int:
	return apagadas.count(0.0)


func passo(delta: float, sem_luta: float) -> void:
	super(delta, sem_luta)
	if guarda:
		guarda.passo(delta, sem_luta)
	elif estado != Estado.FEITA and distancia() < raio + 14.0 and distancia() > raio:
		_por_guarda()
	if estado in [Estado.LIVRE, Estado.ANDANDO] and distancia() <= raio:
		_esfriar(delta)


## A vida foge, mas isso nunca o mata: para em 1.
func _esfriar(delta: float) -> void:
	_frio_s += delta * -float(regra()["vida_por_s"])
	if _frio_s >= 1.0:
		_frio_s -= 1.0
		if luta.heroi_perto(centro).vida > int(regra()["vida_minima"]):
			(luta.heroi_perto(centro) as Frade).mudar_vida(-1)


func _por_guarda() -> void:
	var g: Dictionary = regra()["guarda"]
	var onde := Planta.para_fora(local, Vector2(0, -1.7))
	guarda = Bando.novo(luta, id + "_guarda", onde, mundo.conquistas())
	guarda.acorda_a = float(g["acorda_a_m"])
	for i in luta.sorte.randi_range(int(g["grupo"][0]), int(g["grupo"][1])):
		guarda.por(g["tipos"][i % (g["tipos"] as Array).size()], onde)
		guarda.membros[-1]["olha"] = Planta.para_fora(local, Vector2(0, 6))


func _andar(delta: float, _sem_luta: float) -> void:
	for i in apagadas.size():
		if apagadas[i] > 0.0:
			apagadas[i] = maxf(apagadas[i] - delta, 0.0)
			if apagadas[i] == 0.0:
				Eventos.no_lugar.emit("vela_acende", ponto("vela", i) + Vector3(0, 1.0, 0))
	if acesas() == apagadas.size():
		zerar(0.0, "errou")


func acabar() -> void:
	super()
	apagadas.fill(INF)


func _limpar() -> void:
	apagadas.fill(0.0)


## O exército fica do lado de fora do adro.
func cerca() -> Dictionary:
	return {} if regra()["lacaio_entra"] or estado == Estado.FEITA or not perto() else {"c": centro, "raio": raio, "entrada": entrada}


func frase() -> String:
	match estado:
		Estado.LIVRE:
			return "Apague as %d velas" % apagadas.size()
		Estado.FECHADA:
			return "As velas pegam: %s" % relogio()
		Estado.ANDANDO:
			var menor := INF
			for s in apagadas:
				if s > 0.0:
					menor = minf(menor, s)
			return "Velas acesas: %d. Uma volta em %d s" % [acesas(), ceili(menor)]
	return ""


func marcas() -> Array[Dictionary]:
	var saida: Array[Dictionary] = []
	if estado not in [Estado.LIVRE, Estado.ANDANDO]:
		return saida
	for i in apagadas.size():
		if apagadas[i] <= 0.0:
			saida.append({"c": ponto("vela", i), "raio": 0.75, "cor": CONVITE, "alto": 7.0 if estado == Estado.LIVRE and i == 2 else 1.6})
		else:
			saida.append({"c": ponto("vela", i), "raio": 0.75, "cor": Color(CERTO, 0.25 + 0.55 * ceilf(apagadas[i]) / float(regra()["reacende_s"])), "alto": 0.0})
	return saida


## Quais ainda têm chama (para o desenho).
func chamas() -> Array[int]:
	var saida: Array[int] = []
	for i in apagadas.size():
		if apagadas[i] <= 0.0 and estado != Estado.FEITA:
			saida.append(i)
	return saida
