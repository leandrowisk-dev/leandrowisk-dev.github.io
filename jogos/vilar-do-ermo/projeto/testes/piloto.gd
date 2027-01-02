extends Node
## Joga sozinho para medir o equilíbrio e para o robô chegar ao fim. Só existe nos testes.
##
## Decide como uma pessoa mediana: pensa a cada 0,1 s com o que viu 0,25 s antes, desvia de parte
## dos machados, bate no mais perto (de preferência o Cepo com a lâmina presa) e só usa corpo
## quando não há ninguém prestes a golpear.
## Tem o vagar de gente: entre um golpe e o próximo passam 0,25 a 0,7 s a mais que o mínimo, leva
## 0,3 a 0,8 s para decidir o que fazer com um corpo e 0,6 a 1,6 s para seguir caminho.
## Segura Atacar enquanto há alguém ao alcance; solta para desviar, usar corpo ou habilidade.
## Habilidades, com a demora dele: avançar com 2 lacaios ou mais e gente perto; estalar quando o estouro pega 3 ou
## um chefe; cortejo com 2 corpos em volta. "colher" e "erguer" ficam sem o que a estratégia delas proíbe.
## Bebe com a vida em 45% ou menos, com a demora dele; esquiva de parte do que viu vir; gasta a mana no Estilhaço e guarda a das outras.
## Os comandos saem por `mover` (Vector3 no chão) e `apertar` (ação).

const REACAO := 0.25
## Mais longe do que isto do meio do adro, volta: aos 22 m a partida conta como abandonada.
const ADRO := 17.0
const PENSA := 0.1
const VAGAR_HABILIDADE: Array[float] = [0.6, 2.5]
## Quem está aprendendo também demora a achar o botão de bater.
const VAGAR_GOLPE: Array[float] = [0.1, 0.5]
const VAGAR_CORPO: Array[float] = [0.3, 0.8]
## Quanto demora a dar pela vida baixa e achar o botão da poção.
const VAGAR_BEBER: Array[float] = [0.3, 1.0]
const PRINCIPAIS: Array[String] = ["corrente", "estilhaco"]
const VAGAR_ESTILHACO: Array[float] = [0.3, 1.2]
## De tanta vida para baixo, bebe: em luta, e no sossego (ali, se há poção de sobra).
const BEBE_COM := 0.45
const BEBE_NO_SOSSEGO := 0.6
## Dos golpes de que ele decide sair, a parte em que se lembra do botão Esquiva.
const NO_BOTAO := 0.6
const VAGAR_CAMINHO: Array[float] = [0.6, 1.6]

var partida: Luta
var estrategia := "misturar"  # misturar | colher | erguer | parado
var esquiva := 0.65
## 1 = vagar de pessoa mediana; 0 = máquina; 2 = quem está aprendendo.
var vagar := 1.0
var mover: Callable
var apertar: Callable
var segurar: Callable
var contagem := {"ataques": 0, "erguidos": 0, "colhidos": 0, "desvios": 0, "habilidades": 0, "estilhacos": 0, "goles": 0, "esquivas": 0}
var _sorte := RandomNumberGenerator.new()
var _t := 0.0
var _direcao := Vector3.ZERO
var _vistos: Dictionary = {}  # inimigo golpeando -> [há quanto tempo, vai desviar?]
var _apertou := 0.0
var _querido: Corpo
var _pensa_corpo := 0.0
var _pensa_caminho := 0.0
var _pensa_habilidade := 0.0
var _pensa_golpe := 0.0
var _batendo := false
var _pensa_beber := 1.0
var _pensa_estilhaco := 0.0


func preparar(qual: Luta, como: String, semente: int, habilidade := 0.65, demora := 1.0) -> void:
	partida = qual
	estrategia = como
	esquiva = habilidade
	vagar = demora
	_sorte.seed = semente
	_vistos.clear()
	_direcao = Vector3.ZERO
	if not mover.is_valid():
		mover = func(d: Vector3) -> void: partida.frade.direcao = d
	if not apertar.is_valid():
		apertar = func(a: String) -> void: partida.frade.pedir(a)
	if not segurar.is_valid():
		segurar = func(sim: bool) -> void:
			if sim and not partida.frade.segurando:
				partida.frade.pedir("atacar")
			partida.frade.segurando = sim


func _physics_process(delta: float) -> void:
	if partida == null or not is_instance_valid(partida) or partida.acabou():
		return
	_apertou -= delta
	_pensa_corpo -= delta
	if partida.camponeses.any(func(c: Lutador) -> bool: return (c as Campones).acordado()):
		_pensa_caminho = vagar * _sorte.randf_range(VAGAR_CAMINHO[0], VAGAR_CAMINHO[1])
	else:
		_pensa_caminho -= delta
	_observar(delta)
	_olhar_o_chao(delta)
	_t -= delta
	if _t <= 0.0:
		_t = PENSA
		_batendo = false
		_querer_beber()
		_direcao = _pensar()
		if partida is Jornada and (partida as Jornada).atividades.ondas.andando() and (partida as Jornada).atividades.ondas.distancia() > ADRO:
			_direcao = _ate((partida as Jornada).atividades.ondas.centro)  # lê o aviso e volta, como gente
		segurar.call(_batendo)
	_pensa_habilidade -= delta
	_pensa_estilhaco -= delta
	mover.call(_direcao)


