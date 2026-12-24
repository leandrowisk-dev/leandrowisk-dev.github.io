class_name SonsDoJogo
extends Node
## Qual aviso toca qual som. Trocar o som não mexe em regra nenhuma.

const PASSO_A_CADA := 0.95

var frade: Lutador
var _andou := 0.0
## Quando cada som repetido pode tocar de novo: com 15 pessoas brigando, só os do jogador ficam na frente.
var _de_novo: Dictionary = {}
var _onde := Vector3.ZERO


func _ready() -> void:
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
	Eventos.exercito_avancou.connect(func(_o: Vector3, _r: float, _s: float) -> void: Som.tocar("ordem", -1.0))
	Eventos.cortejo_erguido.connect(func(_o: Vector3, _r: float) -> void: Som.tocar("cortejo", -1.0, 0.0))
	Eventos.agarrou.connect(func(_a: Node3D) -> void: Som.tocar("tenaz", -2.0))
	Eventos.pediu_ajuda.connect(func(_q: Node3D) -> void:
		Som.tocar("tenaz", 0.0)
		Som.tocar("alerta", -3.0))
	Eventos.habilidade_pronta.connect(func(_n: String) -> void: Som.tocar("pronta", -14.0, 0.0))
	Eventos.calor_colhido.connect(func(_o: Vector3, _q: int) -> void: Som.tocar("colher", -3.0))
	Eventos.recusou.connect(func(_a: String) -> void: Som.tocar("recusa", -4.0))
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
	Eventos.nome_soltou.connect(func(_o: Vector3) -> void: Som.tocar("espanto", -2.0))
	Eventos.osso_do_marco.connect(func(_o: Vector3) -> void: _espacado("erguer", -5.0, 0.2))
	Eventos.nivel_subiu.connect(func(_n: int) -> void: Som.tocar("nivel", -3.0, 0.0))
	Eventos.item_caiu.connect(func(_i: Dictionary, _o: Vector3) -> void: Som.tocar("peca", -8.0))
	Eventos.item_pego.connect(func(_i: Dictionary, cabe: bool) -> void: Som.tocar("vestir" if cabe else "recusa", -7.0))
	Eventos.mensageira_correu.connect(func(_q: Node3D) -> void: Som.tocar("grito", -1.0))
	Eventos.ferro_batendo.connect(func(_q: Node3D, _s: float) -> void: Som.tocar("ferro", -7.0))
	Eventos.ferro_tocou.connect(func(_o: Vector3) -> void: Som.tocar("ferro", 1.0, 0.0))
	Eventos.faixa_acesa.connect(func(_f: Dictionary, _s: float) -> void: Som.tocar("grito_da_linha", -1.0, 0.03))
	Eventos.laminas_presas.connect(func(_n: int, _o: Vector3) -> void: Som.tocar("machado_preso", 1.0))
	Eventos.linha_abriu.connect(func(_p: String, _o: Vector3) -> void: Som.tocar("espanto", 0.0))
	Eventos.trincos_bateram.connect(func(_o: Vector3) -> void: Som.tocar("trincos", 1.0, 0.0))
	Eventos.carro_caiu.connect(func(_o: Vector3) -> void: Som.tocar("lenha", 1.0))
	Eventos.coluna_saiu.connect(func(_d: String, _p: String, _n: int) -> void: Som.tocar("corno", 2.0, 0.0))
	Eventos.coluna_perto.connect(func(_n: int) -> void: Som.tocar("corno", -5.0, 0.0))
	Eventos.coluna_chegou.connect(func(_p: String, _n: int) -> void: Som.tocar("corno", -3.0, 0.0))
	Eventos.coluna_acabou.connect(func(_c: String, _l: String) -> void: Som.tocar("cortejo", -3.0, 0.0))
	Eventos.noticia.connect(func(_t: String) -> void: Som.tocar("colher", -12.0))
	Eventos.perdeu.connect(func(_q: String) -> void: Som.tocar("derrota", -3.0, 0.0))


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
		Som.tocar("passo", -17.0, 0.15)
