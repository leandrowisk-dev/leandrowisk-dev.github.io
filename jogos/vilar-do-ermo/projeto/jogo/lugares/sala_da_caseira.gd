class_name SalaDaCaseira
extends SalaDaForja
## A Caseira no seu celeiro. De tempos a tempos larga a luta, vai para um monte de fardos perto dele e chama gente. Se ele pegar fogo a esse
## monte enquanto ela chama, não entra ninguém e ela fica descoberta; senão entram seis pelas bocas. O convite vê-se e dura: não é pontaria.

enum Chama { LUTA, VAI, CHAMA, FOGE_DO_FOGO }

var como := Chama.LUTA
## A fila (de um troço só) para onde ela vai. -1 = nenhum monte.
var monte := -1
var chamados := 0
## Para medir: chamados que o fogo calou.
var calados := 0
var _falta := 0.0
var _t := 0.0
var _sitio := Vector3.ZERO
var _meia := false


func preparar() -> void:
	super()
	_falta = float(regra["chamado"]["primeiro_s"])


func passo(delta: float, sem_luta: float) -> void:
	super(delta, sem_luta)
	var c := chefe()
	if m.fase != Masmorra.Fase.SALA or c == null or not c.na_luta():
		return
	c.ficha.erase("chama_grupo_com_vida")  # aqui há uma maneira de chamar, não duas
	if not _meia and c.vida <= c.vida_maxima * float(regra["chamado"]["logo_com_vida"]):
		_meia = true
		_falta = 0.0
	match como:
		Chama.LUTA:
			_falta -= delta
			if _falta <= 0.0 and chamados < int(regra["chamado"]["no_maximo"]) and not c.exposto() and not c.estados.parado() and not c.golpeando():
				_vai_chamar(c)
		Chama.VAI:
			_manter(c, true)
			if c.estado == Campones.Estado.CHAMADO and c.chegou_ao_destino():
				como = Chama.CHAMA
				_t = 0.0
				Eventos.no_lugar.emit("caseira_chama", c.position)
		Chama.CHAMA:
			_manter(c, true)
			if c.estado == Campones.Estado.CHAMADO:  # atordoada não chama
				_t += delta
			var dura := float(regra["chamado"]["dura_s"])
			Eventos.andamento.emit(c.position + Vector3(0, 2.3, 0), _t / dura, Atividade.ERRADO)
			if _t >= dura and not _pega_fogo():
				_veio_gente(c)
		Chama.FOGE_DO_FOGO:
			_manter(c, false)
			if c.chegou_ao_destino():
				_voltar(c)


## Um tropeço, o gelo ou um atordoamento tiram-na do que fazia: passado isso, continua.
func _manter(c: Campones, com_gesto: bool) -> void:
	if c.estado not in [Campones.Estado.CHAMADO, Campones.Estado.TROPECA]:
		c.chamar_em(_sitio, float(regra["chamado"]["velocidade"]), com_gesto)


func _pega_fogo() -> bool:
	return monte >= 0 and fardos.trocos[fardos.filas[monte]["ponta"]]["como"] in [FardosDaMasmorra.Troco.AVISA, FardosDaMasmorra.Troco.ARDE]


## O monte de pé mais perto dele, sem ser um em que ele já esteja encostado. Sem nenhum, chama onde está.
func _vai_chamar(c: Campones) -> void:
	chamados += 1
	como = Chama.VAI
	var ele := luta.heroi_perto(c.position).position
	monte = -1
	var melhor := INF
	for i in fardos.filas.size():
		var d := fardos.candeia_de(fardos.filas[i]).distance_to(ele)
		if not fardos.filas[i]["acesa"] and d >= float(regra["chamado"]["longe_dele_m"]) and d < melhor:
			melhor = d
			monte = i
	_sitio = c.position
	if monte >= 0:
		var dele := fardos.candeia_de(fardos.filas[monte])
		_sitio = dele + Vector3(0, 0, float(regra["chamado"]["encosta_a_m"]) * (1.0 if planta["centro"].z > dele.z else -1.0))
	c.chamar_em(_sitio, float(regra["chamado"]["velocidade"]))
	Eventos.no_lugar.emit("caseira_vai", _sitio)