func _observar(delta: float) -> void:
	for c: Campones in partida.camponeses:
		if c.golpeando() or c.estado == Campones.Estado.INVESTE:
			if not _vistos.has(c):
				# só desvia do que dói: machado e tenaz
				_vistos[c] = [0.0, c.dano >= 10 and _sorte.randf() < esquiva, _sorte.randf() < NO_BOTAO]
			if c.estado == Campones.Estado.INVESTE and c.ator.acao == "attack" and c.ator.tempo < float(partida.regras["investida"]["trava_s"]):
				continue
			if not _em_linha(c) or c.ator.tempo >= float(c.ficha["trava_mira_anim_s"]):
				_vistos[c][0] += delta  # sair do risco antes de a mira travar não adianta: ele espera travar
		else:
			_vistos.erase(c)
	for c: Variant in _vistos.keys():
		if not is_instance_valid(c) or c not in partida.camponeses:
			_vistos.erase(c)


## Chão marcado por uma elite, com ele em cima: n -> [há quanto tempo o viu, sai logo?, com o botão?, há quanto tempo arde].
var _chao: Dictionary = {}


func _olhar_o_chao(delta: float) -> void:
	var p := partida.frade.position
	var aqui := {}
	for a in partida.elites.areas:
		if Vector2(p.x - a["onde"].x, p.z - a["onde"].z).length() > float(a["raio"]) + 0.25:
			continue
		var v: Array = _chao.get(a["n"], [0.0, _sorte.randf() < esquiva, _sorte.randf() < NO_BOTAO, 0.0])
		v[0] += delta
		v[3] += delta if float(a["aviso"]) <= 0.0 else 0.0
		v.resize(5)
		v[4] = a
		aqui[a["n"]] = v
	# a pedra que vem do teto, com a sombra dela no chão: vê-a como quem joga, e só às vezes sai a tempo
	if not partida.perigo.is_empty() and Vector2(p.x - partida.perigo["c"].x, p.z - partida.perigo["c"].z).length() <= float(partida.perigo["raio"]) + 0.25:
		var n := -1 - absi(hash(partida.perigo["c"]))
		var v: Array = _chao.get(n, [0.0, _sorte.randf() < esquiva, _sorte.randf() < NO_BOTAO, 0.0, {}])
		v[0] += delta
		v[4] = {"n": n, "onde": partida.perigo["c"], "raio": partida.perigo["raio"]}
		aqui[n] = v
	# a faixa por onde vem uma pipa solta: sai-se para cima ou para baixo
	var pipas := _pipas()
	if pipas and pipas.na_faixa(p, 0.3) and pipas.ainda_vem(p):
		var n := -1 - absi(hash([pipas, pipas.soltas]))
		var v: Array = _chao.get(n, [0.0, _sorte.randf() < esquiva, _sorte.randf() < NO_BOTAO, 0.0, {}])
		v[0] += delta
		v[4] = {"n": n, "onde": Vector3(p.x, 0, pipas.na_faixa_z()), "raio": 1.0}
		aqui[n] = v
	# o círculo dos fardos que avisam ou ardem: sai-se a direito, para longe da fila
	var fardos := _fardos()
	var no_fogo := fardos.perigo_em(p, 0.25) if fardos else {}
	if not no_fogo.is_empty():
		var n := -1 - absi(hash([fardos, no_fogo["fila"]]))
		var v: Array = _chao.get(n, [0.0, _sorte.randf() < esquiva, _sorte.randf() < NO_BOTAO, 0.0, {}])
		v[0] += delta
		v[3] += delta if no_fogo["arde"] else 0.0
		v[4] = {"n": n, "onde": no_fogo["onde"], "raio": float(fardos.r["raio_m"])}
		aqui[n] = v
	_chao = aqui


func _fardos() -> FardosDaMasmorra:
	if not partida is Jornada or not (partida as Jornada).atividades.masmorra.andando():
		return null
	var s := (partida as Jornada).atividades.masmorra.agora
	return s.fardos if s else null


func _tapa() -> TapaChao:
	if not partida is Jornada or not (partida as Jornada).atividades.masmorra.andando():
		return null
	var s := (partida as Jornada).atividades.masmorra.agora
	return s.tapa if s else null


## Empurra a pipa parada que aponta ao chefe. Ir de propósito à faixa esperar a solta foi medido, e ele perde mais a esperar do que ganha. Falso = luta como se não as houvesse (para medir o que valem).
var usa_pipas := true


func _pipas() -> PipasDaMasmorra:
	if not partida is Jornada or not (partida as Jornada).atividades.masmorra.andando():
		return null
	var s := (partida as Jornada).atividades.masmorra.agora
	return s.pipas if s else null


