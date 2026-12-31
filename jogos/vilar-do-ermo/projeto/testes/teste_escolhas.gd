extends CasoDeJornada
## Cada uma das 91 escolhas, com ela e sem ela: `m_<id>` mede o que ela promete, e ESPERA diz [sem, com]. Escolha sem medida, ou que mede o
## mesmo dos dois lados, falha.

const ESPERA := {
	"golpe_mana": [10.0, 13.0], "golpe_forte": [100, 110], "golpe_protege": [[0.0, 0.0], [6.0, 0.0]], "golpe_critico": [0.0, 4.0],
	"golpe_que_abre": [[false, false, false], [false, true, true]], "golpe_que_ceifa": [[0, 0], [3, 0]], "golpe_que_manda": [[0.0, false, false], [20.0, true, true]],
	"estilhaco_que_volta": [1, 2], "estilhaco_fura": [[4, 0.6], [5, 0.81]], "estilhaco_barato": [25.0, 23.0], "estilhaco_fundo": [1.0, 2.0],
	"estilhaco_em_leque": [[1, 1.3, 4], [3, 0.676, 3]], "estilhaco_que_crava": [false, true], "estilhaco_de_gelo": [["", "", true], ["lentidao", "congelamento", false]],
	"corrente_longa": [4, 5], "corrente_de_frente": [[1.0, 0.75], [1.25, 0.75]], "corrente_barata": [25.0, 23.0], "corrente_nos_pes": [0, 4],
	"corrente_que_volta": [0.0, 8.0], "corrente_no_osso": [[1, 0], [2, 0]], "corrente_presa": [1.0, 1.45],
	"erguer_larga": [0.0, 0.5], "erguer_junto": [[100, 100], [80, 100]], "erguer_cura": [0, 2], "erguer_teimosos": [0, 1],
	"mortos_de_gelo": [["", false], ["frio", false]], "mortos_de_brasa": [["", 0.0], ["fogo", 0.55]], "mortos_depressa": [[1.0, 1.0], [1.38, 0.75]],
	"avancar_dura": [4.0, 5.0], "avancar_protege": [100, 70], "avancar_marca": [[0.0, 0.0], [30.0, 30.0]], "avancar_quedas": [0.0, 3.0],
	"cerco": [[false, false, 0], [false, true, 2]], "carga": [[1.0, 4.0], [2.5, 2.4]], "roda": [[100, false], [50, true]],
	"cortejo_longe": [[7.0, 2], [10.0, 4]], "cortejo_barato": [50.0, 25.0], "cortejo_dura": [12.0, 20.0], "cortejo_escudo": [0.0, 8.0],
	"cortejo_curto": [[30.0, 3], [16.5, 2]], "cortejo_de_guerra": [[false, 0.0], [true, 40.0]], "despedida": [0.0, 0.5],
	"estouro_largo": [[3.0, 4], [3.3, 5]], "estouro_seco": [[1.0, 1.0], [1.3, 1.0]], "estalar_corpo": [0, 1], "estalar_mana": [[0.0, 0.0], [0.0, 9.0]],
	"estouro_que_prende": [[1.0, 0.0], [0.75, 1.5]], "estouro_duplo": [[1.0, 0.0], [0.74, 0.74]], "estouro_de_brasa": [[false, false], [true, true]],
	"cova_cede": [1.0, 1.2], "cova_lama": [0.0, 0.4], "cova_depressa": [[1.0, 12.0], [2.0, 10.0]], "cova_longe": [[3.5, 0.0], [5.0, 4.0]],
	"cova_de_dois": [[1, 1], [1, 2]], "cova_que_ergue": [[0, 0.0], [1, 10.0]], "cova_que_prende": [0.0, 1.5],
	"sopro_alcance": [5.0, 7.0], "sopro_de_perto": [[1.0, 1.0], [1.35, 1.0]], "sopro_efeito": [[3.0, 1.0], [5.0, 1.4]], "sopro_que_colhe": [0.0, 10.0],
	"geada": [0.0, 1.2], "sopro_longo": [[5.0, 0.7, 22.0], [8.0, 0.9, 28.6]], "sopro_de_brasa": [["lentidao", 22.0], ["queimadura", 29.7]],
	"vela_longe": [[6.0, 7.0], [9.0, 7.7]], "vela_acende": [0, 2], "vela_que_cai": [0.0, 14.0], "vela_guarda": [[0.0, 0.0], [8.0, 0.0]],
	"vela_de_sete": [[1.0, 8.0], [0.5, 4.8]], "vela_que_anda": [[false, false], [true, true]], "vela_de_gelo": [["queimadura", false], ["lentidao", true]],
	"apagar_muitos": [1.0, 1.4], "apagar_um": [[1.0, 1.0], [1.7, 1.0]], "apagar_mana": [30.0, 70.0], "apagar_fumo": [[false, 0.0], [true, 0.3]],
	"apagar_em_corrente": [[false, false], [true, false]], "apagar_e_guardar": [[0.0, 0.0, 24.0], [6.0, 6.0, 12.0]], "apagar_feridas": [[0, 0.0], [1, 8.0]],
	"trevas_largas": [[3.5, 4], [5.0, 5]], "trevas_guardam": [0.0, 25.0], "trevas_mana": [0.0, 10.0], "trevas_fecho": [50.0, 75.0], "trevas_lentas": [7, 10],
	"trevas_por_ele": [50.0, 71.0], "trevas_no_livro": [false, true],
	"besta_larga": [[3.0, 4], [3.7, 5]], "besta_guarda": [0.0, 25.0], "besta_mana": [0.0, 10.0], "besta_dura": [12.0, 16.0],
	"besta_que_abraca": [1.5, 4.0], "besta_que_desaba": [0.0, 60.0], "besta_da_porta": [[true, 1.0], [false, 2.0]],
}

