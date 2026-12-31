class_name SonsDoJogo
extends Node
## Qual aviso toca qual som. Trocar o som não mexe em regra nenhuma.

const PASSO_A_CADA := 0.95

var frade: Lutador
var _andou := 0.0
var _velas := 7
var _acesas_na_arma := 0
## Quando cada som repetido pode tocar de novo: com 15 pessoas brigando, só os do jogador ficam na frente.
var _de_novo: Dictionary = {}
var _onde := Vector3.ZERO


func _ready() -> void:
	add_child(MusicaDoJogo.new())
	Eventos.golpe_no_ar.connect(func(_q: Node3D) -> void: Som.tocar("golpe_ar", -7.0))
	Eventos.golpe_acertou.connect(_acerto)
	Eventos.golpe_na_lamina_presa.connect(func(_o: Vector3) -> void: Som.tocar("golpe_grave", 1.0))
	Eventos.golpe_na_guarda.connect(func(_o: Vector3) -> void: _espacado("machado_preso", -3.0, 0.2))
	Eventos.lamina_presa.connect(func(_o: Vector3) -> void: Som.tocar("machado_preso", -4.0))
	Eventos.personagem_morreu.connect(_queda)
	Eventos.tocou_campainha.connect(func(_o: Vector3) -> void: Som.tocar("campainha", -3.0, 0.0))
	Eventos.lacaio_erguido.connect(func(_o: Vector3) -> void:
		_espacado("erguer", -2.0, 0.2)
		_espacado("espanto", -5.0, 0.2))
	Eventos.lacaio_estourou.connect(func(_o: Vector3, _r: float) -> void: Som.tocar("estalo_ossos", 0.0))
	Eventos.critico.connect(func(_a: Node3D) -> void: _espacado("estalo_ossos", -7.0, 0.08))
	Eventos.cova_abriu.connect(func(_o: Vector3) -> void: Som.tocar("cova", -1.0))
	Eventos.pira_acendeu.connect(func(_o: Vector3, _r: float) -> void: Som.tocar("sopro", 1.0))
	Eventos.lamina_saiu.connect(func(_l: Node3D) -> void: Som.tocar("flecha", -9.0))
	Eventos.estado_pegou.connect(func(_a: Node3D, e: String) -> void: _espacado(DO_ESTADO[e], -6.0, 0.15))
	Eventos.exercito_avancou.connect(func(_o: Vector3, _r: float, _s: float) -> void: Som.tocar("ordem", -1.0))
	Eventos.cortejo_erguido.connect(func(_o: Vector3, _r: float) -> void: Som.tocar("cortejo", -1.0, 0.0))
	Eventos.agarrou.connect(func(_a: Node3D) -> void: Som.tocar("tenaz", -2.0))
	Eventos.risco_anunciado.connect(func(q: Node3D, _de: float, _ate: float, _m: float, _t: float, _s: float) -> void:
		if (q as Lutador).ator.ficha.has("soltos"):
			Som.tocar("arco", -5.0))
	Eventos.investida_anunciada.connect(func(_q: Node3D) -> void: Som.tocar("alerta", -1.0))
	Eventos.flecha_saiu.connect(func(_f: Node3D) -> void: Som.tocar("flecha", -2.0))
	Eventos.pa_varreu.connect(func(_o: Vector3) -> void: Som.tocar("pa", -2.0))
	Eventos.pediu_ajuda.connect(func(_q: Node3D) -> void:
		Som.tocar("tenaz", 0.0)
		Som.tocar("alerta", -3.0))
	Eventos.habilidade_pronta.connect(func(n: String) -> void:
		if Classe.e_suprema(n):
			Som.tocar("trevas_prontas", -3.0, 0.0)
		else:
			Som.tocar("pronta", -14.0, 0.0))
	Eventos.besta_ergueu.connect(func(_q: Node3D, _b: Node3D) -> void:
		Som.tocar("cova", 0.0, 0.0, 0.7)
		Som.tocar("cortejo", -2.0, 0.0, 0.8))
	Eventos.besta_tremeu.connect(func(_o: Vector3, _f: float) -> void: Som.tocar("golpe_grave", -5.0, 0.04, 0.8))
	Eventos.besta_pisou.connect(func(_c: Vector3, _r: float, _p: Vector3, pegou: int) -> void:
		Som.tocar("golpe_grave", 2.0, 0.04, 0.62)
		if pegou > 0:
			Som.tocar("estalo_ossos", -3.0, 0.05, 0.75))
	Eventos.besta_rugiu.connect(func(_q: Node3D, _r: float, _s: float) -> void:  # osso e corno, muito graves
		Som.tocar("corno", 1.0, 0.0, 0.5)
		Som.tocar("estrondo", -4.0, 0.0, 0.7))
	Eventos.besta_caiu.connect(func(_o: Vector3) -> void: Som.tocar("ossos", 1.0, 0.0, 0.6))
	Eventos.besta_desabou.connect(func(_a: Vector3, _b: Vector3, _m: float) -> void: Som.tocar("estrondo", 0.0, 0.0, 0.85))
	Eventos.trevas_acenderam.connect(func(_q: Node3D, velas: int) -> void:
		_velas = velas
		Som.tocar("trevas_acendem", 0.0, 0.0))
	Eventos.vela_apagou.connect(func(_o: Vector3, restam: int, _r: float) -> void:  # cada uma mais grave e mais forte
		var parte := 1.0 - float(restam - 1) / maxf(_velas - 1, 1.0)
		Som.tocar("vela", lerpf(-4.0, 1.0, parte), 0.0, lerpf(1.0, 0.72, parte)))
	Eventos.trevas_calaram.connect(func(s: float) -> void: Som.silencio(s))
	Eventos.trevas_acabaram.connect(func(ate_ao_fim: bool) -> void:
		if not ate_ao_fim:
			Som.silencio(0.0)
			Som.tocar("sopro", -2.0))
	Eventos.trevas_estrondo.connect(func(_o: Vector3, _r: float) -> void:
		Som.silencio(0.0)
		Som.tocar("estrondo", 4.0, 0.0))
	Eventos.girou.connect(func(_q: Node3D, _r: float) -> void: Som.tocar("pa", -3.0))
	Eventos.sopro_saiu.connect(func(_q: Node3D, _a: float, _c: float, e: String) -> void: Som.tocar("sopro_frio" if e == "frio" else "chama_voa", 0.0))
	Eventos.corrente_saltou.connect(func(_d: Vector3, _e: Vector3) -> void: _espacado("flecha", -3.0, 0.04))
	Eventos.vela_acendeu.connect(func(_o: Vector3, _r: float, e: String) -> void: _espacado("sopro_frio" if e == "frio" else "chama_voa", -4.0, 0.1))
	Eventos.gelo_partiu.connect(func(_o: Vector3, _r: float) -> void: _espacado("gelo_parte", 0.0, 0.06))
	Eventos.vela_cravada.connect(func(_v: RefCounted) -> void: Som.tocar("vela_crava", -1.0))
	Eventos.vela_atirou.connect(func(_d: Vector3, _e: Vector3, _q: String) -> void: _espacado("chama_voa", -11.0, 0.1))
	Eventos.vela_tombou.connect(func(_v: RefCounted, raio: float) -> void: Som.tocar("sopro", 0.0 if raio > 0.0 else -10.0))
	Eventos.chamas_apagadas.connect(func(_o: Array[Vector3], _p: Vector3) -> void: Som.tocar("apagar", 1.0))
	Eventos.fagulhou.connect(func(_q: Node3D, _e: String) -> void: _espacado("chama_voa", -7.0, 0.1))
	Eventos.velas_da_arma.connect(func(_q: Node3D, acesas: int) -> void:  # cada vela um degrau mais alta: ouve-se a contagem
		if acesas > _acesas_na_arma:
			Som.tocar("vela_acende", -9.0 if acesas < 7 else -3.0, 0.0, 1.0 + 0.09 * acesas)
		_acesas_na_arma = acesas)
	Eventos.tenebrario_soprou.connect(func(_q: Node3D, _r: float, em_frente: bool) -> void: Som.tocar("sopro_frio" if em_frente else "apagar", 2.0))
	Eventos.corpo_recolhido.connect(func(_o: Vector3, _q: int) -> void: Som.tocar("colher", -6.0))
	Eventos.tiro_saiu.connect(func(_o: Vector3, forte: bool, _c: Color) -> void: Som.tocar("flecha", -3.0 if forte else -9.0, 0.05, 0.95 if forte else 1.4))
	Eventos.tiro_pegou.connect(func(_o: Vector3, _r: Vector3, forte: bool, _c: Color) -> void: _espacado("estalo_ossos", -5.0 if forte else -11.0, 0.05))
	Eventos.bola_saiu.connect(func(_o: Vector3, _c: Color) -> void: Som.tocar("sopro", -4.0))
	Eventos.bola_rebentou.connect(func(_o: Vector3, raio: float, _c: Color) -> void: _espacado("estalo_ossos", -5.0 if raio > 0.0 else -14.0, 0.05))
	Eventos.estilhaco_saiu.connect(func(_l: Node3D) -> void: Som.tocar("flecha", -3.0))
	Eventos.estilhaco_pegou.connect(func(_o: Vector3, _r: Vector3) -> void: _espacado("estalo_ossos", -8.0, 0.05))
	Eventos.bebeu.connect(func(_q: Node3D, _c: int) -> void: Som.tocar("colher", 1.0, 0.03))
	Eventos.esquivou.connect(func(_q: Node3D) -> void: Som.tocar("sopro", -5.0))
	Eventos.recusou.connect(func(_a: String) -> void: Som.tocar("recusa", 0.0))
	Eventos.grupo_percebeu.connect(func(_id: String) -> void: Som.tocar("alerta", -7.0))
	Eventos.tranqueira_abriu.connect(func(_id: String) -> void: Som.tocar("lenha", -2.0))
	Eventos.venceu.connect(func(_r: Dictionary) -> void: Som.tocar("vitoria", -3.0, 0.0))
	Eventos.vale_tomado.connect(func() -> void: Som.tocar("vitoria", -3.0, 0.0))
	Eventos.lugar_caiu.connect(func(_l: String) -> void: Som.tocar("vitoria", -3.0, 0.0))
	Eventos.quarteirao_caiu.connect(func(_l: String, _q: int) -> void: Som.tocar("cortejo", -3.0, 0.0))
	Eventos.tranqueira_ferida.connect(func(_i: String, _o: Vector3, _p: float) -> void: _espacado("machado_preso", -9.0, 0.22))
	Eventos.tranqueira_resistiu.connect(func(_o: Vector3) -> void: Som.tocar("recusa", -4.0))
	Eventos.sino_tocou.connect(func(_o: Vector3) -> void: Som.tocar("sino_rebate", -2.0, 0.0))
	Eventos.ordem_anunciada.connect(func(_q: Node3D, _r: float, _s: float) -> void: Som.tocar("alerta", -2.0))
	Eventos.nome_anunciado.connect(func(_q: Node3D, _r: float, _s: float) -> void: Som.tocar("reza", -3.0, 0.03))
	Eventos.cura_anunciada.connect(func(_q: Node3D, _r: float, _s: float) -> void: Som.tocar("reza", -4.0, 0.03))
	Eventos.curou.connect(func(_q: Array[Node3D]) -> void: _espacado("cura", -5.0, 0.2))
	Eventos.onda_entrou.connect(func(_i: String, _o: Vector3) -> void: _espacado("gente", -3.0, 0.8))
	Eventos.mato_mexeu.connect(func(_o: Vector3) -> void: Som.tocar("mato", 0.0, 0.03))
	Eventos.bando_sem_mando.connect(func(_o: Vector3) -> void: Som.tocar("espanto", -1.0))
	Eventos.nome_soltou.connect(func(_o: Vector3) -> void: Som.tocar("espanto", -2.0))
	Eventos.osso_do_marco.connect(func(_o: Vector3) -> void: _espacado("erguer", -5.0, 0.2))
	Eventos.nivel_subiu.connect(func(_n: int) -> void: Som.tocar("nivel", -3.0, 0.0))
	Eventos.item_caiu.connect(func(i: Dictionary, _o: Vector3) -> void: Som.tocar(DA_QUEDA[i["raridade"]][0], DA_QUEDA[i["raridade"]][1], 0.0))
	Eventos.area_anunciada.connect(func(_n: int, que: String, _o: Vector3, _r: float, _a: float, _s: float) -> void: _espacado("sopro" if que == "brasa" else "ferro", -3.0, 0.15))
	Eventos.area_rebentou.connect(func(_o: Vector3, _r: float) -> void: _espacado("estrondo", -5.0, 0.1))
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
	Eventos.evento_avisou.connect(func(_i: String) -> void: Som.tocar("pedra_arrasta", 1.0, 0.0))
	Eventos.evento_comecou.connect(func(id: String) -> void: Som.tocar(NO_EVENTO[id][0], NO_EVENTO[id][1], 0.0))
	Eventos.evento_andou.connect(func(_i: String, que: String) -> void:
		if NO_EVENTO.has(que):
			Som.tocar(NO_EVENTO[que][0], NO_EVENTO[que][1], 0.0))
	Eventos.evento_acabou.connect(func(_i: String, como: String) -> void:
		if como != "feito":
			Som.tocar("sopro", -6.0, 0.0))
	Eventos.nomes_soltos.connect(func(_o: Vector3, _n: int) -> void: _espacado("espanto", -11.0, 0.3))
	Eventos.fome_encheu.connect(func() -> void: Som.tocar("erguer", -2.0, 0.0))
	Eventos.evento_pedido.connect(func(_i: String) -> void: Som.tocar("campainha", 0.0, 0.0))
	Eventos.ondas_onda.connect(func(n: int, de: int) -> void:
		Som.tocar("corno" if n <= de else "sino_rebate", 0.0, 0.0, 0.9 if n <= de else 0.7))
	Eventos.ondas_onda_acabou.connect(func(_n: int, _a: int, _o: Vector3) -> void:  # o sino da capela, grave, por cima de tudo o que para
		Som.tocar("sino_rebate", 2.0, 0.0, 0.55)
		Som.tocar("cortejo", -2.0, 0.0))
	Eventos.ondas_venceu.connect(func(_o: Vector3, _d: int, _a: int) -> void:
		Som.tocar("estrondo", 0.0, 0.0, 0.8)
		Som.tocar("vitoria", -2.0, 0.0))
	Eventos.almas_mudaram.connect(func(_t: int, mais: int, _o: Vector3) -> void:
		if mais > 0:
			_espacado("pronta", -8.0, 0.12))
	Eventos.ondas_oferta.connect(func(_i: String) -> void: Som.tocar("vela_crava", 0.0))
	Eventos.lugar_usado.connect(func(_n: String, _p: String) -> void: Som.tocar("achado", -2.0, 0.0))
	Eventos.noticia.connect(func(_t: String) -> void: Som.tocar("colher", -12.0))
	Eventos.perdeu.connect(func(_q: String) -> void: Som.tocar("derrota", -3.0, 0.0))