## Quem viu o aviso sai a tempo; quem não viu dá por ele quando já arde. Pelo lado mais curto que não dê noutra área nem numa parede.
func _sair_do_chao(f: Frade) -> Vector3:
	var fardos := _fardos()
	for n: int in _chao:
		var v: Array = _chao[n]
		if not (v[1] and v[0] >= REACAO or v[3] >= 0.5 * maxf(vagar, 0.5)):
			continue
		var vao := _pelo_vao(f.position, fardos) if fardos else Vector3.INF
		if vao != Vector3.INF:  # o chão todo vai arder: só se sai pela fila que já abriu
			contagem["desvios"] += 1
			return _ate(vao)
		var melhor := Vector3.ZERO
		var nota := -INF
		for k in 8:
			var d := Vector3.FORWARD.rotated(Vector3.UP, TAU * k / 8.0)
			var q := partida.terreno.limitar(f.position, f.position + d * 1.5, 0.35)
			var x := q.distance_to(v[4]["onde"]) - 0.4 * partida.camponeses.filter(func(c: Campones) -> bool: return c.vivo() and c.position.distance_to(q) < 1.2).size()
			for a in partida.elites.areas:
				x -= 1.5 if a["n"] != n and q.distance_to(a["onde"]) < float(a["raio"]) else 0.0
			if x > nota:
				nota = x
				melhor = d
		contagem["desvios"] += 1
		if v[2] and f.pode_esquivar():
			v[2] = false
			contagem["esquivas"] += 1
			mover.call(melhor)
			apertar.call("esquivar")
		return melhor
	return Vector3.ZERO


## Está numa faixa que avisa ou arde: o vão mais perto, do lado de lá. INF = não está.
func _pelo_vao(de: Vector3, fardos: FardosDaMasmorra) -> Vector3:
	var i := fardos._na_faixa(Vector2(de.x, de.z), 0.3)
	if i < 0:
		return Vector3.INF
	var melhor := Vector3.INF
	for k: int in fardos.filas[i]["trocos"]:
		var c := Regiao.em3(fardos.trocos[k]["c"])
		if fardos.trocos[k]["como"] == FardosDaMasmorra.Troco.CINZA and (melhor == Vector3.INF or c.distance_to(de) < melhor.distance_to(de)):
			melhor = c
	return melhor + Vector3(0, 0, -2.0) if melhor != Vector3.INF else Vector3.INF


func _pensar() -> Vector3:
	var frade := partida.frade as Frade
	if estrategia == "parado":
		var perto := _mais_perto()
		return _ate(perto.position) if perto and frade.distancia(perto) > 1.5 else (Vector3.ZERO if perto else _seguir())
	var fora := _sair_do_chao(frade)
	if fora != Vector3.ZERO:
		return fora
	var perigo := _perigo()
	if perigo:
		contagem["desvios"] += 1
		# sai do cone pelo lado e para trás
		var d := frade.position - perigo.position
		d.y = 0.0
		if _em_linha(perigo):
			var para := perigo.global_basis.x * (1.0 if d.dot(perigo.global_basis.x) >= 0.0 else -1.0)
			_esquivar_de(perigo, para)
			return para
		var lado := d.normalized().rotated(Vector3.UP, 0.9)
		if absf(frade.position.x + lado.x) > 2.0 and partida.zona() == "ponte":
			lado = d.normalized().rotated(Vector3.UP, -0.9)
		_esquivar_de(perigo, lado)
		return lado
	if frade.preso():
		return Vector3.ZERO
	var do_plano := _responder()
	if do_plano != Vector3.INF:
		return do_plano
	var qual := _querer_habilidade()
	if qual != "":
		_pensa_habilidade = vagar * _sorte.randf_range(VAGAR_HABILIDADE[0], VAGAR_HABILIDADE[1])
		contagem["habilidades"] += 1
		apertar.call(qual)
		return Vector3.ZERO
	var principal := _querer_principal(frade)
	if principal != "":
		_pensa_estilhaco = vagar * _sorte.randf_range(VAGAR_ESTILHACO[0], VAGAR_ESTILHACO[1])
		contagem["estilhacos"] += 1
		apertar.call(principal)
		return Vector3.ZERO
	var junto := _para_as_velas(frade)
	if junto:
		return _ate(junto.position)
	var uso := _querer_corpo()
	if uso[0] != null and not _aperto():
		var corpo: Corpo = uso[0]
		if corpo != _querido:
			_querido = corpo
			_pensa_corpo = vagar * _sorte.randf_range(VAGAR_CORPO[0], VAGAR_CORPO[1])
		if _pensa_corpo > 0.0:
			return Vector3.ZERO
		if frade.corpo_mirado == corpo and frade.position.distance_to(corpo.position) < 2.2:
			_apertar(uso[1])
			return Vector3.ZERO
		return _ate(corpo.position)
	var alvo := _melhor_alvo()
	if alvo == null:
		return _seguir()
	var de_longe := frade.atira() or frade.lanca()
	if frade.distancia(alvo) <= (frade.ate_onde_bate() * 0.9 if de_longe and frade.ve(alvo) else maxf(1.55, frade.alcance * 0.72)):
		if de_longe or frade.no_cone(alvo, -0.2) or frade.distancia(alvo) < 0.9:
			if _pensa_golpe > 0.0:
				_pensa_golpe -= PENSA
				return Vector3.ZERO
			_batendo = true
			return _a_atirar(frade)
	else:
		_pensa_golpe = vagar * _sorte.randf_range(VAGAR_GOLPE[0], VAGAR_GOLPE[1])
	return _ate(alvo.position)