var f: Frade
var forca := 1.0


func _preparar(habilidade: String) -> void:
	await _abrir()
	_exercito(0)
	_sem_gente()
	f = j.frade as Frade
	f.comando.bebe_sozinho = 0
	f.set_process(false)
	j.heroi.nivel = 12
	j.heroi.nos = {}
	if Arvore.de_graca(habilidade) == 0 and Arvore.item(habilidade)["tipo"] != "molde":
		j.heroi.nos[habilidade] = 1


## Cena limpa, ele no mesmo sítio, cheio de mana, sem sorte.
func _limpa() -> void:
	for c: Campones in j.camponeses.duplicate():
		j.camponeses.erase(c)
		c.queue_free()
	for l: Lacaio in j.lacaios.duplicate():
		j.lacaios.erase(l)
		l.queue_free()
	for c: Corpo in j.corpos.duplicate():
		j.corpos.erase(c)
		c.queue_free()
	for n in j.get_children():
		if n is LaminaFria:
			n.free()
	j._a_erguer.clear()
	j._daqui_a_pouco.clear()
	j._correntes.clear()
	var c := f.comando
	c.trevas.largar()
	if c.besta:
		c.besta.free()
		c.besta = null
	c.apagar_o_chao()
	c.esperas = {"ergue": INF}
	c._estouros.clear()
	c.mana_devolvida._passou.clear()
	c.lume_s = 0.0
	c.animo_s = 0.0
	c.foco = null
	c.mandado = null
	c.ordem = {"resta": 0.0, "ponto": Vector3.ZERO, "alvo": null, "raio": 0.0, "dano_pct": 0.0, "velocidade": 1.0, "habilidade": "", "carga": 0.0, "vez": int(c.ordem["vez"])}
	c.contas_maximas = 7
	c.valeram.clear()
	for b: Balde in [c.critico, c.critico_dos_lacaios, c.critico_nos_feridos]:
		b._borda = INF
	f.ator.soltar()
	f.recargas.clear()
	f._protege_s = 0.0
	f._ceifas_s = 0.0
	f._seguidos = 0
	f.escudo = 0.0
	f._escudo_s = 0.0
	f.velas_acesas = 0
	f.position = Regiao.em3(j.regiao.inicio) + Vector3(2.5, 0, 0)
	f.olhar_para(f.position + Vector3(0, 0, 5))
	j.heroi.mudou.emit()
	f.habilidades.assign(j.heroi.habilidades().keys().filter(func(q: String) -> bool: return Arvore.existe(q)))
	f.vida = f.vida_maxima
	f.mana = f.mana_maxima
	forca = f.comando.habilidade_em(null, 1000.0, false) / 1000.0
	await _passos(2)


func _a(d: Vector3, tipo := "cepo") -> Campones:
	var c := _boneco(tipo, f.position + d)
	c.position = f.position + d
	c.vida_maxima = 90000
	c.vida = 90000
	return c


func _um_lacaio(d: Vector3, solto := true) -> Lacaio:
	j.nascer_do_marco(f.position + d)
	var l: Lacaio = j.lacaios[-1]
	await _ate(func() -> bool: return l.pronto)
	l.position = f.position + d
	l.set_physics_process(solto)
	return l


func _um_corpo(d: Vector3) -> Corpo:
	var c := j._corpo_antigo(f.position + d, f.comando)
	c.position = f.position + d
	return c


## O que lhe tiraram, em vezes `base` de uma habilidade dele.
func _tirou(c: Campones, base := 1.0) -> float:
	return snappedf((90000 - c.vida) / (base * forca), 0.01)


func _perto(a: Variant, b: Variant) -> bool:
	if a is Array and b is Array:
		return a.size() == b.size() and range(a.size()).all(func(i: int) -> bool: return _perto(a[i], b[i]))
	if a is float or b is float:
		return absf(float(a) - float(b)) <= maxf(absf(float(b)) * 0.04, 0.021)
	return a == b


