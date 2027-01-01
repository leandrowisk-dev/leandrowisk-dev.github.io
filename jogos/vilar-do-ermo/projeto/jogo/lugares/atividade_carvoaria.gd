class_name AtividadeCarvoaria
extends Atividade
## Carvoaria: junto do forno cresce um escudo, e a fumaça chama gente. Sair do pé do forno acaba tudo.

## Segundos já ganhos junto do forno.
var tempo := 0.0
var ganho := 0
var _onda := 0
var _fora_s := 0.0
var _sobra := 0.0


func rotulo() -> String:
	return "Aquecer" if estado == Estado.LIVRE and _junto() else ""


func valer() -> void:
	if estado != Estado.LIVRE:
		return
	tempo = 0.0
	ganho = 0
	_onda = 0
	_fora_s = 0.0
	_sobra = 0.0
	comecar()


func _junto() -> bool:
	return ponto_perto("forno", float(regra()["alcance"])) >= 0


func _andar(delta: float, _sem_luta: float) -> void:
	if not _junto():
		_fora_s += delta
		if _fora_s >= float(regra()["folga_fora_s"]):
			_sair()
		return
	_fora_s = 0.0
	tempo += delta
	_sobra += float(regra()["escudo_por_s"]) * delta
	if _sobra >= 1.0:
		_sobra -= 1.0
		ganho += 1
		(luta.heroi_perto(centro) as Frade).ganhar_escudo(1.0, float(regra()["escudo_maximo"]), float(regra()["escudo_dura_s"]))
	var ondas: Array = regra()["ondas"]
	if _onda < ondas.size() and tempo >= float(ondas[_onda]["aos_s"]):
		if not regra().get("ondas_desligadas", false):
			chamar(int(ondas[_onda]["inimigos"]), float(regra()["vem_de_m"]), ondas[_onda].get("capataz", false))
		_onda += 1
	Eventos.andamento.emit(ponto("usar") + Vector3(0, 2.6, 0), tempo / float(regra()["dura_total_s"]), Color(1.0, 0.55, 0.2))
	if tempo >= float(regra()["dura_total_s"]):
		acabar()


## Foi embora antes de esgotar: leva o escudo que juntou e o forno descansa.
func _sair() -> void:
	if tempo < 1.0:
		zerar(0.0)
	else:
		zerar(float(regra()["repete_s"]))


func frase() -> String:
	match estado:
		Estado.LIVRE:
			return "Chegue ao forno e aqueça-se"
		Estado.FECHADA:
			return "O forno se refaz em %s" % relogio()
		Estado.ANDANDO:
			var ondas: Array = regra()["ondas"]
			if _onda < ondas.size() and not regra().get("ondas_desligadas", false):
				return "Fique junto ao forno. Vem gente em %d s" % maxi(ceili(float(ondas[_onda]["aos_s"]) - tempo), 1)
			return "Fique junto ao forno: faltam %d s" % ceili(float(regra()["dura_total_s"]) - tempo)
	return ""


func marcas() -> Array[Dictionary]:
	if andando():
		var saida: Array[Dictionary] = []
		for p: Vector2 in local["pontos"]["forno"]:
			saida.append({"c": Regiao.em3(p), "raio": float(regra()["alcance"]) * 0.6, "cor": Color(1.0, 0.84, 0.52, 0.45), "alto": 0.0})
		return saida
	return super()