## Com a arma que deixa andar a atirar (a Varinha), recua de quem está a chegar.
func _a_atirar(f: Frade) -> Vector3:
	var perto := _mais_perto()
	if not f._golpe.has("anda_a_atirar_vezes") or perto == null or f.distancia(perto) > 3.5:
		return Vector3.ZERO
	return ((f.position - perto.position) * Vector3(1, 0, 1)).normalized().rotated(Vector3.UP, 0.35)


## Resposta à defesa do lugar, antes de tudo o mais. INF = segue o costume.
func _responder() -> Vector3:
	if partida is Jornada and (partida as Jornada).atividades.masmorra.andando():
		return _na_masmorra((partida as Jornada).atividades.masmorra)
	return Vector3.INF


## Numa masmorra: bate no monte que tem à mão, e vai pôr a vela que leva, se ninguém o aperta.
func _na_masmorra(m: Masmorra) -> Vector3:
	var f := partida.frade as Frade
	if usa_fogo and m.agora is SalaDaCaseira and (m.agora as SalaDaCaseira).pede_fogo() != Vector3.INF and f.vida > f.vida_maxima * 0.25:
		var monte := (m.agora as SalaDaCaseira).pede_fogo()
		contagem["montes"] = int(contagem.get("montes", 0)) + 1
		var d := (monte - f.position) * Vector3(1, 0, 1)
		return d.normalized() if d.length() < 2.6 else _ate(monte)
	if usa_agua and m.agora is SalaDaCisterna and m.fase == Masmorra.Fase.SALA and f.vida > f.vida_maxima * 0.25:
		var para_a_agua := _do_almotace(f, m.agora as SalaDaCisterna)
		if para_a_agua != Vector3.INF:
			return para_a_agua
	if _aperto() or f.vida < f.vida_maxima * 0.4:
		return Vector3.INF
	var t := m.tranqueira(f.position, 9.0)
	if not t.is_empty():
		var onde := Palco.na_tranqueira(t, f.position)
		if onde.distance_to(f.position) > 1.5:
			return _ate(onde)
		_batendo = true
		return Vector3.ZERO
	if m.agora.fardos and m.fase == Masmorra.Fase.SALA:
		var candeia := m.agora.fardos.convida()
		if candeia == Vector3.INF and m.agora is SalaDoFogoAtras and abre_cedo >= 0 and partida.camponeses.filter(func(c: Campones) -> bool: return c.na_luta()).size() <= abre_cedo:
			var f_a := m.agora.fardos.por_abrir()
			if not f_a.is_empty() and not f_a["acesa"]:
				candeia = m.agora.fardos.candeia_de(f_a)
		if candeia != Vector3.INF and m.agora is SalaDosCurrais:
			candeia = _do_curral(m.agora as SalaDosCurrais)
		if candeia != Vector3.INF:  # ninguém de pé, e uma fila por abrir: anda contra a candeia
			return _para_a_candeia(f, candeia)
		var abre := m.agora.fardos.a_abrir()
		if abre != Vector3.INF:  # já arde: espera fora do círculo, do lado de cá
			return Vector3.BACK if f.position.z < abre.z + 3.2 and f.position.z > abre.z else Vector3.ZERO
	if m.agora.agua and m.fase == Masmorra.Fase.SALA:
		var roda := _da_agua(f, m.agora)
		if roda != Vector3.INF:
			return roda
	if m.agora is SalaDoCarro and not (m.agora as SalaDoCarro).chegou():  # anda com ele; quem o aperta vem ter com ele
		var s := m.agora as SalaDoCarro
		if f.position.distance_to(Regiao.em3(s.onde)) > float(s.regra["carro"]["junto_m"]) - 1.0:
			return _ate(Regiao.em3(s.onde))
	if m.agora is SalaDosToneis:  # fica junto do tonel; quem o aperta vem ter com ele
		var s := m.agora as SalaDosToneis
		var q := s.por_secar(f.position)
		if not q.is_empty() and f.position.distance_to(q["c"]) > float(s.regra["toneis"]["junto_m"]) - 0.6:
			return _ate(q["c"])
	if m.agora is SalaDasChaves and is_instance_valid((m.agora as SalaDasChaves).corredora):  # corta-lhe o caminho, não lhe corre atrás
		var s := m.agora as SalaDasChaves
		var d := f.distancia(s.corredora)
		if d > (f.ate_onde_bate() * 0.85 if f.atira() or f.lanca() else 1.5):
			return _ate(s.corredora.position.lerp(s.destino, 0.7 if d > 3.0 else 0.25))
	if usa_pipas and m.agora.pipas and m.agora is SalaDaAdega and (m.agora as SalaDaAdega).abre() and (m.agora as SalaDaAdega).chefe():
		var c := (m.agora as SalaDaAdega).chefe()
		var pp := m.agora.pipas
		for q in pp.paradas:  # há uma à mão, e ele está do outro lado dela: empurra-a
			var pipa := Regiao.em3(q["c"])
			if q["como"] != PipasDaMasmorra.Parada.DE_PE or f.position.distance_to(pipa) > 3.5 or pipa.distance_to(c.position) > 7.0 or pipa.distance_to(c.position) < 1.5:
				continue
			var para := (c.position - pipa).normalized()
			if f.position.distance_to(pipa) < 3.5 and (pipa - f.position).normalized().dot(para) > 0.97:
				return (pipa - f.position).normalized()
	if m.agora is SalaDasVelas and (m.agora as SalaDasVelas).velas.any(func(v: Dictionary) -> bool: return v["como"] == SalaDasVelas.Vela.NA_MAO):
		return _ate(m.alvo())
	return Vector3.INF


