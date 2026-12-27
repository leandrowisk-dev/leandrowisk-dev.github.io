class_name Linha
extends RefCounted
## Gente em arco fechando uma passagem: cada um na sua vaga, e todos golpeiam juntos quando o Capataz grita.
## Ângulos a partir do norte, para a direita. O que acende no chão é exatamente o que acerta.

enum Fase { FORMADA, ABERTA, DESFEITA }

var luta: Luta
var bando: Bando
## Quando sobram poucos aqui, correm para esta.
var proxima: Linha
## Passagem que, fechada, impede o golpe junto ("" = nenhuma).
var lenha := ""
var centro := Vector3.ZERO
var fase := Fase.FORMADA
## Vaga -> quem está nela.
var guardas: Dictionary = {}
var capatazes: Array[Campones] = []
## Segunda fila: estoca por cima dos da frente, no tempo dela. Não dá grito nem cobre ninguém.
var fundo: Array[Campones] = []
## Quem veio da outra linha e ainda corre para cá: Campones -> {falta, parado}.
var correndo: Dictionary = {}
## Por onde a linha se abriu: "", "estalar", "capataz" ou "costas".
var abriu_por := ""
var _desde_estouro := INF
## Quanto o estouro a mantém aberta: quem já ouviu falar dele se junta mais depressa.
var abre_por_s := 4.0
var _regra: Dictionary
var _d: Dictionary = Dados.tabela("defesas")["vila_de_ponte"]
var _vagas: Array[Vector3] = []
var _raio := 0.0
var _meia := 0.0  # meio pedaço de arco de cada um
var _conhecidos: Dictionary = {}
var _espera := 0.0
var _conta := -1.0  # desde que o chão acendeu
var _bateram := false
var _golpeiam: Dictionary = {}  # Campones -> vaga
var _aberta := 0.0
var _sem_voz := 0.0
var _teve_voz := false
var _costas := 0.0


static func nova(da_luta: Luta, do_bando: Bando, regra: Dictionary, vagas: Array[Vector3]) -> Linha:
	var l := Linha.new()
	l.luta = da_luta
	l.bando = do_bando
	l._regra = regra
	l._vagas = vagas
	l._raio = float(regra["raio"])
	l._meia = deg_to_rad(float(regra["meio_angulo_graus"])) / maxf(vagas.size() - 1, 1)
	l.centro = Vector3(float(regra["centro"][0]), 0, -float(regra["centro"][1]))
	return l


func angulo(n: int) -> float:
	return (n * 2.0 - (_vagas.size() - 1)) * _meia


func de_pe() -> int:
	return guardas.size()


func formada() -> bool:
	return fase == Fase.FORMADA


func recomecar() -> void:
	_apagar()
	guardas.clear()
	capatazes.clear()
	fundo.clear()
	correndo.clear()
	_conhecidos.clear()
	fase = Fase.FORMADA
	_espera = 0.0
	_aberta = 0.0
	_sem_voz = 0.0
	_teve_voz = false
	_costas = 0.0


func passo(delta: float) -> void:
	_desde_estouro += delta
	if bando.fase in [Bando.Fase.LONGE, Bando.Fase.VENCIDO] and correndo.is_empty() and guardas.is_empty() and capatazes.is_empty():
		if not _conhecidos.is_empty():
			recomecar()
		return
	_contar_gente()
	if fase == Fase.DESFEITA:
		return
	_ver_quem_corre(delta)
	if _ver_costas(delta):
		return
	if bando.fase == Bando.Fase.DORMINDO:
		return
	if proxima and de_pe() <= int(_d["recua_com"]) and de_pe() > 0 and proxima.bando.restam() > 0 and proxima.fase != Fase.DESFEITA:
		_recuar()
		return
	if _teve_voz and capatazes.is_empty():
		for c: Campones in guardas.values():
			c.cobertura = 1.0
		if _sem_voz == 0.0:
			_apagar()
			abriu_por = "capataz"
			Eventos.linha_abriu.emit("capataz", centro)
		_sem_voz += delta
		if _sem_voz >= float(_d["sem_capataz_desfaz_s"]):
			desfazer()
			return
	if fase == Fase.ABERTA:
		_aberta -= delta
		if _aberta <= 0.0:
			fase = Fase.FORMADA
			for n: int in guardas:
				_por_na_vaga(guardas[n], n)
			for c in capatazes:
				_por_atras(c)
			for c in fundo:
				_por_no_fundo(c)
		return
	_barrar()
	_golpe_junto(delta)


# --- quem está na linha ---

func _contar_gente() -> void:
	for n: int in guardas.keys():
		if not _vale(guardas[n]):
			guardas.erase(n)
	capatazes = capatazes.filter(_vale)
	fundo = fundo.filter(_vale)
	for c: Variant in correndo.keys():
		if not _vale(c):
			correndo.erase(c)
	for c in bando.vivos:
		if _conhecidos.has(c.get_instance_id()):
			continue
		_conhecidos[c.get_instance_id()] = true
		if fase != Fase.DESFEITA:
			_receber(c, int(bando.membros[c.get_meta("lugar_no_bando")].get("vaga", -1)))