## Quanto mais rara, mais longo, mais grave e mais alto: sabe-se sem olhar o que caiu.
const DA_QUEDA := {"comum": ["peca", -11.0], "magico": ["peca_magica", -7.0], "raro": ["peca_rara", -4.0], "lendario": ["peca_lendaria", 0.0]}
const DO_ESTADO := {"lentidao": "pedrisco", "queimadura": "sopro", "atordoamento": "pa", "vulneravel": "golpe_grave", "sangramento": "flecha", "congelamento": "gelo_fecha"}
const NO_LUGAR := {"cova_acende": ["cova", -4.0], "cova_certa": ["cova", -1.0], "cova_errada": ["recusa", 0.0], "vem_gente": ["alerta", -3.0], "laje": ["machado_preso", -6.0],
	"laje_solta": ["recusa", -3.0], "porta_abre": ["pedra_arrasta", 0.0], "porta_fecha": ["pedra_arrasta", -2.0], "vela_apaga": ["sopro", 0.0], "vela_acende": ["pronta", -8.0],
	"acordou": ["grito", -2.0], "pedra_avisa": ["pedrisco", -3.0], "pedra_cai": ["pedra_cai", 1.0], "veio_quebra": ["lenha", 0.0], "comporta": ["lenha", -2.0], "marca_passa": ["mo_passa", -5.0],
	"compasso_certo": ["cova", 0.0], "compasso_errado": ["recusa", -2.0]}