## Usa as rodas de propósito. Falso = só gira a que lhe abre o chão (para medir o que a água vale).
var usa_agua := true


## Na Cisterna: gira a roda que falta, e não fica a lutar com os pés na água. INF = segue o costume.
func _da_agua(f: Frade, s: SalaDaMasmorra) -> Vector3:
	var a := s.agua
	var roda := a.convida()
	if s is SalaDosBraseiros:
		roda = s.alvo() if (s as SalaDosBraseiros).pede_roda() else Vector3.INF
	elif s is SalaDasComportas and roda != Vector3.INF:
		roda = _da_comporta(a)
	if roda != Vector3.INF:
		return _para_a_candeia(f, roda)
	if usa_agua and a.molha(f.position) and partida.camponeses.any(func(c: Campones) -> bool: return c.na_luta()):  # sem luta atravessa-a: a sair e a entrar ficava ali para sempre
		var seco := _seco_mais_perto(f.position, a)
		if seco != Vector3.INF:
			return _ate(seco)
	return Vector3.INF


## Com o Almotacé (ou o Cravo) pronto a atolar: se está no seco de um tanque e há roda à mão, gira-a; senão põe-se do outro lado do tanque
## cheio, para ele o atravessar. INF = já está bem, ou ele já atolou: bate-se.
func _do_almotace(f: Frade, s: SalaDaCisterna) -> Vector3:
	var a := s.agua
	var c := s.chefe() if s.chefe() else s.o_par()
	if c == null or not c.na_luta():
		return Vector3.INF
	var seco := s.no_seco()
	if seco and a.pode(0) and s.roda_mais_perto().distance_to(f.position) < 4.5:
		contagem["rodas"] = int(contagem.get("rodas", 0)) + 1
		return _para_a_candeia(f, s.roda_mais_perto())
	if not a.pode_atolar(c) or a.molha(c.position) or a.muda():
		return Vector3.INF
	var cheio := a.tanques.find_custom(func(q: Dictionary) -> bool: return float(q["nivel"]) >= 0.5)
	if cheio < 0 or _atravessa(a, cheio, c.position, f.position) >= 1.6 and not a.molha(f.position):
		return Vector3.INF
	var caixa := (a.tanques[cheio]["caixa"] as Rect2).grow(0.8)
	var melhor := Vector3.INF
	for x: float in [caixa.position.x, caixa.get_center().x, caixa.end.x]:
		for y: float in [caixa.position.y, caixa.get_center().y, caixa.end.y]:
			var p := Vector3(x, 0, y)
			if partida.terreno.livre(p, 0.35) and not a.molha(p) and _atravessa(a, cheio, c.position, p) >= 1.6 and p.distance_to(c.position) > 2.5 and (melhor == Vector3.INF or p.distance_to(f.position) < melhor.distance_to(f.position)):
				melhor = p
	return _ate(melhor) if melhor != Vector3.INF else Vector3.INF


## Quantos metros desta linha passam por dentro deste tanque.
func _atravessa(a: AguaDaMasmorra, qual: int, de: Vector3, ate: Vector3) -> float:
	var caixa: Rect2 = a.tanques[qual]["caixa"]
	var n := maxi(ceili(de.distance_to(ate) / 0.25), 1)
	return range(n + 1).filter(func(k: int) -> bool: return caixa.has_point(Vector2(lerpf(de.x, ate.x, float(k) / n), lerpf(de.z, ate.z, float(k) / n)))).size() * de.distance_to(ate) / n


## As comportas que gira, por esta ordem, a contar de 0 de oeste para leste como na planta. Vazio = à sorte.
var comportas: Array = []


func _da_comporta(a: AguaDaMasmorra) -> Vector3:
	while comportas.size() < a.rodas.size():
		var q := _sorte.randi() % a.rodas.size()
		if q not in comportas:
			comportas.append(q)
	for q: int in comportas:
		if a.pode(a.rodas[q]["par"]):
			return Regiao.em3(a.rodas[q]["c"])
	return Vector3.INF