static func _vale(c: Variant) -> bool:
	return is_instance_valid(c) and (c as Campones).vivo() and (c as Campones).is_inside_tree() and not (c as Campones).is_queued_for_deletion()


func _receber(c: Campones, n: int) -> void:
	if c.tipo == "capataz":
		capatazes.append(c)
		_teve_voz = true
		_por_atras(c)
		return
	if c.ficha.has("estocada"):
		fundo.append(c)
		_por_no_fundo(c)
		return
	if n < 0 or guardas.has(n):
		n = -1
		for i in _vagas.size():
			if not guardas.has(i) and (n < 0 or c.position.distance_to(_vagas[i]) < c.position.distance_to(_vagas[n])):
				n = i
	if n >= 0:
		guardas[n] = c
		_por_na_vaga(c, n)


func _por_na_vaga(c: Campones, n: int) -> void:
	if fase != Fase.ABERTA:
		c.cobertura = float(_d["coberto_vezes"])
		c.guardar(_vagas[n], n, _vagas[n] + (centro - _vagas[n]) * 3.0 + Vector3(0, 0, 1.5))


func _por_atras(c: Campones) -> void:
	if fase != Fase.ABERTA:
		var lado := 0.0 if capatazes.size() < 2 or c == capatazes[0] else 1.4
		var onde := centro + Vector3(lado, 0, -_raio - float(_regra["capataz_atras_m"]))
		c.guardar(onde, -1, centro, true)


func _por_no_fundo(c: Campones) -> void:
	if fase != Fase.ABERTA:
		var lado := 0.8 if fundo.find(c) == 0 else -0.8  # no vão entre dois da frente
		c.guardar(centro + Vector3(sin(lado * _meia), 0, -cos(lado * _meia)) * (_raio + float(_d["segunda_fila_atras_m"])), -1, centro, true)


# --- os quatro jeitos de abrir ---

func desfazer() -> void:
	_apagar()
	fase = Fase.DESFEITA
	for c: Campones in guardas.values() + capatazes + fundo:
		if _vale(c):
			c.deixar_a_vaga()
	guardas.clear()
	capatazes.clear()
	fundo.clear()
	correndo.clear()


func estouro(quem: Array[Lutador], nao_reabre_s := 0.0) -> void:
	if _desde_estouro < nao_reabre_s:
		return
	if fase != Fase.FORMADA or bando.fase != Bando.Fase.ACORDADO:
		return
	var pegos := quem.filter(func(c: Lutador) -> bool: return c in guardas.values() or c in capatazes or c in fundo).size()
	if pegos < int(_d["estalar_abre"]["pega"]):
		return
	_apagar()
	fase = Fase.ABERTA
	_aberta = abre_por_s
	_desde_estouro = 0.0
	abriu_por = "estalar"
	for c: Campones in guardas.values() + capatazes + fundo:
		if _vale(c):
			c.deixar_a_vaga()
	Eventos.linha_abriu.emit("estalar", centro)


func _ver_costas(delta: float) -> bool:
	var r: Dictionary = _d["pelas_costas"]
	var v := luta.heroi_perto(centro).position - centro
	v.y = 0.0
	var atras := v.length() > _raio + float(r["atras_m"]) and v.length() < float(r["ate_m"]) and v.z < 0.0 and absf(atan2(v.x, -v.z)) < 1.35 \
			and not luta.acabou() and (luta.terreno as TerrenoMundo).em_reta(luta.heroi_perto(centro).position, centro + Vector3(0, 0, -_raio - 0.6))
	_costas = _costas + delta if atras else 0.0
	if _costas < float(r["por_s"]):
		return false
	abriu_por = "costas"
	bando.perceber()
	var todos: Array = guardas.values() + capatazes + fundo
	desfazer()
	for c: Campones in todos:
		c.espantar(luta.heroi_perto(centro).position, float(r["espanto_s"]), 0.0)
	Eventos.linha_abriu.emit("costas", centro + Vector3(0, 0, -_raio))
	return true


# --- a segunda linha ---

func _recuar() -> void:
	var vao: Array = guardas.values() + capatazes + fundo
	_apagar()
	guardas.clear()
	capatazes.clear()
	fundo.clear()
	fase = Fase.DESFEITA
	for c: Campones in vao:
		c.vaga = Vector3.INF
		c.cobertura = 1.0
		proxima.acolher(c)
	proxima.bando.despertar(true)
	Eventos.linha_recuou.emit(centro)


func acolher(c: Campones) -> void:
	_receber(c, -1)
	if c.vaga == Vector3.INF:
		return
	c.velocidade = maxf(c.velocidade, float(_d["recua_a_m_s"]))
	correndo[c] = {"falta": INF, "parado": 0.0}


