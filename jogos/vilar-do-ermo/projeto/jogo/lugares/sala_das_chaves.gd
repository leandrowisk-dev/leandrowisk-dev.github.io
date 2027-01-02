class_name SalaDasChaves
extends SalaDaMasmorra
## Apanhar. Três chaves, uma de cada vez: quem a leva entra com o seu grupo e corre em roda entre pontos, sempre para o vizinho mais
## longe dele, com um descanso em cada um. Ao fim de um tempo cansa-se, para nunca ficar preso no jogo do gato. Caindo, a chave conta logo.

var apanhadas := 0
var corredora: Campones
## Há quantos segundos corre, e quanto durou cada uma (para medir).
var corre_ha := 0.0
var duraram: Array[float] = []
var destino := Vector3.ZERO
var _bando: Bando
var _para := -1
var _descansa := 0.0
var _perto := INF
var _sem_avancar := 0.0
var _pontos: Array[Vector3] = []


func preparar() -> void:
	super()
	for q: Array in _r()["pontos"]:
		_pontos.append(Regiao.em3(m.galeria.na_sala(n, q[0], q[1])))


func _r() -> Dictionary:
	return regra["chaves"]


func comecar() -> void:
	_vem_a_chave()


func _vem_a_chave() -> void:
	corre_ha = 0.0
	_para = -1
	_bando = novo_bando("chave%d" % apanhadas, Vector2(planta["centro"].x, planta["centro"].z))
	_bando.por(_r()["quem"], Vector2(planta["centro"].x, planta["centro"].z))
	grupos.append(_bando)
	_bando.despertar(true)
	_entra_a_vaga(_r()["com"][apanhadas])


func passo(delta: float, sem_luta: float) -> void:
	super(delta, sem_luta)
	if m.fase != Masmorra.Fase.SALA or apanhadas >= int(_r()["quantas"]):
		return
	if _bando == null:
		if fila.is_empty() and restam() <= int(m.regra()["vaga_com"]):
			_vem_a_chave()
		return
	if _bando.fase == Bando.Fase.VENCIDO:
		_apanhou()
		return
	if corredora == null:
		if _bando.vivos.is_empty():
			return
		corredora = _bando.vivos[0]
		corredora.vida_maxima = roundi(float(_r()["vida"]) * float(luta.medida().get("vida_deles", 1.0)))
		corredora.vida = corredora.vida_maxima
		_ir(_mais_perto_dela())
		Eventos.no_lugar.emit("chave_vem", corredora.position)
	_conduzir(delta)


func _apanhou() -> void:
	apanhadas += 1
	duraram.append(corre_ha)
	corredora = null
	_bando = null
	fila.append(_r()["seguem"][apanhadas - 1])
	Eventos.no_lugar.emit("chave_cai", destino)


func _conduzir(delta: float) -> void:
	if not is_instance_valid(corredora) or not corredora.vivo():
		return
	corre_ha += delta
	destino = corredora.position if _descansa > 0.0 else _pontos[_para]
	if corredora.estado == Campones.Estado.TROPECA or corredora.estados.parado():
		return
	if _descansa > 0.0:
		_descansa -= delta
		if _descansa <= 0.0:
			_ir(_vizinho_mais_longe())
		return
	var d := corredora.position.distance_to(_pontos[_para])
	if d < 0.5:
		_descansa = float(_r()["cansada_descansa_s" if _cansada() else "descansa_s"])
		_correr(corredora.position)
		return
	if d < _perto - 0.3:
		_perto = d
		_sem_avancar = 0.0
	_sem_avancar += delta
	if _sem_avancar > 3.0:
		_ir((_para + 1) % _pontos.size())
	elif not corredora.correndo() or not is_equal_approx(corredora.velocidade, _velocidade()):  # levantou-se, ou cansou-se agora
		_correr(_pontos[_para])


func _ir(para: int) -> void:
	_para = para
	_perto = INF
	_sem_avancar = 0.0
	_correr(_pontos[para])


## Correr põe a vida em 1, que é a regra da mensageira: a desta fica com a que tinha.
func _correr(ate: Vector3) -> void:
	var tinha := corredora.vida
	corredora.correr_ate(ate, _velocidade())
	corredora.vida = tinha


func _velocidade() -> float:
	return float(_r()["velocidade"]) * (float(_r()["cansada_vezes"]) if _cansada() else 1.0)


func _cansada() -> bool:
	return corre_ha >= float(_r()["cansa_a_s"])


func _mais_perto_dela() -> int:
	return range(_pontos.size()).reduce(func(a: int, b: int) -> int: return b if _pontos[b].distance_to(corredora.position) < _pontos[a].distance_to(corredora.position) else a)


func _vizinho_mais_longe() -> int:
	var de := luta.heroi_perto(corredora.position).position
	var antes := posmod(_para - 1, _pontos.size())
	var depois := (_para + 1) % _pontos.size()
	return antes if _pontos[antes].distance_to(de) > _pontos[depois].distance_to(de) else depois


## Quem corre não vem ter com ele: não conta para os últimos nem para as vagas.
func restam() -> int:
	return super() - (_bando.restam() if _bando else 0)


func feita() -> bool:
	return apanhadas >= int(_r()["quantas"]) and super()


func frase() -> String:
	if apanhadas >= int(_r()["quantas"]):
		return "Acabe com os que ficaram: %d" % (restam() + por_vir())
	return "%s: %d de %d" % [regra["diz"] if _bando else "Já vem outra chave", apanhadas, int(_r()["quantas"])]


func alvo() -> Vector3:
	return corredora.position if is_instance_valid(corredora) and corredora.vivo() else super()


func coisas() -> Array[Dictionary]:
	var saida := super()
	var ha := is_instance_valid(corredora) and corredora.vivo()
	saida.append({"que": "chave", "c": corredora.position if ha else Vector3.ZERO, "giro": 0.0, "ha": ha})
	return saida


func largar() -> void:
	super()
	corredora = null
	_bando = null
