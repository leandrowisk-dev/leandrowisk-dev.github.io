class_name SonsDoJogo
extends Node
## Qual aviso toca qual som. Trocar o som não mexe em regra nenhuma.
## O que é de todos (luta, vila, telas, prêmios) está aqui, em ferro, madeira, couro, cera e fogo. O que é de uma classe está na ficha
## dela, em `sons`: aqui só se diz o nome do acontecimento (`_da_classe`). Um nome destes que a ficha não traz não toca nada; os de
## `_de_quem_joga` têm um som de todos para quem não trouxer o seu.

const PASSO_A_CADA := 0.95

var frade: Lutador
var _andou := 0.0
var _velas := 7
var _acesas_na_arma := 0
var _golpes := 0
var _cansaco := 0.0
var _ultimo_golpe := 0.0
## Quando cada som repetido pode tocar de novo: com 15 pessoas brigando, só os do jogador ficam na frente.
var _de_novo: Dictionary = {}
var _onde := Vector3.ZERO
## O lugar cujo ambiente está a soar.
var _ambiente := ""


## Uma função solta que não usa `self` não é deste nó, é do roteiro: sem isto ficava a ouvir depois de ele sair, e cada vez que a cena
## se refaz (hoje só nos testes e no robô) somava mais um som a cada acontecimento.
func _exit_tree() -> void:
	_por_ambiente(null)
	for sinal: Dictionary in Eventos.get_signal_list():
		for l: Dictionary in Eventos.get_signal_connection_list(sinal["name"]):
			var ouve: Callable = l["callable"]
			if ouve.get_object() == get_script():
				Eventos.disconnect(sinal["name"], ouve)


