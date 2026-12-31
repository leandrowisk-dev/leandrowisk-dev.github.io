class_name Horda
extends RefCounted
## O que faz de vários grupos uma horda (`dados/horda.json`): quantos cabem de pé, acordar em cadeia, os anéis de quem cerca e a
## gente que sai do mato fora da estrada. A `Jornada` dá-lhe o passo; o que é de um bando só continua no `Bando`.

var luta: Luta
var mundo: EstadoDoMundo
var ritmo: RitmoDaHorda
## Celular a medir o ritmo; nos testes o teto não mexe.
var a_medir := false
## O bando que saiu do mato e ainda anda por aí.
var do_mato: Bando
var _d: Dictionary = Dados.tabela("horda")
## {bando, falta}: vizinhos que ouviram e ainda não acordaram.
var _a_acordar: Array[Dictionary] = []
var _contados: Array[Bando] = []
var _chamados := 0
var _olha := 0.0
var _anda_so := 0.0
var _vem_em := -1.0
var _de_onde := 0.0
var _antes := Vector3.INF
var _quantos_do_mato := 0
var _sorte := RandomNumberGenerator.new()


func _init(da_luta: Luta, o_mundo: EstadoDoMundo) -> void:
	luta = da_luta
	mundo = o_mundo
	_sorte.seed = hash(["horda", luta.sorte.seed])  # sorteio próprio: não mexe no das lutas
	ritmo = RitmoDaHorda.new(_d["ritmo_automatico"], _d["tetos"]["degraus"], int(_d["tetos"]["comeca_com"]))


## Quantos de pé cabem agora. O pico é só dos eventos e das atividades.
func teto(em_atividade: bool) -> int:
	return int(_d["tetos"]["em_atividade"][str(ritmo.teto())]) if em_atividade else ritmo.teto()


func passo(quem: Lutador, delta: float, sem_luta: float, bandos: Callable, pode_vir_do_mato: bool) -> void:
	if a_medir and sem_luta > float(_d["acordar"]["sossego_s"]):
		ritmo.entre_bandos()
	_olha -= delta
	if _olha <= 0.0:
		_olha = float(_d["cerco"]["a_cada_s"])
		_cercar()
		_ouvir(bandos.call(), sem_luta)
	for a in _a_acordar.duplicate():
		a["falta"] = float(a["falta"]) - delta
		if float(a["falta"]) <= 0.0:
			_a_acordar.erase(a)
			_acordar(a["bando"])
	_passo_do_mato(quem, delta, sem_luta, pode_vir_do_mato, bandos)


## Um quadro desenhado, para o ritmo automático.
func quadro(us: int) -> void:
	if a_medir:
		ritmo.quadro(us, luta.camponeses.size())


# --- acordar em cadeia ---

func _ouvir(bandos: Array[Bando], sem_luta: float) -> void:
	if sem_luta > float(_d["acordar"]["sossego_s"]):
		_chamados = 0
		_contados.clear()
	for b in bandos:
		if b.fase != Bando.Fase.ACORDADO or b in _contados:
			continue
		_contados.append(b)
		if b.chama_vizinhos:
			_chamar_vizinhos(b, bandos)


func _chamar_vizinhos(de: Bando, bandos: Array[Bando]) -> void:
	var r: Dictionary = _d["acordar"]
	for b in bandos:
		if _chamados >= int(r["no_maximo"]):
			return
		if b == de or not b.ouve_vizinhos() or _a_acordar.any(func(a: Dictionary) -> bool: return a["bando"] == b):
			continue
		if de.metros_ate(b) <= float(r["chama_a_m"]):
			_chamados += 1
			_a_acordar.append({"bando": b, "falta": float(r["demora_s"])})


func _acordar(b: Bando) -> void:
	if b.fase == Bando.Fase.DORMINDO:
		b.perceber(true)
	elif b.fase == Bando.Fase.LONGE and b.restam() > 0:
		b.despertar(true)


# --- os anéis ---

