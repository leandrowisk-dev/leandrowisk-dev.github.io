class_name DefesaDoCasal
extends Defesa
## "O ferro da eira": quando o primeiro grupo acorda, uma vizinha corre para bater no ferro e chamar os outros.

var ferro := Vector3.INF
## Quem está correndo ou batendo agora.
var mensageira: Campones
var tocou := false
var _r: Dictionary = Dados.tabela("defesas")["casal"]
var _m: Dictionary = Dados.tabela("defesas")["casal"]["mensageira"]
var _correu := false
## Quantas já saíram correndo nesta tentativa.
var _corridas := 0
var _de: Bando
var _espera := 0.0
var _correndo_ha := 0.0
var _parada := 0.0
var _falta := INF
var _carro_vida := INF


func compor(os_quarteiroes: Array, conquistas: int, _forca: int, _sorte: RandomNumberGenerator, _novo: Callable) -> void:
	super(os_quarteiroes, conquistas, _forca, _sorte, _novo)
	_esquecer()
	ferro = Regiao.em3(planta.defesa["ferro"])
	var eira: Bando = null
	for b: Bando in quarteiroes[0]:
		if eira == null or b.posto.distance_to(ferro) < eira.posto.distance_to(ferro):
			eira = b
	for tipo: String in por_n(_r["eira_por_n"], n):
		eira.por(tipo, Vector2(eira.posto.x + 0.8 * eira.membros.size() - 2.4, eira.posto.z + 0.9))
	_trazer_especiais(0, func(b: Bando) -> bool: return b != eira)
	if n >= int(_r["carro_no_nascente"]["desde_n"]) and _carro_vida > 0.0:
		_fechar_carro(planta.carros[0], minf(_carro_vida, float(planta.carros[0]["vida"])))


func _esquecer() -> void:
	_correu = false
	_corridas = 0
	_de = null
	mensageira = null
	tocou = false


func repovoar() -> void:
	_esquecer()


func acordou(b: Bando) -> void:
	if _correu or b not in quarteiroes[0] or b.posto.distance_to(ferro) <= float(_m["grupo_da_eira_m"]):
		return
	if _perto_de(ferro, quarteiroes[0]) == null:
		return  # não sobrou ninguém para chamar
	_correu = true
	_de = b
	_espera = float(_m["sai_apos_s"])


func passo(delta: float) -> void:
	if _de and mensageira == null:
		_espera -= delta
		if _espera <= 0.0:
			_mandar(delta)
	elif mensageira:
		_acompanhar(delta)


func _mandar(delta: float) -> void:
	if _de.fase != Bando.Fase.ACORDADO:  # caiu todo, ou ele fugiu antes
		_correu = _de.fase == Bando.Fase.VENCIDO
		_de = null
		return
	if _espera < -4.0:
		_de = null
		return
	var quem: Campones = null
	var ocupada := false
	for c in _de.vivos:
		if c.tipo != _m["tipo"]:
			continue
		if c.estado in [Campones.Estado.GOLPE, Campones.Estado.TROPECA, Campones.Estado.OUVE, Campones.Estado.AVISA]:
			ocupada = true
		elif quem == null or c.position.distance_to(ferro) < quem.position.distance_to(ferro):
			quem = c
	if quem == null and not ocupada and luta.ha_vaga():
		quem = _de.chamar_da_porta(_m["tipo"])
	if quem == null:
		return
	mensageira = quem
	_corridas += 1
	_correndo_ha = 0.0
	_parada = 0.0
	_falta = INF
	quem.correr_ate(ferro, float(_m["velocidade"]))
	Eventos.mensageira_correu.emit(quem)


func _acompanhar(delta: float) -> void:
	if not is_instance_valid(mensageira) or not mensageira.vivo() or not mensageira.is_inside_tree():
		_parar(true)
		return
	if mensageira.estado == Campones.Estado.BATE:
		return
	if mensageira.estado != Campones.Estado.CORRE:
		_parar(false)
		return
	_correndo_ha += delta
	var d := mensageira.position.distance_to(ferro)
	if d < _falta - 0.4:
		_falta = d
		_parada = 0.0
	_parada += delta
	if luta.heroi_perto(ferro).position.distance_to(ferro) < float(_m["guarda_do_ferro_m"]) or _correndo_ha > float(_m["desiste_s"]) or _parada > float(_m["sem_avancar_s"]):
		mensageira.voltar_a_luta()
		_parar(false)
	elif d <= 1.1:
		mensageira.bateu_no_ferro.connect(_tocou, CONNECT_ONE_SHOT)
		mensageira.bater_no_ferro(ferro)
		Eventos.ferro_batendo.emit(mensageira, mensageira.ator.duracao)


func _parar(caiu: bool) -> void:
	mensageira = null
	_de = null
	# derrubada antes do ferro, o próximo grupo que acordar tenta outra vez
	_correu = tocou or _corridas >= int(por_n(_m["corridas_por_n"], n))
	Eventos.mensageira_parou.emit(caiu)


func _tocou() -> void:
	tocou = true
	surpreendeu = true
	var quem := mensageira
	Eventos.ferro_tocou.emit(ferro)
	for i in int(por_n(_r["ferro"]["acorda_grupos_por_n"], n)):
		var b := _perto_de(ferro, quarteiroes[0])
		if b:
			b.despertar(true)
	_parar(false)
	quem.voltar_a_luta()


## O exército vai atrás de quem corre: é o alvo que importa.
func mira(alvo: Lutador, ponto: Vector3) -> Dictionary:
	if is_instance_valid(mensageira) and mensageira.vivo():
		return {"alvo": mensageira, "ponto": mensageira.position}
	return super(alvo, ponto)


func ferir_carro(id: String, quanto: float) -> bool:
	if not super(id, quanto):
		return false
	_carro_vida = float(carros.get(id, 0.0))
	return true


func to_dict() -> Dictionary:
	return {} if _carro_vida == INF else {"carro": _carro_vida}


func from_dict(d: Dictionary) -> void:
	_carro_vida = float(d.get("carro", INF))
	for id: String in carros.keys():
		_abrir_carro(id)


func frase_do_fim() -> String:
	return "O ferro tocou" if tocou else "O ferro não tocou"