func _ready() -> void:
	add_child(MusicaDoJogo.new())
	Eventos.golpe_no_ar.connect(func(q: Node3D) -> void:
		if not ArcoDoGolpe.varre(q):  # o ar do que varre soa com a lâmina, logo antes do acerto
			_de_quem_joga("golpe_no_ar", "golpe_ar", -6.0))
	Eventos.golpe_varreu.connect(func(_q: Node3D) -> void: _de_quem_joga("golpe_no_ar", "golpe_ar", -6.0))
	Eventos.golpe_acertou.connect(_acerto)
	Eventos.golpe_no_chao.connect(func(_o: Vector3) -> void: _espacado("pa", -9.0, 0.1))
	Eventos.golpe_na_lamina_presa.connect(func(_o: Vector3) -> void: Som.tocar("golpe_grave", 1.0))
	Eventos.golpe_na_guarda.connect(func(_o: Vector3) -> void: _espacado("machado_preso", -3.0, 0.2))
	Eventos.lamina_presa.connect(func(_o: Vector3) -> void: Som.tocar("machado_preso", -4.0))
	Eventos.personagem_morreu.connect(_queda)
	Eventos.critico.connect(func(_a: Node3D) -> void: _de_quem_joga("critico", "critico", -3.0, 0.12))
	_ligar_a_classe()
	Eventos.estado_pegou.connect(func(a: Node3D, e: String) -> void:
		if e == "lentidao" and a is Campones and (a as Campones).agua_s > 0.0:
			return  # a água renova-a quatro vezes por segundo a cada um: era pedrisco sem parar, e o pedrisco é aviso
		_espacado(DO_ESTADO[e], -6.0, 0.15))
	Eventos.agarrou.connect(func(_a: Node3D) -> void: Som.tocar("tenaz", -2.0))
	Eventos.risco_anunciado.connect(func(q: Node3D, _de: float, _ate: float, _m: float, _t: float, _s: float) -> void:
		if (q as Lutador).ator.ficha.has("soltos"):
			Som.tocar("arco", -5.0))
	Eventos.investida_anunciada.connect(func(q: Node3D) -> void:
		Som.tocar("alerta", -1.0)
		_de_quem_bate(q, "corre"))
	Eventos.golpe_anunciado.connect(func(q: Node3D, _a: float, _c: float, s: float) -> void: _de_quem_bate(q, "arma", s))
	Eventos.flecha_saiu.connect(func(_f: Node3D) -> void: Som.tocar("flecha", -2.0))
	Eventos.pa_varreu.connect(func(_o: Vector3) -> void: Som.tocar("pa", -2.0))
	Eventos.pediu_ajuda.connect(func(_q: Node3D) -> void:
		Som.tocar("tenaz", 0.0)
		Som.tocar("alerta", -3.0))
	Eventos.habilidade_pronta.connect(func(n: String) -> void:
		if Classe.e_suprema(n):
			_de_quem_joga("suprema_pronta", "acende", -2.0)
		else:
			Som.tocar("pronta", -12.0, 0.0))
	Eventos.trevas_calaram.connect(func(s: float) -> void: Som.silencio(s))
	Eventos.gelo_partiu.connect(func(_o: Vector3, _r: float) -> void: _espacado("gelo_parte", 0.0, 0.06))
	Eventos.bebeu.connect(func(_q: Node3D, _c: int) -> void: Som.tocar("beber", -3.0, 0.03))
	Eventos.esquivou.connect(func(_q: Node3D) -> void: Som.tocar("sopro", -5.0))
	Eventos.recusou.connect(func(_a: String) -> void: Som.tocar("recusa", 0.0))
	Eventos.grupo_percebeu.connect(func(_id: String) -> void: Som.tocar("alerta", -7.0))
	Eventos.tranqueira_abriu.connect(func(_id: String) -> void: Som.tocar("lenha", -2.0))
	Eventos.venceu.connect(func(_r: Dictionary) -> void: Som.tocar("vitoria", -3.0, 0.0))
	Eventos.vale_tomado.connect(func() -> void: Som.tocar("vitoria", -3.0, 0.0))
	Eventos.lugar_caiu.connect(func(_l: String) -> void: Som.tocar("vitoria", -3.0, 0.0))
	Eventos.quarteirao_caiu.connect(func(_l: String, _q: int) -> void: Som.tocar("tomado", -2.0, 0.0))
	Eventos.tranqueira_ferida.connect(func(_i: String, _o: Vector3, _p: float) -> void: _espacado("machado_preso", -9.0, 0.22))
	Eventos.sino_tocou.connect(func(_o: Vector3) -> void: Som.tocar("sino_rebate", -2.0, 0.0))
	Eventos.ordem_anunciada.connect(func(_q: Node3D, _r: float, _s: float) -> void: Som.tocar("alerta", -2.0))
	Eventos.nome_anunciado.connect(func(_q: Node3D, _r: float, _s: float) -> void: Som.tocar("reza", -3.0, 0.03))
	Eventos.cura_anunciada.connect(func(_q: Node3D, _r: float, _s: float) -> void: Som.tocar("reza", -4.0, 0.03))
	Eventos.curou.connect(func(_q: Array[Node3D]) -> void: _espacado("cura", -12.0, 0.2))
	Eventos.onda_entrou.connect(func(_i: String, _o: Vector3) -> void: _espacado("gente", -3.0, 0.8))
	Eventos.mato_mexeu.connect(func(_o: Vector3) -> void: Som.tocar("mato", 0.0, 0.03))
	Eventos.bando_sem_mando.connect(func(_o: Vector3) -> void: Som.tocar("espanto", -1.0))
	Eventos.nome_soltou.connect(func(_o: Vector3) -> void: Som.tocar("espanto", -2.0))
	Eventos.osso_do_marco.connect(func(_o: Vector3) -> void: _espacado("pedra_cai", -8.0, 0.2))
	Eventos.patio_abriu.connect(func(quem: String) -> void:
		if quem == "bau":
			Som.tocar("bau", -4.0, 0.03))
	Eventos.nivel_subiu.connect(func(_n: int) -> void: Som.tocar("nivel", -1.0, 0.0))
	Eventos.item_caiu.connect(func(i: Dictionary, _o: Vector3) -> void: Som.tocar(DA_QUEDA[i["raridade"]][0], DA_QUEDA[i["raridade"]][1], 0.0))
	Eventos.area_anunciada.connect(func(_n: int, que: String, _o: Vector3, _r: float, _a: float, _s: float) -> void: _espacado("sopro" if que == "brasa" else "ferro", -3.0, 0.15))
	Eventos.area_rebentou.connect(func(_o: Vector3, _r: float) -> void: _espacado("estouro", -7.0, 0.1))
	Eventos.muro_subiu.connect(func(_o: Vector3) -> void: Som.tocar("lenha", 0.0))
	Eventos.elite_chegou.connect(func(_q: Node3D) -> void: _espacado("corno", -13.0, 2.0))
	Eventos.item_pego.connect(func(_i: Dictionary, cabe: bool) -> void: Som.tocar("vestir" if cabe else "recusa", -7.0))
	Eventos.mensageira_correu.connect(func(_q: Node3D) -> void: Som.tocar("grito", -1.0))
	Eventos.ferro_batendo.connect(func(_q: Node3D, _s: float) -> void: Som.tocar("ferro", -7.0))
	Eventos.ferro_tocou.connect(func(_o: Vector3) -> void: Som.tocar("ferro", 1.0, 0.0))
	Eventos.faixa_acesa.connect(func(_f: Dictionary, _s: float) -> void: Som.tocar("grito_da_linha", -1.0, 0.03))
	Eventos.laminas_presas.connect(func(_n: int, _o: Vector3) -> void: Som.tocar("machado_preso", 1.0))
	Eventos.linha_abriu.connect(func(_p: String, _o: Vector3) -> void: Som.tocar("espanto", 0.0))
	Eventos.trincos_bateram.connect(func(_o: Vector3) -> void: Som.tocar("trincos", 1.0, 0.0))
	Eventos.carro_caiu.connect(func(_o: Vector3) -> void: Som.tocar("lenha", 1.0))
	Eventos.no_lugar.connect(_no_lugar)
	Eventos.no_patio_soou.connect(func(som: String, onde: Vector3) -> void:
		if is_instance_valid(frade):  # mais longe, mais baixo
			Som.tocar(som, -2.0 - 1.6 * onde.distance_to(frade.global_position), 0.03))
	Eventos.evento_avisou.connect(func(_i: String) -> void: Som.tocar("evento", 0.0, 0.0))
	Eventos.evento_comecou.connect(func(id: String) -> void: Som.tocar(NO_EVENTO[id][0], NO_EVENTO[id][1], 0.0))
	Eventos.evento_andou.connect(func(_i: String, que: String) -> void:
		if NO_EVENTO.has(que):
			Som.tocar(NO_EVENTO[que][0], NO_EVENTO[que][1], 0.0))
	Eventos.evento_acabou.connect(func(_i: String, como: String) -> void:
		if como != "feito":
			Som.tocar("sopro", -6.0, 0.0))
	Eventos.nomes_soltos.connect(func(_o: Vector3, _n: int) -> void: _espacado("espanto", -11.0, 0.3))
	Eventos.fome_encheu.connect(func() -> void: Som.tocar("acende", 0.0, 0.0, 0.7))
	Eventos.evento_pedido.connect(func(_i: String) -> void: Som.tocar("acende", 1.0, 0.0, 0.8))
	Eventos.ondas_onda.connect(func(n: int, de: int) -> void:
		Som.tocar("corno" if n <= de else "sino_rebate", 0.0, 0.0, 0.9 if n <= de else 0.7))
	Eventos.ondas_onda_acabou.connect(func(_n: int, _a: int, _o: Vector3) -> void: Som.tocar("tomado", 1.0, 0.0, 0.85))
	Eventos.ondas_venceu.connect(func(_o: Vector3, _d: int, _a: int) -> void:
		Som.tocar("estouro", -2.0, 0.0, 0.8)
		Som.tocar("vitoria", -2.0, 0.0))
	Eventos.almas_mudaram.connect(func(_t: int, mais: int, _o: Vector3) -> void:
		if mais > 0:
			_espacado("pronta", -7.0, 0.12))
	Eventos.ondas_oferta.connect(func(_i: String) -> void: Som.tocar("aviso", 0.0))
	Eventos.lugar_usado.connect(func(_n: String, _p: String) -> void: Som.tocar("achado", -2.0, 0.0))
	Eventos.noticia.connect(func(_t: String) -> void: Som.tocar("aviso", -7.0))
	Eventos.perdeu.connect(func(_q: String) -> void: Som.tocar("derrota", -3.0, 0.0))


