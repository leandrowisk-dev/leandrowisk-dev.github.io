class_name AtividadeMoinho
extends Atividade
## Moinho: os lacaios abrem a comporta, a mó gira, e ele bate quando a marca passa na frente dele. Três seguidas, cada
## volta mais ligeira.

var comporta := 0.0
var seguidas := 0
var erros := 0
## Parte da volta (0 = a marca está na frente dele).
var volta := 0.0
var _antes := -1.0
var _certo_s := 0.0
var _errado_s := 0.0


func _init(da_luta: Luta, o_mundo: EstadoDoMundo, o_local: Dictionary) -> void:
	super(da_luta, o_mundo, o_local)
	_limpar()


func girando() -> bool:
	return andando() and comporta <= 0.0


func tranqueira(de: Vector3, ate: float) -> Dictionary:
	var c := ponto("comporta")
	if estado not in [Estado.LIVRE, Estado.ANDANDO] or comporta <= 0.0 or de.distance_to(c) > ate or distancia() > raio:
		return {}
	return {"id": id, "c": local["pontos"]["comporta"][0], "larg": 1.4, "giro": local["giro"]}


func ferir(qual: String, quanto: int) -> void:
	if qual != id or comporta <= 0.0 or estado not in [Estado.LIVRE, Estado.ANDANDO]:
		return
	if estado == Estado.LIVRE:
		comecar()
	comporta = maxf(comporta - quanto, 0.0)
	Eventos.tranqueira_ferida.emit(id, ponto("comporta"), comporta / float(regra()["comporta_vida"]))
	if comporta <= 0.0:
		volta = 0.4
		Eventos.no_lugar.emit("comporta", ponto("comporta"))


func _andar(delta: float, sem_luta: float) -> void:
	_certo_s -= delta
	_errado_s -= delta
	var a := luta.heroi_perto(centro).ator
	var bateu := a.acao == "attack" and (_antes < 0.0 or a.tempo < _antes)
	_antes = a.tempo if a.acao == "attack" else -1.0
	if comporta > 0.0:
		return
	var dura := float(regra()["voltas_s"][seguidas])
	var antes := volta
	volta = fposmod(volta + delta / dura, 1.0)
	if volta < antes:
		Eventos.no_lugar.emit("marca_passa", ponto("usar"))
	# com gente em cima dele, golpe é golpe
	if not bateu or sem_luta < 1.0 or ponto_perto("usar", float(_uso["alcance"]) + 0.5) < 0:
		return
	if minf(volta, 1.0 - volta) * dura <= float(regra()["folga_s"]):
		seguidas += 1
		_certo_s = 0.4
		Eventos.no_lugar.emit("compasso_certo", ponto("usar"))
		if seguidas == (regra()["voltas_s"] as Array).size():
			acabar()
	else:
		seguidas = 0
		erros += 1
		_errado_s = 0.4
		Eventos.no_lugar.emit("compasso_errado", ponto("usar"))
		if erros >= int(regra()["erros_maximo"]):
			erros = 0
			var e: Dictionary = regra()["erro"]
			chamar(int(e["inimigos"]), float(e["vem_de_m"]), false, e["so_tipos"])


func _limpar() -> void:
	comporta = float(local["regra"]["comporta_vida"])
	seguidas = 0
	erros = 0
	_antes = -1.0


func frase() -> String:
	match estado:
		Estado.LIVRE:
			return "Leve os lacaios até a comporta" if not luta.lacaios.is_empty() else "Só os lacaios abrem a comporta"
		Estado.FECHADA:
			return "A água volta em %s" % relogio()
		Estado.ANDANDO:
			if comporta > 0.0:
				return "Os lacaios abrem a comporta"
			return "Junto à mó, bata quando a marca chegar: %d de %d" % [seguidas, (regra()["voltas_s"] as Array).size()]
	return ""


func marcas() -> Array[Dictionary]:
	if estado == Estado.LIVRE or andando() and comporta > 0.0:
		return [{"c": ponto("comporta"), "raio": 1.1, "cor": CONVITE, "alto": 7.0 if estado == Estado.LIVRE else 2.4}]
	if not andando():
		return []
	return [{"c": ponto("usar"), "raio": 1.0, "cor": CERTO if _certo_s > 0.0 else (ERRADO if _errado_s > 0.0 else CONVITE), "alto": 1.0}]