func _mede(habilidade: String) -> void:
	await _preparar(habilidade)
	for id in Arvore.escolhas(habilidade):
		if not has_method("m_" + id) or not ESPERA.has(id):
			confere(false, "%s não tem medida" % id)
			continue
		confere(ESPERA[id][0] != ESPERA[id][1], "%s promete o mesmo dos dois lados" % id)
		for com in 2:
			for e in Arvore.escolhas(habilidade):
				j.heroi.nos.erase(e)
			if com == 1:
				j.heroi.nos[id] = 1
			await _limpa()
			var deu: Variant = await call("m_" + id)
			confere(_perto(deu, ESPERA[id][com]), "%s, %s ela: %s, esperado %s" % [id, ["sem", "com"][com], deu, ESPERA[id][com]])
	await _fechar()


func teste_golpe() -> void:
	await _mede("golpe")

func teste_estilhaco() -> void:
	await _mede("estilhaco")

func teste_corrente() -> void:
	await _mede("corrente")

func teste_erguer() -> void:
	await _mede("erguer")

func teste_avancar() -> void:
	await _mede("avancar")

func teste_cortejo() -> void:
	await _mede("cortejo")

func teste_estalar() -> void:
	await _mede("estalar")

func teste_cova() -> void:
	await _mede("cova_antiga")

func teste_sopro() -> void:
	await _mede("sopro")

func teste_vela() -> void:
	await _mede("vela_posta")

func teste_apagar() -> void:
	await _mede("apagar")

func teste_trevas() -> void:
	await _mede("oficio_de_trevas")

func teste_besta() -> void:
	await _mede("ossario_aberto")


# --- golpe ---

func m_golpe_mana() -> float:
	f.mana = 0.0
	f.golpe_pegou(_a(Vector3(0, 0, 2)))
	return f.mana / (float(j.heroi.arma()["mana"]) * j.heroi.vezes("geracao_de_mana_pct")) * 10.0

func m_golpe_forte() -> int:
	return roundi(f.comando.golpe_em(null, 1000.0, false) / (15.0 * 1000.0 * (1.0 + 0.0)) / _base_do_golpe() * 100.0)

func _base_do_golpe() -> float:
	return Conta.fechar(1.0, j.heroi.fontes("dano_pct").filter(func(q: Dictionary) -> bool: return q["de"] != "caminho"))

func m_golpe_protege() -> Array:
	var a := _a(Vector3(0, 0, 2))
	f.golpe_pegou(a)
	await _passos(2)
	var logo := j.heroi.soma("reducao_dano_pct")
	await _passos(3 * 60 + 5)
	return [logo, j.heroi.soma("reducao_dano_pct")]

func m_golpe_critico() -> float:
	return j.heroi.chance_de_critico() - 100.0 * 0.0 - _critico_de_base()

func _critico_de_base() -> float:
	return float(Dados.tabela("combate")["critico"]["chance_base_pct"]) + Conta.soma(j.heroi.fontes("critico_chance_pct").filter(func(q: Dictionary) -> bool: return q["de"] != "arvore"))

func m_golpe_que_abre() -> Array:
	var a := _a(Vector3(0, 0, 2))
	var b := _a(Vector3(1, 0, 2))
	for q: Campones in [a, a, a, b, a, a, a]:  # bater noutro zera a conta
		f.golpe_pegou(q)
	var cedo := a.leva_mais_pct() > 0.0
	f.golpe_pegou(a)
	var chefe := _a(Vector3(-1, 0, 2), "domingos")
	for i in 4:
		f.golpe_pegou(chefe)
	return [cedo, a.leva_mais_pct() > 0.0, chefe.leva_mais_pct() > 0.0]

func m_golpe_que_ceifa() -> Array:
	for i in 4:
		_a(Vector3(i - 2, 0, 4), "restolha").apanhar(999999, f)
	var foi := roundi(f._ceifas * float(j.heroi.muda("golpe_que_ceifa").get("ritmo_pct", 0.0)) / 5.0)
	_a(Vector3(0, 0, 14), "restolha").apanhar(999999, f)
	await _passos(5 * 60 + 5)
	return [foi, f._ceifas]

func m_golpe_que_manda() -> Array:
	var l := await _um_lacaio(Vector3(0, 0, 1))
	_a(Vector3(1.5, 0, 1))
	var a := _a(Vector3(0, 0, 9))
	f.golpe_pegou(a)
	l._reve = 0.0
	await _passos(2)
	return [a.marca_pct(), l.alvo == a, a.provocado > 1.0]


# --- estilhaço ---

func m_estilhaco_que_volta() -> int:
	var a := _a(Vector3(0, 0, 3))
	var n := [0]
	var conta := func(_o: Vector3, _r: Vector3) -> void: n[0] += 1
	Eventos.estilhaco_pegou.connect(conta)
	j.lancar_estilhaco(f, f.regra_de("estilhaco"), false)
	await _passos(70)
	Eventos.estilhaco_pegou.disconnect(conta)
	confere(a.vida < 90000, "não pegou")
	return n[0]

func m_estilhaco_fura() -> Array:
	return [int(f.regra_de("estilhaco")["atravessa"]), float(f.regra_de("estilhaco")["largura"])]