## Quem espera a vez fica em rodas à volta do herói, os mais perto por dentro. Pouca gente não precisa disto.
func _cercar() -> void:
	var r: Dictionary = _d["cerco"]
	var aneis: Array = r["aneis"]
	for h in luta.herois():
		var a_volta: Array[Campones] = []
		for c: Campones in luta.camponeses:
			if c.na_luta() and luta.heroi_perto(c.position) == h:
				a_volta.append(c)
		var poucos := a_volta.size() < int(r["desde"])
		if not poucos:
			a_volta.sort_custom(func(a: Campones, b: Campones) -> bool: return a.position.distance_squared_to(h.position) < b.position.distance_squared_to(h.position))
		var i := 0
		var neste := 0
		for c in a_volta:
			c.anel = 0.0 if poucos else float(aneis[i][0])
			neste += 1
			if neste >= int(aneis[i][1]) and i < aneis.size() - 1:
				i += 1
				neste = 0


# --- gente do mato ---

## Fora da estrada, andando sem luta: ouve-se o mato e daí a pouco vem gente, da frente.
func _passo_do_mato(f: Lutador, delta: float, sem_luta: float, pode: bool, bandos: Callable) -> void:
	var r: Dictionary = _d["mato"]
	var andou := _antes != Vector3.INF and f.position.distance_to(_antes) > 0.01
	var para := f.position - _antes if andou else f.global_basis.z
	_antes = f.position
	if do_mato:
		do_mato.passo(delta, sem_luta)
		if do_mato.fase == Bando.Fase.VENCIDO or do_mato.fase == Bando.Fase.LONGE or do_mato.vivos.is_empty() and sem_luta > 6.0:
			largar_o_mato()
		elif do_mato.vivos.all(func(c: Campones) -> bool: return c.distancia(f) > float(r["desiste_a_m"])) and not do_mato.vivos.is_empty():
			largar_o_mato()
		_anda_so = 0.0
		return
	if not r["ligado"] or f.vida < f.vida_maxima * float(r["vida_minima"]):
		_anda_so = 0.0
		_vem_em = -1.0
		return
	if not pode:  # atravessar a estrada não apaga o que já andou
		_vem_em = -1.0
		return
	if _vem_em >= 0.0:
		_vem_em -= delta
		if _vem_em <= 0.0:
			_vem_em = -1.0
			_anda_so = 0.0
			_sair_do_mato(f)
		return
	if sem_luta < 0.5:
		_anda_so = 0.0
	elif andou:
		_anda_so += delta
	if _anda_so < float(r["andou_s"]):
		return
	for b: Bando in bandos.call():
		if b.fase == Bando.Fase.DORMINDO and b.posto.distance_to(f.position) < float(r["longe_de_bando_m"]):
			return  # já há quem ele vá encontrar
	para.y = 0.0
	_de_onde = Vector3.FORWARD.signed_angle_to(para.normalized(), Vector3.UP) + deg_to_rad(_sorte.randf_range(-1.0, 1.0) * float(r["a_frente_graus"]))
	_vem_em = float(r["aviso_s"])
	Eventos.mato_mexeu.emit(f.position + Vector3.FORWARD.rotated(Vector3.UP, _de_onde) * float(r["vem_de_m"]))


func _sair_do_mato(f: Lutador) -> void:
	var r: Dictionary = _d["mato"]
	var nome := Bando.sortear_de(_sorte, r["receitas"])
	var receita: Dictionary = r[nome] if r.has(nome) else _d["receitas"][nome]
	_quantos_do_mato += 1
	var vezes := luta.gente_no_campo()
	do_mato = Bando.novo(luta, "mato_%d" % _quantos_do_mato, Vector2(f.position.x, f.position.z), mundo.conquistas())
	do_mato.formar(Bando.de_receita(receita, _sorte, do_mato.forca, roundi(_sorte.randi_range(int(r["quantos"][0]), int(r["quantos"][1])) * vezes)), _sorte)
	do_mato.repartir_o_premio(float(r["premio_de"]) * vezes)
	do_mato.onda_de(_de_onde, float(r["vem_de_m"]))
	do_mato.despertar(true)


## Ficou para trás, caiu ou o herói mudou de sítio.
func largar_o_mato() -> void:
	if do_mato:
		do_mato.dormir_de_novo()
	do_mato = null
	_anda_so = 0.0


## O herói morreu ou viajou: nada disto vem com ele.
func esquecer() -> void:
	largar_o_mato()
	_a_acordar.clear()
	_contados.clear()
	_chamados = 0
	_vem_em = -1.0
	_antes = Vector3.INF