func _veio_gente(c: Campones) -> void:
	var traz: Array = regra["chamado"]["traz"]
	_levas += 1
	var b := novo_grupo("chama%d" % _levas, traz[0], int(traz[1]), Vector2(planta["centro"].x, planta["centro"].z), false)
	if _faltam_elites > 0 and trazer_elite(b):
		_faltam_elites -= 1
	grupos.append(b)
	b.despertar(true)
	Eventos.no_lugar.emit("vem_gente", (planta["bocas"] as Array[Vector3])[0])
	_voltar(c)


func _voltar(c: Campones) -> void:
	como = Chama.LUTA
	monte = -1
	_falta = float(regra["chamado"]["a_cada_s"])
	c.voltar_a_luta()


## O fogo apanhou-a, a chamar ou por acaso: fica descoberta e sai do círculo.
func apanha_com_o_fogo(c: Campones) -> void:
	if c.tipo != regra["chefe"]["quem"] or _descanso > 0.0:
		return
	var r: Dictionary = fardos.r["abre"]
	_descanso = float(r["outra_vez_s"])
	acertos += 1
	c.expor(float(r["expoe_s"]), float(r["expoe_vezes"]))
	Eventos.no_lugar.emit("veio_racha", c.position)
	if como in [Chama.VAI, Chama.CHAMA]:
		calados += 1
	var de := fardos.perigo_em(c.position)
	var fogo: Vector3 = de.get("onde", c.position)
	var para := (planta["centro"] as Vector3) - fogo
	para.y = 0.0
	_sitio = luta.terreno.limitar(c.position, fogo + para.normalized() * (float(fardos.r["raio_m"]) + float(r["sai_m"])), 0.5)
	como = Chama.FOGE_DO_FOGO
	c.chamar_em(_sitio, float(regra["chamado"]["velocidade"]), false)


## O reforço de sempre não vale aqui: quem chama é o chamado.
func reforcar(quem: Lutador) -> bool:
	return quem == chefe()


## Aqui a pedra só cai pela regra da vez, e não a abre.
func da_pedra() -> Dictionary:
	return m.da_regra("pedra_solta")["pedra"] if "pedra_solta" in m.regras() else {}


func _cai_pedra() -> bool:
	return como == Chama.LUTA and not fardos.fogo_perto(luta.heroi_perto(planta["centro"]).position, float(fardos.r["pedra_espera_a_m"])) and luta.camponeses.any(func(c: Campones) -> bool: return c.na_luta())


func _apanha_com_a_pedra(_c: Campones) -> bool:
	return true


## O monte que pede fogo agora. INF = nenhum.
func pede_fogo() -> Vector3:
	return fardos.candeia_de(fardos.filas[monte]) if monte >= 0 and como in [Chama.VAI, Chama.CHAMA] and not fardos.filas[monte]["acesa"] else Vector3.INF


func frase() -> String:
	if pede_fogo() != Vector3.INF:
		return "Ela vai chamar gente: fogo nos fardos"
	if como in [Chama.VAI, Chama.CHAMA]:
		return "Saia de perto dos fardos" if _pega_fogo() else "Ela está a chamar gente"
	var c := chefe()
	return "Está aberta: bata!" if c and c.exposto() else super()


func alvo() -> Vector3:
	return pede_fogo() if pede_fogo() != Vector3.INF else super()


## Só o monte que ela escolheu tem feixe: os outros ficam com a candeia.
func marcas() -> Array[Dictionary]:
	var saida := super()
	if pede_fogo() != Vector3.INF:
		var c := pede_fogo()
		saida.append({"c": c, "y": float(fardos.r["alto"]) + 0.04, "raio": 0.5, "cor": Atividade.CONVITE, "alto": 7.0})
		saida.append({"c": c, "raio": 1.7, "cor": Atividade.CONVITE, "alto": 0.0})
	return saida