func m_estilhaco_barato() -> float:
	return float(f.regra_de("estilhaco")["mana"])

func m_estilhaco_fundo() -> float:
	var a := _a(Vector3(0, 0, 3))
	j.lancar_estilhaco(f, f.regra_de("estilhaco"), false)
	await _ate(func() -> bool: return a.vida < 90000, 2.0)
	var feridas: Array = a.estados.tem["fere"]["feridas"]
	return float(feridas[0][0]) * float(Dados.tabela("elementos")["estados"]["sangramento"]["dura_s"]) / float(Dados.tabela("elementos")["estados"]["sangramento"]["parte"]) / (90000 - a.vida)

func m_estilhaco_em_leque() -> Array:
	var n := [0]
	var conta := func(_l: Node3D) -> void: n[0] += 1
	Eventos.estilhaco_saiu.connect(conta)
	_a(Vector3(0, 0, 3))
	f._comecar_habilidade("estilhaco")
	await _ate(func() -> bool: return n[0] > 0, 2.0)
	Eventos.estilhaco_saiu.disconnect(conta)
	return [n[0], float(f.regra_de("estilhaco")["dano_vezes"]), int(f.regra_de("estilhaco")["atravessa"])]

func m_estilhaco_que_crava() -> bool:
	var a := _a(Vector3(0, 0, 3))
	j.lancar_estilhaco(f, f.regra_de("estilhaco"), false)
	await _ate(func() -> bool: return a.vida < 90000, 2.0)
	return a.tem_lasca()

func m_estilhaco_de_gelo() -> Array:
	var a := _a(Vector3(0, 0, 3))
	var ficou: Array = []
	var sangrou := false
	for i in 2:
		var antes := a.vida
		j.lancar_estilhaco(f, f.regra_de("estilhaco"), false)
		await _ate(func() -> bool: return a.vida < antes, 2.0)
		ficou.append("congelamento" if a.congelado() else ("lentidao" if a.estados.esta("lentidao") else ""))
		sangrou = sangrou or a.estados.esta("sangramento")
	return ficou + [sangrou]


# --- corrente ---

func _solta() -> void:
	j.soltar_corrente(f.regra_de("corrente"), f, false)
	await _passos(40)

## Seis em fila de lado, a 3 m uns dos outros: só saltando.
func _fila(n: int) -> Array[Campones]:
	var saida: Array[Campones] = []
	for i in n:
		saida.append(_a(Vector3(3.0 * i, 0, 3)))
	return saida

func m_corrente_longa() -> int:
	var todos := _fila(6)
	await _solta()
	return todos.filter(func(c: Campones) -> bool: return c.vida < 90000).size()

func m_corrente_de_frente() -> Array:
	var todos := _fila(3)
	await _solta()
	var um := 15.0 * 1.35 * Estados.vezes("raio", "cepo")
	return [_tirou(todos[0], um), _tirou(todos[1], um)]

func m_corrente_barata() -> float:
	return float(f.regra_de("corrente")["mana"])

func m_corrente_nos_pes() -> int:
	var todos := _fila(5)
	await _solta()
	return todos.filter(func(c: Campones) -> bool: return c.estados.esta("lentidao")).size()

func m_corrente_que_volta() -> float:
	_fila(5)
	await _solta()
	return f.escudo * 100.0 / f.vida_maxima

## Um a 3 m e outro a 9 m, com um lacaio no meio: só por ele lá chega, e não o fere.
func m_corrente_no_osso() -> Array:
	var a := _a(Vector3(0, 0, 3))
	var b := _a(Vector3(0, 0, 11))
	var l := await _um_lacaio(Vector3(0, 0, 7), false)
	await _solta()
	return [int(a.vida < 90000) + int(b.vida < 90000), l.vida_maxima - l.vida]

func m_corrente_presa() -> float:
	var a := _a(Vector3(0, 0, 3))
	await _solta()
	return _tirou(a, 15.0 * 1.35 * Estados.vezes("raio", "cepo"))


# --- os mortos ---

func _bate(l: Lacaio, em: Campones) -> void:
	l.olhar_para(em.global_position)
	l._golpe_no_ponto()

func m_erguer_larga() -> float:
	var l := await _um_lacaio(Vector3(0, 0, 4), false)
	var a := _a(Vector3(0, 0, 5))
	var b := _a(Vector3(1.0, 0, 5.8))
	for i in 20:
		_bate(l, a)
	return snappedf((90000 - b.vida) / float(90000 - a.vida), 0.1)

func m_erguer_junto() -> Array:
	var saida: Array = []
	for d: float in [2.0, 6.0]:
		var l := await _um_lacaio(Vector3(0, 0, d))
		l._mede_s = 0.0
		l._pensar(0.01)
		saida.append(l._medir(100, null))
	return saida

func m_erguer_cura() -> int:
	f.vida = 20
	var l := await _um_lacaio(Vector3(0, 0, 4), false)
	for i in 5:
		_a(Vector3(i, 0, 5), "restolha").apanhar(999999, l, "", "lacaio")
	return roundi((f.vida - 20) * 100.0 / f.vida_maxima)