## Quanto mais rara, mais longo, mais grave e mais alto: sabe-se sem olhar o que caiu.
const DA_QUEDA := {"comum": ["peca", -11.0], "magico": ["peca_magica", -7.0], "raro": ["peca_rara", -4.0], "lendario": ["peca_lendaria", 0.0]}
const DO_ESTADO := {"lentidao": "pedrisco", "queimadura": "sopro", "atordoamento": "pa", "vulneravel": "golpe_grave", "sangramento": "flecha", "congelamento": "gelo_fecha"}
const NO_LUGAR := {"cova_acende": ["acende", -5.0], "cova_certa": ["pronta", -1.0], "cova_errada": ["recusa", 0.0], "vem_gente": ["alerta", -3.0], "laje": ["machado_preso", -6.0],
	"laje_solta": ["recusa", -3.0], "porta_abre": ["pedra_arrasta", 0.0], "porta_fecha": ["pedra_arrasta", -2.0], "vela_apaga": ["sopro", 0.0], "vela_acende": ["acende", -7.0],
	"acordou": ["grito", -2.0], "pedra_avisa": ["pedrisco", -3.0], "pedra_cai": ["pedra_cai", 1.0], "veio_quebra": ["lenha", 0.0], "monte_apanha": ["machado_preso", -9.0], "monte_quebra": ["lenha", 1.0], "comporta": ["lenha", -2.0], "tonel_seco": ["pronta", 0.0], "chave_vem": ["corno", -4.0], "chave_cai": ["pronta", 1.0], "pipa_treme": ["machado_preso", -7.0], "pipa_avisa": ["pedrisco", -1.0], "pipa_rola": ["pedrisco", 1.0], "pipa_rebenta": ["lenha", 1.0], "fardo_acende": ["acende", 0.0], "fardo_corre": ["sopro", -11.0], "fardo_arde": ["sopro", 0.0], "fardo_cinza": ["lenha", -10.0], "caseira_vai": ["grito", -3.0], "caseira_chama": ["corno", -3.0], "carro_anda": ["mo_passa", -9.0], "faixa_avisa": ["pedrisco", -1.0], "faixa_arde": ["sopro", 1.0], "marca_passa": ["mo_passa", -5.0],
	"atola": ["atola", 0.0], "fogo_na_agua": ["braseiro_apaga", -9.0, 1.5],
	"roda_gira": ["comporta", -3.0], "mare_avisa": ["mare_avisa", 0.0], "agua_sobe": ["agua_sobe", -4.0], "agua_desce": ["agua_desce", -7.0], "fundo_abre": ["pedra_arrasta", -4.0], "roda_para": ["machado_preso", -12.0], "braseiro_acende": ["braseiro_acende", -3.0], "braseiro_chia": ["braseiro_apaga", -11.0, 1.25], "braseiro_apaga": ["braseiro_apaga", -1.0],
	"compasso_certo": ["pronta", 0.0], "compasso_errado": ["recusa", -2.0]}