## Meio metro para lá da beira mais perto do raso onde ele está.
func _seco_mais_perto(de: Vector3, a: AguaDaMasmorra) -> Vector3:
	var melhor := Vector3.INF
	for q in a.tanques:
		var c := (q["caixa"] as Rect2).grow(0.7)
		if q["fundo"] or float(q["nivel"]) < 0.5 or not c.has_point(Vector2(de.x, de.z)):
			continue
		for p: Vector3 in [Vector3(c.position.x, 0, de.z), Vector3(c.end.x, 0, de.z), Vector3(de.x, 0, c.position.y), Vector3(de.x, 0, c.end.y)]:
			if partida.terreno.livre(p, 0.35) and (melhor == Vector3.INF or p.distance_to(de) < melhor.distance_to(de)):
				melhor = p
	return melhor


## Nas Costas: acende as filas mal limpa a gente da frente (ou com tantos ainda de pé), sem esperar pelo relógio. -1 = só quando não há ninguém.
var abre_cedo := -1
## Pega fogo ao monte onde a Caseira chama.
var usa_fogo := true


## Os currais que abre, por esta ordem. Vazio = à sorte.
var currais: Array = []


## O primeiro dos que escolheu que ainda não se abriu.
func _do_curral(s: SalaDosCurrais) -> Vector3:
	while currais.size() < 3:
		var q := _sorte.randi() % 3
		if q not in currais:
			currais.append(q)
	for q: int in currais:
		if not s.fardos.filas[s.currais[q]["fila"]]["acesa"]:
			return s.fardos.candeia_de(s.fardos.filas[s.currais[q]["fila"]])
	return Vector3.INF


func _para_a_candeia(f: Frade, candeia: Vector3) -> Vector3:
	var d := (candeia - f.position) * Vector3(1, 0, 1)
	return d.normalized() if d.length() < 2.2 else _ate(candeia + Vector3(0, 0, 1.2))


func _querer_beber() -> void:
	var f := partida.frade as Frade
	var calmo := partida.sossego_s() > 2.0
	if estrategia == "parado" or f.vida > f.vida_maxima * (BEBE_NO_SOSSEGO if calmo and f.pocoes > 1 else BEBE_COM):
		_pensa_beber = vagar * _sorte.randf_range(VAGAR_BEBER[0], VAGAR_BEBER[1])
		return
	_pensa_beber -= PENSA
	if _pensa_beber <= 0.0 and f.pode_beber():
		_pensa_beber = 1.0
		contagem["goles"] += 1
		apertar.call("beber")


func _esquivar_de(de: Campones, para: Vector3) -> void:
	if _vistos[de][2] and (partida.frade as Frade).pode_esquivar():
		_vistos[de][2] = false
		contagem["esquivas"] += 1
		mover.call(para)
		apertar.call("esquivar")


## A principal que ele levaria agora ("" = nenhuma): o Estilhaço ou a Corrente em quem está ao alcance, guardando a mana de outra habilidade
## que já podia sair. Com as duas na barra, a Corrente só sai quando há três ou mais por perto.
func _querer_principal(f: Frade) -> String:
	if _pensa_estilhaco > 0.0 or f.preso() or estrategia == "colher":
		return ""
	var alvo := _melhor_alvo()
	if alvo == null or alvo.coberto():
		return ""
	var guarda := 0.0
	for nome in f.habilidades:
		if nome not in PRINCIPAIS and float(f.recargas.get(nome, 0.0)) <= 3.0 and partida.contas() >= 2:
			guarda = maxf(guarda, float(f.regra_de(nome)["mana"]))
	for nome in PRINCIPAIS:
		if not f.pode_usar(nome):
			continue
		var h := f.regra_de(nome)
		if f.distancia(alvo) > float(h["alcance"]) - 0.5 or f.mana < float(h["mana"]) + minf(guarda, 40.0):
			continue
		if nome == "corrente" and "estilhaco" in f.habilidades and partida.camponeses.filter(func(c: Campones) -> bool: return c.na_luta() and f.distancia(c) < 6.0).size() < 3:
			continue
		return nome
	return ""