func m_erguer_teimosos() -> int:
	var a := await _um_lacaio(Vector3(0, 0, 4), false)
	var b := await _um_lacaio(Vector3(1, 0, 4), false)
	a.apanhar(99999, null)
	b.apanhar(99999, null)
	await _passos(130)
	return j.lacaios.size()

func m_mortos_de_gelo() -> Array:
	var l := await _um_lacaio(Vector3(0, 0, 4), false)
	var a := _a(Vector3(0, 0, 5))
	for i in 4:
		_bate(l, a)
	confere(a.estados.esta("lentidao") == (a.ultimo_elemento == "frio"), "atrasa")
	return [a.ultimo_elemento, a.congelado()]

func m_mortos_de_brasa() -> Array:
	var l := await _um_lacaio(Vector3(0, 0, 4), false)
	var a := _a(Vector3(0, 0, 5))
	l._por_o_elemento(a, l.elemento(), 100)
	_bate(l, a)
	return [a.ultimo_elemento, a.estados.golpe_da_queima() / 100.0]

func m_mortos_depressa() -> Array:
	var l := await _um_lacaio(Vector3(0, 0, 4))
	await _passos(2)
	return [l.ritmo_ataque / float(l._r["ritmo_ataque"]), l.vida_maxima / Conta.fechar(float(l._r["vida"]), j.heroi.fontes("lacaio_vida_pct").filter(func(q: Dictionary) -> bool: return q["de"] != "caminho"))]


# --- avançar ---

func _manda(alvo: Campones) -> void:
	j.mandar_avancar(alvo.position, alvo, f.regra_de("avancar"), f)

func m_avancar_dura() -> float:
	return float(f.regra_de("avancar")["dura_s"])

func m_avancar_protege() -> int:
	var l := await _um_lacaio(Vector3(0, 0, 9), false)
	_manda(_a(Vector3(0, 0, 9)))
	return l._medir(100, null)

func m_avancar_marca() -> Array:
	var a := _a(Vector3(0, 0, 6), "restolha")
	var b := _a(Vector3(1.5, 0, 6), "restolha")
	_manda(a)
	await _passos(2)
	var antes := a.marca_pct()
	a.apanhar(999999, f)
	await _passos(2)
	return [antes, b.marca_pct()]

func m_avancar_quedas() -> float:
	_manda(_a(Vector3(0, 0, 6)))
	var antes := float(f.comando.ordem["resta"])
	for i in 8:
		_a(Vector3(i - 4, 0, 5), "restolha").apanhar(999999, f)
	return float(f.comando.ordem["resta"]) - antes

func m_cerco() -> Array:
	var a := _a(Vector3(0, 0, 9))
	var ao_lado := [_a(Vector3(1.0, 0, 9.4)), _a(Vector3(-1.0, 0, 9.4)), _a(Vector3(0, 0, 10.2))]
	var l := await _um_lacaio(Vector3(0, 0, 2), false)
	_manda(a)
	await _passos(3)
	var cedo := a.provocado > 0.0
	l.position = a.position + Vector3(0, 0, -1)
	await _passos(3)
	for i in 6:
		_bate(l, a)
	return [cedo, a.provocado > 2.0, ao_lado.filter(func(c: Campones) -> bool: return c.vida < 90000).size()]

func m_carga() -> Array:
	var l := await _um_lacaio(Vector3(0, 0, 4), false)
	var a := _a(Vector3(0, 0, 5))
	_manda(a)
	var golpes: Array[float] = []
	for i in 2:
		var antes := a.vida
		var soma := 0
		_bate(l, a)
		soma = antes - a.vida
		golpes.append(float(soma))
	return [snappedf(golpes[0] / golpes[1], 0.5), float(f.regra_de("avancar")["dura_s"])]

func m_roda() -> Array:
	var l := await _um_lacaio(Vector3(0, 0, 9), false)
	var a := _a(Vector3(0, 0, 2.2))
	_manda(a)
	await _passos(3)
	return [l._medir(100, null), a.estados.esta("lentidao")]


# --- cortejo ---

func m_cortejo_longe() -> Array:
	return [float(f.regra_de("cortejo")["raio"]), int(f.regra_de("cortejo")["extras_maximos"])]

func m_cortejo_barato() -> float:
	return float(f.regra_de("cortejo")["mana"])

func m_cortejo_dura() -> float:
	return float(f.regra_de("cortejo")["extra_dura_s"])

func m_cortejo_escudo() -> float:
	for i in 2:
		_um_corpo(Vector3(i, 0, 3))
	j.erguer_cortejo(f.regra_de("cortejo"), f)
	return f.escudo * 100.0 / f.vida_maxima

func m_cortejo_curto() -> Array:
	for i in 3:
		_um_corpo(Vector3(i, 0, 3))
	j.erguer_cortejo(f.regra_de("cortejo"), f)
	return [float(f.regra_de("cortejo")["recarga_s"]), j.lacaios.size()]