## Estes ouvem-se de onde vêm: a água que enche ao pé dele fala mais alto do que a que vaza do outro lado. Por metro a mais do que 1.
const DE_ONDE_VEM: Array[String] = ["agua_sobe", "agua_desce"]
const MENOS_DB_POR_M := 1.0
const MENOS_NO_MAXIMO_DB := 9.0
## Quem tem golpe com som seu: ao armar (o som acaba quando a pancada cai, `s` de gravado), ao correr, e quando pega. De resto, o de todos.
const DE_QUEM := {
	"almotace": {"arma": {"som": "balanca", "db": -1.0, "s": 0.72}, "corre": {"som": "ferro_corre", "db": 0.0}, "pega": {"som": "golpe_grave", "db": -6.0, "tom": 1.15}},
	"cravo": {"arma": {"som": "tenaz_abre", "db": -3.0}, "pega": {"som": "malho", "db": -9.0, "tom": 0.7}},
}
## O ar de um lugar inteiro, enquanto ele lá estiver.
const AMBIENTE := {"cisterna": ["ambiente_cisterna", 0.0]}
const AMBIENTE_ENTRA_S := 2.0


const NO_EVENTO := {"transbordo": ["evento", 1.0], "nevoeiro": ["mo_passa", 1.0], "onda": ["alerta", -1.0], "cacada": ["corno", 0.0], "cacada_caiu": ["tomado", 0.0],
	"cova": ["acende", 1.0], "bate": ["mo_passa", -1.0], "achou": ["pronta", 0.0]}