## Chegou, ou não achou caminho e luta onde está.
func _ver_quem_corre(delta: float) -> void:
	for c: Campones in correndo.keys():
		var d := c.position.distance_to(c.vaga)
		var q: Dictionary = correndo[c]
		q["parado"] += delta
		if d < q["falta"] - 0.4:
			q["falta"] = d
			q["parado"] = 0.0
		if d < 0.7 or q["parado"] > float(_d["recuo_desiste_s"]):
			correndo.erase(c)
			c.velocidade = float(c.ficha["velocidade"])
			if d >= 0.7:
				for n: int in guardas.keys():
					if guardas[n] == c:
						guardas.erase(n)
				capatazes.erase(c)
				fundo.erase(c)
				c.deixar_a_vaga()


# --- o golpe junto ---

## Onde está em relação ao arco: (ângulo, raio).
func _no_arco(p: Vector3) -> Vector2:
	var v := p - centro
	return Vector2(atan2(v.x, -v.z), Vector2(v.x, v.z).length())


func _pedaco(n: int) -> Vector2:
	var sobra := 0.07
	return Vector2(angulo(n) - _meia - (sobra if n == 0 else 0.0), angulo(n) + _meia + (sobra if n == _vagas.size() - 1 else 0.0))


func _na_faixa(l: Lutador, n: int) -> bool:
	var a := _no_arco(l.position)
	var p := _pedaco(n)
	return a.x >= p.x and a.x < p.y and a.y >= _raio - float(_d["alcance_da_faixa_m"]) and a.y <= _raio + float(_d["sobra_da_faixa_m"])


func _dele() -> Array[Lutador]:
	var saida := luta.herois()
	for l: Lacaio in luta.lacaios:
		if l.pronto and l.vivo():
			saida.append(l)
	return saida


func _golpe_junto(delta: float) -> void:
	_espera -= delta
	if _conta < 0.0:
		if _espera > 0.0 or capatazes.is_empty() or luta.acabou() or luta.terreno.fechadas.has(lenha):
			return
		var prontos: Array = guardas.keys().filter(func(n: int) -> bool: return (guardas[n] as Campones).estado == Campones.Estado.GUARDA and (guardas[n] as Campones).na_vaga())
		if prontos.is_empty() or not _dele().any(func(l: Lutador) -> bool: return prontos.any(func(n: int) -> bool: return _na_faixa(l, n))):
			return
		_conta = 0.0
		_bateram = false
		_espera = float(_d["golpe_junto_a_cada_s"])
		var pedacos: Array[Vector2] = []
		for n: int in prontos:
			_golpeiam[guardas[n]] = n
			pedacos.append(_pedaco(n))
		if capatazes[0].estado == Campones.Estado.GUARDA:
			capatazes[0].agir("alert", 2.0)
		Eventos.faixa_acesa.emit({"centro": centro, "de": _raio - float(_d["alcance_da_faixa_m"]), "ate": _raio + float(_d["sobra_da_faixa_m"]), "pedacos": pedacos}, _acerta())
		return
	_conta += delta
	if not _bateram and _conta >= float(_d["faixa_acesa_s"]):
		_bateram = true
		for c: Variant in _golpeiam.keys():
			if not _vale(c) or not (c as Campones).golpear_junto(_quem_pega, _impacto(c) / _do_golpe_ao_acerto()):
				_golpeiam.erase(c)
		if _golpeiam.is_empty():
			_apagar()
	elif _conta >= _acerta() + 0.03:
		var presas := _golpeiam.keys().filter(func(c: Variant) -> bool: return _vale(c) and (c as Campones).descoberto()).size()
		_conta = -1.0
		_golpeiam.clear()
		if presas > 0:
			Eventos.laminas_presas.emit(presas, centro)


## Segundos do chão aceso até o acerto.
func _acerta() -> float:
	return float(_d["faixa_acesa_s"]) + _do_golpe_ao_acerto()


## Quem marca o compasso é o Cepo; os outros modelos aceleram ou travam para bater com ele.
func _do_golpe_ao_acerto() -> float:
	return float(Dados.ficha(Campones.ficha_de("cepo")["slug"])["impactos"]["attack"]) / float(_d["ritmo_ataque"])


static func _impacto(c: Campones) -> float:
	return float(c.ator.ficha["impactos"]["attack"])


func _quem_pega(c: Campones) -> Array[Lutador]:
	var saida: Array[Lutador] = []
	if _golpeiam.has(c):
		for l in _dele():
			if _na_faixa(l, _golpeiam[c]):
				saida.append(l)
	return saida


func _apagar() -> void:
	if _conta >= 0.0:
		Eventos.faixa_apagou.emit()
	_conta = -1.0
	_golpeiam.clear()


## De frente ninguém passa entre dois que estão nas vagas.
func _barrar() -> void:
	var folga := float(_d["ninguem_passa_m"])
	var a := _no_arco(luta.heroi_perto(centro).position)
	if absf(a.y - _raio) >= folga:
		return
	for n: int in guardas:
		var p := _pedaco(n)
		if a.x >= p.x and a.x < p.y and (guardas[n] as Campones).na_vaga():
			var r := _raio + (folga if a.y > _raio else -folga)
			luta.heroi_perto(centro).position = luta.terreno.limitar(luta.heroi_perto(centro).position, centro + Vector3(sin(a.x), 0, -cos(a.x)) * r, 0.35)
			return