func m_cortejo_de_guerra() -> Array:
	var pode := f.pode_usar("cortejo")
	j.erguer_cortejo(f.regra_de("cortejo"), f)
	return [pode, f.comando.animo_pct if f.comando.animo_s > 7.0 else 0.0]

func m_despedida() -> float:
	var a := _a(Vector3(0, 0, 9))
	f.comando.contas_maximas = 0
	_um_corpo(Vector3(0, 0, 3))
	j.erguer_cortejo(f.regra_de("cortejo"), f)
	var l: Lacaio = j.lacaios[0]
	await _ate(func() -> bool: return l.pronto)
	l.position = a.position + Vector3(1, 0, 0)
	l.set_physics_process(false)
	var antes := a.vida
	l.dura = 0.0
	l._pensar(0.01)
	return (antes - a.vida) / (12.0 * forca)


# --- estalar ---

func _estala() -> void:
	j.estalar_corpo(f.regra_de("estalar"), f)

func m_estouro_largo() -> Array:
	_um_corpo(Vector3(0, 0, 4))
	var todos: Array[Campones] = []
	for i in 6:
		todos.append(_a(Vector3(0.3 * i, 0, 4)))
	_estala()
	return [float(f.regra_de("estalar")["raio"]), todos.filter(func(c: Campones) -> bool: return _tirou(c, 12.0) > 0.5).size()]

func m_estouro_seco() -> Array:
	_um_corpo(Vector3(0, 0, 4))
	var a := _a(Vector3(1.0, 0, 4))
	var b := _a(Vector3(2.5, 0, 4))
	_estala()
	return [_tirou(a, 12.0), _tirou(b, 12.0)]

func m_estalar_corpo() -> int:
	for i in 2:
		_um_corpo(Vector3(0, 0, 4))
		_estala()
	await _passos(70)
	return j.lacaios.size()

func m_estalar_mana() -> Array:
	var saida: Array = []
	for quantos: int in [2, 3]:
		for c: Campones in j.camponeses.duplicate():
			c.position += Vector3(0, 0, 30)
		f.mana = 0.0
		f.comando.novo_golpe()
		_um_corpo(Vector3(0, 0, 4))
		for i in quantos:
			_a(Vector3(i, 0, 4))
		_estala()
		saida.append(f.mana)
	return saida

func m_estouro_que_prende() -> Array:
	_um_corpo(Vector3(0, 0, 4))
	var a := _a(Vector3(1.0, 0, 4))
	_estala()
	return [_tirou(a, 12.0), a.estados.resta("atordoamento")]

func m_estouro_duplo() -> Array:
	_um_corpo(Vector3(0, 0, 4))
	var a := _a(Vector3(1.0, 0, 4))
	var saiu := _a(Vector3(-1.0, 0, 4))
	_estala()
	var um := _tirou(a, 12.0)
	var dele := saiu.vida
	saiu.position.z += 8.0
	await _passos(45)
	igual(saiu.vida, dele, "quem saiu não leva o segundo")
	return [um, _tirou(a, 12.0) - um]

func m_estouro_de_brasa() -> Array:
	_um_corpo(Vector3(0, 0, 4))
	var todos: Array[Campones] = []
	for i in 6:
		todos.append(_a(Vector3(0.3 * i, 0, 4)))
	_estala()
	var arde: Array = todos.map(func(c: Campones) -> bool: return c.estados.esta("queimadura") and c.estados.resto_da_queima() > 2.0)
	return [arde[0], arde[5]]


# --- cova ---

func _cova(onde := Vector3(0, 0, 5)) -> void:
	j.abrir_cova(f.position + onde, f.regra_de("cova_antiga"), f)

func m_cova_cede() -> float:
	var a := _a(Vector3(2, 0, 5))
	_cova()
	_um_corpo(Vector3(2, 0, 5))
	_estala()
	return _tirou(a, 12.0)

func m_cova_lama() -> float:
	var a := _a(Vector3(2, 0, 5))
	_cova()
	return 1.0 - a.estados.passo_vezes()

func m_cova_depressa() -> Array:
	f._comecar_habilidade("cova_antiga")
	return [f.ator.ritmo / float(j.heroi.habilidades()["cova_antiga"]["ritmo"]), float(f.regra_de("cova_antiga")["recarga_s"])]

func m_cova_longe() -> Array:
	var a := _a(Vector3(3, 0, 5))
	_cova()
	await _passos(30)
	return [float(f.regra_de("cova_antiga")["puxa_m"]), _tirou(a, 1.0)]

func m_cova_de_dois() -> Array:
	f.comando.esperas["ergue"] = INF
	_cova()
	var logo := j.corpos.size()
	await _passos(125)
	return [logo, j.corpos.size()]

func m_cova_que_ergue() -> Array:
	f.comando.contas_maximas = 0
	_cova()
	await _passos(125)
	return [j.lacaios.size(), snappedf(j.lacaios[0].dura, 1.0) if not j.lacaios.is_empty() else 0.0]