func _no_lugar(que: String, onde: Vector3) -> void:
	if not NO_LUGAR.has(que):
		return
	var s: Array = NO_LUGAR[que]
	var menos := 0.0
	if que in DE_ONDE_VEM and is_instance_valid(frade):
		menos = clampf((onde.distance_to(frade.position) - 1.0) * MENOS_DB_POR_M, 0.0, MENOS_NO_MAXIMO_DB)
	_espacado(s[0], float(s[1]) - menos, 0.05, 0.0, float(s[2]) if s.size() > 2 else 1.0, que)  # dois iguais no mesmo instante são um


## O som que é só deste inimigo, se tiver. `em_s` = quanto falta para o golpe cair.
func _de_quem_bate(q: Node3D, quando: String, em_s := 0.0) -> void:
	var c := q as Campones
	var s: Dictionary = DE_QUEM.get(c.tipo, {}).get(quando, {}) if c else {}
	if s.is_empty():
		return
	var tom := float(s.get("tom", 1.0))
	if s.has("s") and em_s > 0.0:
		tom = clampf(float(s["s"]) / em_s, 0.75, 1.3)
	_espacado(s["som"], s["db"], 0.1, 0.03, tom, c.tipo + quando)


func _acerto(quem: Node3D, alvo: Node3D, _d: int) -> void:
	_de_quem_bate(quem, "pega")
	if alvo == frade:
		_espacado("dano", 1.0, 0.1)
	elif quem != frade:
		_espacado("golpe", -13.0, 0.18)
	else:
		_golpes += 1
		if _golpes == 1:
			_bater.call_deferred()


## Tudo em que o golpe dele acertou neste quadro é uma pancada só: em mais gente, mais grave e um pouco mais forte. Quem bate sem
## parar ouve cada golpe mais baixo, até 4 dB; ao fim de uns segundos quieto, volta o peso inteiro.
func _bater() -> void:
	var n := _golpes
	_golpes = 0
	var agora := Time.get_ticks_msec() / 1000.0
	if agora - _ultimo_golpe < 0.05:
		return
	_cansaco = minf(_cansaco * exp((_ultimo_golpe - agora) / 1.5) + 0.12, 1.0)
	_ultimo_golpe = agora
	_de_quem_joga("golpe_pegou", "golpe", -1.0, 0.0, 1.0 - 0.03 * mini(n - 1, 5), minf(1.5 * log(n) / log(2.0), 3.0) - 4.0 * _cansaco)


func _espacado(nome: String, volume: float, segundos: float, variacao := 0.08, tom := 1.0, chave := "") -> void:
	var agora := Time.get_ticks_msec() / 1000.0
	if chave == "":
		chave = nome + str(volume)
	if agora >= float(_de_novo.get(chave, 0.0)):
		_de_novo[chave] = agora + segundos
		Som.tocar(nome, volume, variacao, tom)


func _queda(quem: Node3D) -> void:
	if quem is Lacaio:
		_da_classe("lacaio_caiu")
	else:
		_espacado("queda_corpo", -4.0, 0.08)


# --- o que é da classe de quem joga ---

## Todos os sons que a ficha pede, uma vez cada: o aquecimento lê-os com os outros.
static func nomes_da_classe(classe: Dictionary) -> Array[String]:
	var saida: Array[String] = []
	var sons: Dictionary = classe.get("sons", {})
	for chave: String in sons:
		if chave.begins_with("_"):
			continue
		for s: Dictionary in sons[chave]:
			if s["som"] not in saida:
				saida.append(s["som"])
	return saida