const NO_EVENTO := {"transbordo": ["cortejo", 2.0], "nevoeiro": ["mo_passa", 1.0], "onda": ["alerta", -1.0], "cacada": ["corno", 0.0], "cacada_caiu": ["cortejo", 0.0],
	"cova": ["cova", 2.0], "bate": ["mo_passa", -1.0], "achou": ["cova", -1.0]}


func _no_lugar(que: String, _onde: Vector3) -> void:
	if NO_LUGAR.has(que):
		Som.tocar(NO_LUGAR[que][0], NO_LUGAR[que][1], 0.0)


func _acerto(quem: Node3D, alvo: Node3D, _d: int) -> void:
	if alvo == frade:
		Som.tocar("golpe_acerto", 0.0)
	elif quem == frade:
		_espacado("golpe_acerto", -2.0, 0.03)
	else:
		_espacado("golpe_acerto", -12.0, 0.16)


func _espacado(nome: String, volume: float, segundos: float) -> void:
	var agora := Time.get_ticks_msec() / 1000.0
	var chave := nome + str(volume)
	if agora >= float(_de_novo.get(chave, 0.0)):
		_de_novo[chave] = agora + segundos
		Som.tocar(nome, volume)


func _queda(quem: Node3D) -> void:
	_espacado("ossos" if quem is Lacaio else "queda_corpo", -4.0, 0.08)


func _physics_process(_delta: float) -> void:
	if not is_instance_valid(frade):
		return
	_andou += minf(frade.position.distance_to(_onde), 0.2)
	_onde = frade.position
	if _andou > PASSO_A_CADA:
		_andou = 0.0
		Som.tocar("passo", -12.0, 0.15)