func _querer_habilidade() -> String:
	var f := partida.frade as Frade
	if _pensa_habilidade > 0.0 or f.preso() or estrategia == "colher":
		return ""
	var perto := partida.camponeses.filter(func(c: Campones) -> bool: return c.na_luta() and f.distancia(c) < 9.0)
	var chefe := perto.any(func(c: Campones) -> bool: return c.ficha.get("chefe", false))
	if perto.is_empty():
		return ""
	var dela := f.comando.heroi.ultimate()
	var junta := 7.5 if dela == "ossario_aberto" else 5.0  # a Besta chama-os; as velas ferem ao pé dele
	if dela != "" and f.pode_usar(dela) and f.vida > f.vida_maxima * 0.4 \
			and (perto.filter(func(c: Campones) -> bool: return f.distancia(c) < junta).size() >= 4 or perto.any(func(c: Campones) -> bool: return c.ficha.get("chefe", false) and f.distancia(c) < 5.0)):
		return dela
	var das_novas := _querer_frio_ou_brasa(f, perto, chefe)
	if das_novas != "":
		return das_novas
	if f.pode_usar("estalar") or f.pode_usar("cova_antiga"):
		var da_terra := _querer_estourar(f, perto, chefe)
		if da_terra != "":
			return da_terra
	if f.comando.heroi.tem("voto_procissao") and f.pode_usar("avancar") and partida.contas() >= 2:  # Procissão: aponta sempre que pode
		return "avancar"
	if f.pode_usar("cortejo") and f.vida > 45 and not _aperto() \
			and partida.corpos.filter(func(c: Corpo) -> bool: return c.usavel() and c.position.distance_to(f.position) < 7.0).size() >= 2:
		return "cortejo"
	if f.pode_usar("avancar") and partida.contas() >= 2 and (perto.size() >= 3 or chefe or partida.camponeses.any(_atira)):
		return "avancar"
	return ""


## Apagar com três ou mais a arder (com todos, se são menos); a Vela no começo da luta; o Sopro em quem está à frente, dois ou mais, ou um chefe.
func _querer_frio_ou_brasa(f: Frade, perto: Array, chefe: bool) -> String:
	if f.pode_usar("apagar"):
		var ardem := partida.quem_arde(f.regra_de("apagar"), f).size()
		if ardem >= mini(3, perto.size()):
			return "apagar"
	if f.pode_usar("vela_posta") and partida.comando_de(f).velas.size() < 2 and (perto.size() >= 2 or chefe) and f.distancia(_mais_perto()) < 7.0:
		return "vela_posta"
	if f.pode_usar("sopro"):
		var ate := float(f.regra_de("sopro")["alcance"])
		var pega := perto.filter(func(c: Campones) -> bool: return f.distancia(c) < ate - 0.6).size()
		if pega >= 2 or chefe and pega >= 1:
			return "sopro"
	return ""


## As velas ferem a 3,5 m: com elas acesas, ou prontas e um chefe à vista, chega-se. Quem já está perto dele não o faz andar.
func _para_as_velas(f: Frade) -> Campones:
	var dela := f.comando.heroi.ultimate()
	if dela == "" or f.vida < f.vida_maxima * 0.4:
		return null
	var acesas := f.comando.trevas.ativas()
	if not acesas and not f.pode_usar(dela):
		return null
	var melhor: Campones = null
	for c: Campones in partida.camponeses:
		var e_chefe: bool = c.ficha.get("chefe", false)
		if c.na_luta() and (acesas or e_chefe) and f.distancia(c) < 10.0 and (melhor == null or e_chefe or f.distancia(c) < f.distancia(melhor)):
			melhor = c
	return melhor if melhor and f.distancia(melhor) > 2.8 else null


## Estalar e Cova: estoura o corpo que pega dois (ou um, se são poucos); sem corpo, abre uma cova no meio deles.
func _querer_estourar(f: Frade, perto: Array, chefe: bool) -> String:
	var ha := false
	if "estalar" in f.habilidades:
		var h := f.regra_de("estalar")
		for c in partida.corpos:
			if not c.usavel() or c.position.distance_to(f.position) > float(h["corpo_a_ate_m"]):
				continue
			ha = true
			var pega := perto.filter(func(q: Campones) -> bool: return q.position.distance_to(c.position) <= float(h["raio"])).size()
			if pega >= mini(2, perto.size()) and f.pode_usar("estalar") and f.vida > 20:
				return "estalar"
	return "cova_antiga" if not ha and f.pode_usar("cova_antiga") and f.vida > 20 and (perto.size() >= 2 or chefe) else ""


func _apertar(acao: String) -> void:
	if _apertou > 0.0:
		return
	_apertou = 0.6
	contagem[{"erguer": "erguidos", "colher": "colhidos"}[acao]] += 1
	apertar.call(acao)


## Golpe visto há tempo de reagir, vindo para cima do Venâncio, que ainda não acertou.
func _perigo() -> Campones:
	for c: Campones in _vistos:
		var visto: Array = _vistos[c]
		if _em_linha(c):
			if visto[1] and visto[0] >= REACAO and c.vivo() and _no_risco(c):
				return c
			continue
		if visto[1] and visto[0] >= REACAO and c.vivo() and partida.frade.distancia(c) < c.alcance + 0.4 \
				and c.ator.tempo < float(c.ator.ficha["impactos"]["attack"]) and c.no_cone(partida.frade, 0.3):
			return c
	return null


func _em_linha(c: Campones) -> bool:
	return c.estado == Campones.Estado.INVESTE or c.ficha.has("tiro") or c.ficha.has("estocada")


