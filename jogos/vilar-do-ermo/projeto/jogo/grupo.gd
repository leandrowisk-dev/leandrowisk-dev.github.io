class_name Grupo
extends RefCounted
## Um grupo de camponeses: quando nasce, quando percebe o frade e quando está vencido.

var id := ""
var dados: Dictionary = {}
var partida: Palco
## Acha outro grupo do bairro pelo id. Guardar a lista aqui prenderia todos na memória.
var outro_grupo: Callable
var vivos: Array[Campones] = []
## Quem dá o aviso (só um por grupo).
var voz: Campones
var criado := false
var disparado := false
var percebeu := false
var _espera := -1.0
var _faltam: Array = []
var _relogio := 0.0
var _voz_acabou := false
var _avisando := 0.0
var _reforcos := 0


func _init(da_partida: Palco, os_dados: Dictionary, busca: Callable) -> void:
	partida = da_partida
	dados = os_dados
	outro_grupo = busca
	id = dados["id"]


func vencido() -> bool:
	return disparado and _faltam.is_empty() and vivos.is_empty()


func sozinho() -> bool:
	return vivos.size() == 1 and _faltam.is_empty()


func passo(delta: float) -> void:
	for c in vivos:
		c.sozinho = sozinho()
		c.voz = voz if is_instance_valid(voz) else null
	if not criado and _hora_de_criar():
		criar()
	if not disparado and _gatilho(delta):
		disparado = true
		criar()
		perceber()
	if percebeu and not _voz_acabou:
		_avisando += delta
		if _voz_interrompida():
			todos_lutam()
		elif _avisando >= float(partida.regras["medo"]["aviso_basta_s"]):
			_os_outros_vao()
	if _faltam.is_empty():
		return
	if disparado:
		_relogio += delta
	# quem passa do limite de vivos espera a vaga
	while not _faltam.is_empty() and _relogio >= float(_faltam[0]["atraso_s"]) and partida.ha_vaga():
		_por_em_cena(_faltam.pop_front())


func criar() -> void:
	if criado:
		return
	criado = true
	_faltam = (dados["membros"] as Array).duplicate()


## O grupo percebe o frade: um avisa, os outros viram para ele.
func perceber() -> void:
	if percebeu:
		return
	percebeu = true
	disparado = true
	Eventos.grupo_percebeu.emit(id)
	if vivos.is_empty():
		return
	for c in vivos:
		c.ouvir()
	if voz and voz.vivo() and voz.estado == Campones.Estado.OUVE:
		voz.avisar()
	elif voz == null or not voz.vivo():
		todos_lutam()


func todos_lutam() -> void:
	_voz_acabou = true
	for c in vivos:
		if c.estado != Campones.Estado.ENTRA:
			c.lutar()


## O aviso já se ouviu: os outros não esperam a voz terminar.
func _os_outros_vao() -> void:
	_voz_acabou = true
	for c in vivos:
		if c != voz and c.estado != Campones.Estado.ENTRA:
			c.lutar()


## O chefe chamou: vem metade dos reforços de cada vez (a outra metade fica para o segundo chamado).
func reforcar() -> void:
	var todos: Array = dados.get("reforcos", [])
	var metade := ceili(todos.size() / 2.0)
	for m: Dictionary in todos.slice(_reforcos * metade, (_reforcos + 1) * metade):
		var novo := m.duplicate()
		novo["atraso_s"] = _relogio + float(m["atraso_s"])
		_faltam.append(novo)
	_reforcos += 1


## Alguém terminou de entrar em cena.
func chegou(c: Campones) -> void:
	if not _voz_acabou and c == voz:
		c.avisar()
	elif _voz_acabou:
		c.lutar()


func caiu(c: Lutador) -> void:
	if c not in vivos:
		return
	vivos.erase(c)
	if c == voz and percebeu and not _voz_acabou:
		todos_lutam()


## Quem avisava apanhou ou levou um susto no meio: os outros não esperam mais.
func _voz_interrompida() -> bool:
	return voz != null and voz.estado not in [Campones.Estado.ENTRA, Campones.Estado.OUVE, Campones.Estado.AVISA]


func _hora_de_criar() -> bool:
	var quando: String = dados["criar"]
	if quando == "no_inicio":
		return true
	return quando.begins_with("ao_vencer:") and (outro_grupo.call(quando.trim_prefix("ao_vencer:")) as Grupo).vencido()


func _gatilho(delta: float) -> bool:
	var g: Dictionary = dados["gatilho"]
	if g["tipo"] == "avanco":
		return criado and partida.avanco() >= float(g["valor"])
	var outro: Grupo = outro_grupo.call(g["grupo"])
	if _espera < 0.0 and outro.disparado and outro._faltam.is_empty() and outro.vivos.size() <= int(g["vivos"]):
		_espera = float(g["espera_s"])
	if _espera < 0.0:
		return false
	_espera = maxf(_espera - delta, 0.0)
	return _espera == 0.0


func _por_em_cena(m: Dictionary) -> void:
	var onde := Terreno.ponto(float(m["x"]), float(m["avanco"]))
	var c := Campones.novo(partida, m["tipo"], onde)
	c.percebeu.connect(perceber)
	c.terminou_o_aviso.connect(todos_lutam)
	c.chegou_ao_posto.connect(chegou.bind(c))
	vivos.append(c)
	if voz == null and m == dados["membros"][int(dados["alerta"])]:
		voz = c
	partida.receber_campones(c)
	c.olhar_para(Terreno.ponto(0.0, float(m["avanco"]) - 4.0))
	if dados["criar"] == "no_gatilho":
		c.entrar_por(onde + Vector3(signf(onde.x) * float(partida.regras["medo"]["entra_de_longe"]), 0, 0))
	elif percebeu:
		chegou(c)