## Toca o que a ficha da classe tem para este acontecimento. `mais_db` e `tom` somam-se ao que lá está. Devolve se tinha.
func _da_classe(chave: String, mais_db := 0.0, tom := 1.0) -> bool:
	var seus: Array = Classe.atual().get("sons", {}).get(chave, [])
	for s: Dictionary in seus:
		if s.get("inteiro", false):
			Som.nao_cortar(s["som"])
		_espacado(s["som"], float(s.get("db", 0.0)) + mais_db, float(s.get("a_cada_s", 0.0)), float(s.get("varia", 0.08)), float(s.get("tom", 1.0)) * tom, chave + s["som"])
	return not seus.is_empty()


func _de_quem_joga(chave: String, de_todos: String, volume: float, segundos := 0.0, tom := 1.0, mais_db := 0.0) -> void:
	if not _da_classe(chave, mais_db, tom):
		_espacado(de_todos, volume + mais_db, segundos, 0.08, tom, chave)


## As habilidades e as armas de cada classe. Uma classe nova usa os mesmos nomes, ou "habilidade:<id>" para uma que só ela tem.
func _ligar_a_classe() -> void:
	Eventos.habilidade_saiu.connect(func(n: String, _o: Vector3) -> void: _da_classe("habilidade:" + n))
	Eventos.tocou_campainha.connect(func(_o: Vector3) -> void: _da_classe("tocou_campainha"))
	Eventos.lacaio_erguido.connect(func(_o: Vector3) -> void: _da_classe("lacaio_erguido"))
	Eventos.lacaio_estourou.connect(func(_o: Vector3, _r: float) -> void: _da_classe("lacaio_estourou"))
	Eventos.cova_puxou.connect(func(_o: Vector3, _m: float) -> void: _da_classe("cova_puxou"))
	Eventos.cova_abriu.connect(func(_o: Vector3) -> void: _da_classe("cova_abriu"))
	Eventos.pira_acendeu.connect(func(_o: Vector3, _r: float) -> void: _da_classe("pira_acendeu"))
	Eventos.lamina_saiu.connect(func(_l: Node3D) -> void: _da_classe("lamina_saiu"))
	Eventos.exercito_avancou.connect(func(_o: Vector3, _r: float, _s: float) -> void: _da_classe("exercito_avancou"))
	Eventos.cortejo_erguido.connect(func(_o: Vector3, _r: float) -> void: _da_classe("cortejo_erguido"))
	Eventos.corpo_recolhido.connect(func(_o: Vector3, _q: int) -> void: _da_classe("corpo_recolhido"))
	Eventos.besta_ergueu.connect(func(_q: Node3D, _b: Node3D) -> void: _da_classe("besta_ergueu"))
	Eventos.besta_tremeu.connect(func(_o: Vector3, _f: float) -> void: _da_classe("besta_tremeu"))
	Eventos.besta_pisou.connect(func(_c: Vector3, _r: float, _p: Vector3, pegou: int) -> void:
		_da_classe("besta_pisou")
		if pegou > 0:
			_da_classe("besta_pegou"))
	Eventos.besta_rugiu.connect(func(_q: Node3D, _r: float, _s: float) -> void: _da_classe("besta_rugiu"))
	Eventos.besta_caiu.connect(func(_o: Vector3) -> void: _da_classe("besta_caiu"))
	Eventos.besta_desabou.connect(func(_a: Vector3, _b: Vector3, _m: float) -> void: _da_classe("besta_desabou"))
	Eventos.trevas_acenderam.connect(func(_q: Node3D, velas: int) -> void:
		_velas = velas
		_da_classe("trevas_acenderam"))
	Eventos.vela_apagou.connect(func(_o: Vector3, restam: int, _r: float) -> void:  # cada uma mais grave e mais forte
		var parte := 1.0 - float(restam - 1) / maxf(_velas - 1, 1.0)
		_da_classe("vela_apagou", lerpf(-5.0, 0.0, parte), lerpf(1.0, 0.72, parte)))
	Eventos.trevas_acabaram.connect(func(ate_ao_fim: bool) -> void:
		if not ate_ao_fim:
			Som.silencio(0.0)
			_da_classe("trevas_pararam"))
	Eventos.trevas_estrondo.connect(func(_o: Vector3, _r: float) -> void:
		Som.silencio(0.0)
		_da_classe("trevas_estrondo"))
	Eventos.girou.connect(func(_q: Node3D, _r: float) -> void: _da_classe("girou"))
	Eventos.sopro_saiu.connect(func(_q: Node3D, _a: float, _c: float, e: String) -> void: _da_classe("sopro_frio" if e == "frio" else "sopro_quente"))
	Eventos.corrente_saltou.connect(func(_d: Vector3, _e: Vector3) -> void: _da_classe("corrente_saltou"))
	Eventos.vela_acendeu.connect(func(_o: Vector3, _r: float, e: String) -> void: _da_classe("vela_acendeu_fria" if e == "frio" else "vela_acendeu"))
	Eventos.vela_cravada.connect(func(_v: RefCounted) -> void: _da_classe("vela_cravada"))
	Eventos.vela_atirou.connect(func(_d: Vector3, _e: Vector3, _q: String) -> void: _da_classe("vela_atirou"))
	Eventos.vela_tombou.connect(func(_v: RefCounted, raio: float) -> void: _da_classe("vela_tombou", 0.0 if raio > 0.0 else -10.0))
	Eventos.chamas_apagadas.connect(func(_o: Array[Vector3], _p: Vector3) -> void: _da_classe("chamas_apagadas"))
	Eventos.fagulhou.connect(func(_q: Node3D, _e: String) -> void: _da_classe("fagulhou"))
	Eventos.velas_da_arma.connect(func(_q: Node3D, acesas: int) -> void:  # cada vela um degrau mais alta: ouve-se a contagem
		if acesas > _acesas_na_arma:
			_da_classe("velas_da_arma", 0.0 if acesas < 7 else 6.0, 1.0 + 0.09 * acesas)
		_acesas_na_arma = acesas)
	Eventos.tenebrario_soprou.connect(func(_q: Node3D, _r: float, em_frente: bool) -> void: _da_classe("tenebrario_em_frente" if em_frente else "tenebrario_soprou"))
	Eventos.tiro_saiu.connect(func(_o: Vector3, forte: bool, _c: Color) -> void: _da_classe("tiro_forte" if forte else "tiro_saiu"))
	Eventos.tiro_pegou.connect(func(_o: Vector3, _r: Vector3, forte: bool, _c: Color) -> void: _da_classe("tiro_pegou", 0.0 if not forte else 6.0))
	Eventos.bola_saiu.connect(func(_o: Vector3, _c: Color) -> void: _da_classe("bola_saiu"))
	Eventos.bola_rebentou.connect(func(_o: Vector3, raio: float, _c: Color) -> void: _da_classe("bola_rebentou", 0.0 if raio > 0.0 else -9.0))
	Eventos.estilhaco_saiu.connect(func(_l: Node3D) -> void: _da_classe("estilhaco_saiu"))
	Eventos.estilhaco_pegou.connect(func(_o: Vector3, _r: Vector3) -> void: _da_classe("estilhaco_pegou"))