func _no_risco(c: Campones) -> bool:
	if c.estado == Campones.Estado.INVESTE:
		var i := partida.frade.position - c.position
		return i.dot(c.global_basis.z) > 0.0 and absf(i.dot(c.global_basis.x)) < float(partida.regras["investida"]["meia_largura"]) + 0.5
	var r: Dictionary = c.ficha.get("tiro", c.ficha.get("estocada"))
	var v := partida.frade.position - c.position
	var voa := 0.4 if c.ficha.has("tiro") else 0.0  # a flecha ainda está no ar
	return c.ator.tempo < float(c.ator.ficha["impactos"]["attack"]) + voa and v.dot(c.global_basis.z) > 0.0 \
			and v.dot(c.global_basis.z) < float(r.get("ate", c.alcance)) + 0.4 and absf(v.dot(c.global_basis.x)) < float(r["meia_largura"]) + 0.5


## Quem já aprendeu procura quem atira.
func _atira(c: Campones) -> bool:
	return vagar < 1.5 and c.ficha.has("tiro") and c.na_luta() and partida.frade.distancia(c) < 9.0


## Alguém pode atingi-lo durante uma ação longa?
func _aperto() -> bool:
	var perto := 0
	for c: Campones in partida.camponeses:
		if c.acordado() and partida.frade.distancia(c) < 2.6 and partida.vez.alvo_de(c) == partida.frade:
			perto += 1
	return perto > 0


func _melhor_alvo() -> Campones:
	var melhor: Campones = null
	var nota := INF
	for c: Campones in partida.camponeses:
		if c.estado == Campones.Estado.ENTRA or not _serve(c):
			continue
		var n := partida.frade.distancia(c) - (2.0 if c.descoberto() else 0.0) - (0.8 if c.vida < c.vida_maxima else 0.0)
		# machado no alto vindo para cá: não entra na frente
		if c.dano >= 10 and c.golpeando() and not c.descoberto() and c.ator.tempo < 0.6:
			n += 2.0
		if _atira(c):
			n -= 3.0
		if _leva_a_chave(c):
			n -= 5.0
		if n < nota:
			nota = n
			melhor = c
	return melhor


func _leva_a_chave(c: Campones) -> bool:
	if not partida is Jornada:
		return false
	var s := (partida as Jornada).atividades.masmorra.agora
	return s is SalaDasChaves and (s as SalaDasChaves).corredora == c


## Quem dorme atrás de uma fila por abrir não se ataca: primeiro abre-se.
func _serve(c: Campones) -> bool:
	var tapa := _tapa()
	return tapa == null or not tapa.esconde(c)


func _mais_perto() -> Campones:
	var melhor: Campones = null
	for c: Campones in partida.camponeses:
		if melhor == null or partida.frade.distancia(c) < partida.frade.distancia(melhor):
			melhor = c
	return melhor


func _cabe() -> bool:
	return partida.contas() < partida.contas_maximas


## [corpo, "erguer"|"colher"] ou [null, ""].
func _querer_corpo() -> Array:
	var f := partida.frade as Frade
	var cabe := _cabe()
	var melhor: Corpo = null
	for c in partida.corpos:
		if c.usavel() and f.position.distance_to(c.position) < 7.0 and (melhor == null \
				or f.position.distance_to(c.position) < f.position.distance_to(melhor.position)):
			melhor = c
	if melhor == null or not Frade.corpo_no_botao():  # eles erguem-se sozinhos; basta ficar perto
		return [null, ""]
	if f.comando.heroi.tem("voto_procissao"):  # Procissão: eles se erguem sozinhos; basta ficar perto
		return [null, ""]
	if f.comando.heroi.tem("voto_pira") and partida.camponeses.any(func(c: Campones) -> bool: return c.na_luta() and f.distancia(c) < 9.0):
		# Pira: em luta, o corpo é para estourar, a não ser que a mana falte; no sossego, ergue e colhe como os outros
		return [melhor, "colher"] if f.mana < 20.0 else [null, ""]
	match estrategia:
		"erguer":
			return [melhor, "erguer"] if cabe and (partida.contas() <= partida.contas_maximas - 3 or not partida.camponeses.any(func(c: Campones) -> bool: return c.na_luta() and f.distancia(c) < 5.0)) else [null, ""]
		"colher":
			return [melhor, "colher"] if f.mana < f.mana_maxima - 8.0 else [null, ""]
	# misturar: com luta em volta, só repõe o exército quando ele encolheu e só recolhe quando a mana falta
	var calmo := not partida.camponeses.any(func(c: Campones) -> bool: return c.na_luta() and f.distancia(c) < 5.0)
	if cabe and (calmo or partida.contas() <= partida.contas_maximas - 3):
		return [melhor, "erguer"]
	if f.mana < (80.0 if calmo else 25.0):
		return [melhor, "colher"]
	return [null, ""]


func _seguir() -> Vector3:
	if _pensa_caminho > 0.0:
		return Vector3.ZERO
	var alvo := partida.proximo_destino()
	return _ate(alvo) if alvo != Vector3.INF else Vector3.ZERO


func _ate(ponto: Vector3) -> Vector3:
	var d := partida.terreno.rumo(partida.frade.position, ponto) - partida.frade.position
	d.y = 0.0
	return d.normalized() if d.length() > 0.2 else Vector3.ZERO