func m_cova_que_prende() -> float:
	var a := _a(Vector3(2, 0, 5))
	_cova()
	return a.estados.resta("atordoamento")


# --- sopro ---

func _sopra() -> void:
	j.soprar(f.regra_de("sopro"), f)

func m_sopro_alcance() -> float:
	return float(f.regra_de("sopro")["alcance"])

func m_sopro_de_perto() -> Array:
	var a := _a(Vector3(0, 0, 2))
	var b := _a(Vector3(0, 0, 4))
	_sopra()
	var um := 22.0 * Estados.vezes("frio", "cepo", "sopro")
	return [_tirou(a, um), _tirou(b, um)]

func m_sopro_efeito() -> Array:
	var a := _a(Vector3(0, 0, 3))
	_sopra()
	var lento := a.estados.resta("lentidao")
	_sopra()
	return [lento, a.estados.resta("congelamento")]

func m_sopro_que_colhe() -> float:
	f.mana = 0.0
	_um_corpo(Vector3(0, 0, 3))
	_sopra()
	return f.mana

func m_geada() -> float:
	var a := _a(Vector3(0, 0, 3))
	_sopra()
	return a.estados.resta("congelamento")

func m_sopro_longo() -> Array:
	var r := f.regra_de("sopro")
	return [float(r["alcance"]), float(r["cone"]), float(r["dano"])]

func m_sopro_de_brasa() -> Array:
	var a := _a(Vector3(0, 0, 3))
	_sopra()
	return [a.estados.ids()[0], float(f.regra_de("sopro")["dano"])]


# --- vela ---

func _crava(d: Vector3) -> VelaPosta:
	j.por_vela(f.position + d, f.regra_de("vela_posta"), f)
	return f.comando.velas[-1]

func m_vela_longe() -> Array:
	return [float(f.regra_de("vela_posta")["raio_m"]), float(f.regra_de("vela_posta")["dano"])]

func m_vela_acende() -> int:
	var perto := [_a(Vector3(1, 0, 3)), _a(Vector3(-1, 0, 3)), _a(Vector3(0, 0, 6.5))]
	_crava(Vector3(0, 0, 3))
	return perto.filter(func(c: Campones) -> bool: return c.vida < 90000 and c.estados.esta("queimadura")).size()

func m_vela_que_cai() -> float:
	var v := _crava(Vector3(0, 0, 3))
	var a := _a(Vector3(2, 0, 3))
	j._tombar(v, f.comando)
	return _tirou(a, Estados.vezes("fogo", "cepo", "vela_posta"))

func m_vela_guarda() -> Array:
	_crava(Vector3(0, 0, 2))
	_crava(Vector3(0, 0, 3))
	await _passos(2)
	var perto := j.heroi.soma("reducao_dano_pct")
	f.position += Vector3(0, 0, -5)
	await _passos(2)
	return [perto, j.heroi.soma("reducao_dano_pct")]

func m_vela_de_sete() -> Array:
	return [float(f.regra_de("vela_posta")["a_cada_s"]), float(f.regra_de("vela_posta")["dura_s"])]

func m_vela_que_anda() -> Array:
	var a := await _um_lacaio(Vector3(0, 0, 3), false)
	var b := await _um_lacaio(Vector3(1, 0, 3), false)
	a.vida += 5
	var v := _crava(Vector3(0, 0, 2))
	var com_ele := v.nas_costas == a
	a.apanhar(99999, null)
	await _passos(3)
	return [com_ele, v.nas_costas == b]

func m_vela_de_gelo() -> Array:
	var a := _a(Vector3(0, 0, 4))
	var r := f.regra_de("vela_posta")
	j._chamuscar(f.comando, a, r, float(r["dano"]))
	var um: String = a.estados.ids()[0]
	j._chamuscar(f.comando, a, r, float(r["dano"]))
	return [um, a.congelado()]


# --- apagar ---

func _acende(n: int, golpe := 100) -> Array[Campones]:
	var saida: Array[Campones] = []
	for i in n:
		var c := _a(Vector3(i - 2, 0, 4))
		c.por_estado("queimadura", golpe, f)
		saida.append(c)
	return saida

## O que um Apagar tira a cada um dos `n` que ardem, em vezes o que tiraria sem escolha nenhuma.
func _apaga(n: int) -> float:
	var todos := _acende(n)
	var a := todos[0]
	var v := Estados.vezes("fogo", "cepo", "apagar")
	var certo := 8.0 * forca * v + a.estados.resto_da_queima()
	var antes := a.vida
	j.apagar_todos(f.regra_de("apagar"), f)
	for c in todos:
		c.position += Vector3(0, 0, 40)
	return (antes - a.vida) / certo

func m_apagar_muitos() -> float:
	return _apaga(6)

func m_apagar_um() -> Array:
	return [_apaga(1), _apaga(2)]

func m_apagar_mana() -> float:
	f.mana = 0.0
	_apaga(5)
	return f.mana