func _physics_process(_delta: float) -> void:
	if not is_instance_valid(frade):
		return
	var j := _jornada()
	_por_ambiente(j)
	_andou += minf(frade.position.distance_to(_onde), 0.2)
	_onde = frade.position
	if _andou > PASSO_A_CADA:
		_andou = 0.0
		if j and j.agua_aos_pes(frade) > 0.0:
			Som.tocar("passo_na_agua", -10.0, 0.1)
		else:
			Som.tocar("passo", -12.0, 0.15)


func _jornada() -> Jornada:
	return (frade as Frade).partida as Jornada if frade is Frade and is_instance_valid((frade as Frade).partida) else null


## Entra com ele no lugar e sai com ele.
func _por_ambiente(j: Jornada) -> void:
	var quer := ""
	if j and j.atividades and j.atividades.masmorra and j.atividades.masmorra.andando() and AMBIENTE.has(j.atividades.masmorra.qual):
		quer = j.atividades.masmorra.qual
	if quer == _ambiente:
		return
	if _ambiente != "":
		Som.musica(AMBIENTE[_ambiente][0], -80.0, AMBIENTE_ENTRA_S)
	if quer != "":
		Som.musica(AMBIENTE[quer][0], AMBIENTE[quer][1], AMBIENTE_ENTRA_S)
	_ambiente = quer