func m_apagar_fumo() -> Array:
	var c := _a(Vector3(0, 0, 4), "restolha")
	c._imune_tropeco = 0.0
	c.por_estado("queimadura", 100, f)
	j.apagar_todos(f.regra_de("apagar"), f)
	return [c.estados.esta("lentidao"), 1.0 - c.estados.passo_vezes()]

func m_apagar_em_corrente() -> Array:
	var todos := _acende(2)
	var viz := _a(Vector3(-3.5, 0, 4))
	j.apagar_todos(f.regra_de("apagar"), f)
	return [viz.estados.esta("queimadura"), todos.any(func(c: Campones) -> bool: return c.estados.esta("queimadura"))]

func m_apagar_e_guardar() -> Array:
	f.mana = 0.0
	_apaga(3)
	var ganhou := f.mana
	var mais := (f.comando.golpe_em(null, 1000.0, false) / float(roundi(Conta.fechar(15000.0, j.heroi.fontes("dano_pct")))) - 1.0) * 100.0
	await _passos(2)
	return [snappedf(mais, 0.1), j.heroi.soma("reducao_dano_pct"), ganhou]

func m_apagar_feridas() -> Array:
	var c := _a(Vector3(0, 0, 4))
	c.sangrar(200, f)
	f.mana = 0.0
	var n := j.apagar_todos(f.regra_de("apagar"), f)
	confere(n == 0 or not c.estados.esta("sangramento"), "a ferida fecha")
	return [n, f.mana]


# --- trevas ---

func m_trevas_largas() -> Array:
	var todos: Array[Campones] = []
	for i in 6:
		todos.append(_a(Vector3(0.3 * i, 0, 1)))
	f.comando.trevas.acender(f.regra_de("oficio_de_trevas"), f)
	j._ferir_com_a_vela(f.comando, {"raio": float(f.comando.trevas.regra["raio_m"]), "dano": 100.0, "estado": ""})
	return [float(f.regra_de("oficio_de_trevas")["raio_m"]), todos.filter(func(c: Campones) -> bool: return _tirou(c, 100.0) > 0.5).size()]

func m_trevas_guardam() -> float:
	f.comando.trevas.acender(f.regra_de("oficio_de_trevas"), f)
	await _passos(2)
	return j.heroi.soma("reducao_dano_pct")

func m_trevas_mana() -> float:
	f.mana = 0.0
	f.comando.trevas.acender(f.regra_de("oficio_de_trevas"), f)
	j._passo_das_trevas(f.comando, 1.0)
	return f.mana

func m_trevas_fecho() -> float:
	return float(f.regra_de("oficio_de_trevas")["ultima"]["dano"])

func m_trevas_lentas() -> int:
	return int(f.regra_de("oficio_de_trevas")["velas"])

func m_trevas_por_ele() -> float:
	var t := f.comando.trevas
	t.acender(f.regra_de("oficio_de_trevas"), f)
	for i in 3:
		t.caiu_um()
	t.acesas = 1
	return float(t.passo(1.0)["dano"])

func m_trevas_no_livro() -> bool:
	var a := _a(Vector3(0, 0, 6))
	f.comando.trevas.acender(f.regra_de("oficio_de_trevas"), f)
	return a.nao_ve(f)


# --- a Besta do Ossário ---

func _a_besta() -> Besta:
	j.erguer_a_besta(f.regra_de("ossario_aberto"), f)
	f.comando.besta.set_physics_process(false)
	return f.comando.besta

func _pisa(b: Besta) -> void:
	b.pisadas += 1
	j.besta_pisou(b, b.centro(), 0)

func m_besta_larga() -> Array:
	var b := _a_besta()
	var todos: Array[Campones] = []
	for i in 7:
		todos.append(_a(b.centro() - f.position + Vector3(0.3 * i - 0.9, 0, 0)))
	_pisa(b)
	return [float(b.regra["raio_m"]), todos.filter(func(c: Campones) -> bool: return _tirou(c, 20.0) > 0.5).size()]

func m_besta_guarda() -> float:
	_a_besta()
	await _passos(2)
	return j.heroi.soma("reducao_dano_pct")

func m_besta_mana() -> float:
	var b := _a_besta()
	_a(b.centro() - f.position)
	f.mana = 0.0
	_pisa(b)
	return f.mana

func m_besta_dura() -> float:
	return _a_besta().resta

func m_besta_que_abraca() -> float:
	var b := _a_besta()
	var c := _a(b.centro() - f.position)
	_pisa(b)
	return c.estados.resta("atordoamento")

func m_besta_que_desaba() -> float:
	var b := _a_besta()
	var c := _a(b.global_position + b.global_basis.z * 5.0 - f.position)
	j.besta_desabou(b)
	return _tirou(c)

func m_besta_da_porta() -> Array:
	var b := _a_besta()
	return [b.velocidade > 0.0, b.vida_maxima / (float(Dados.tabela("regras")["lacaio"]["vida"]) * j.heroi.vezes("lacaio_vida_pct") * 6.0)]
