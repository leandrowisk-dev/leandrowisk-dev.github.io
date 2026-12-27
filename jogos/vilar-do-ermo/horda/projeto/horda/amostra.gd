extends "res://horda/prova.gd"
## A prova para jogar no celular, deitado: arrastar à esquerda anda, dois botões batem, e no canto está o ritmo.
## O mesmo mundo, a mesma multidão e os mesmos números da prova; aqui só entram os dedos, a vida e o teto automático.
## Com `medir=` ou `fotos=` no endereço (ou `sozinho=1`), porta-se como a prova.

var tela := TelaDaAmostra.new()
var ritmo_da_horda: RitmoDaHorda
var automatico := true
var vida := 0.0
var _a := {}
var _de := 0
var _ligada := false
var _area_s := 0.0
var _ergue := 0.0
var _elemento := 0
var _vezes := 0
var _pedidos := {"golpe": 0.0, "area": 0.0}
const ELEMENTOS := ["gelo", "brasa", "sangramento"]


func _ready() -> void:
	super()
	_ligada = arg["medir"] == "" and arg["fotos"] == "" and arg.get("sozinho", "") == ""
	if not _ligada:
		tela.free()
		return
	_a = regras["amostra"]
	ritmo_da_horda = RitmoDaHorda.new(regras["ritmo_automatico"])
	heroi.impacto.connect(_bateu)
	multidao.caiu.connect(_mais_vida)
	var camada := CanvasLayer.new()
	add_child(camada)
	camada.add_child(tela)
	tela.escolheu.connect(_escolher)
	tela.recomecou.connect(func() -> void: _recomecar(int(arg["n"])))
	vida = _a["vida"]
	if arg.has("teto"):
		_escolher(int(arg["teto"]))
	_de = Time.get_ticks_usec()


func _escolher(n: int) -> void:
	automatico = n == 0
	ritmo_da_horda = RitmoDaHorda.new(regras["ritmo_automatico"])
	_recomecar(ritmo_da_horda.teto() if automatico else n)


func _recomecar(n: int) -> void:
	vida = _a["vida"]
	p = centro
	heroi.levantar()
	heroi.position = Vector3(p.x, 0, p.y)
	camera.saltar()
	_montar_horda("multidao", n)
	multidao.caiu.connect(_mais_vida)
	_area_s = 0.0
	tela.caido = false
	_de = Time.get_ticks_usec()


func _mais_vida(_i: int) -> void:
	if vida > 0.0:
		vida = minf(vida + float(_a["volta_por_abate"]), float(_a["vida"]))


func _entre_bandos() -> void:
	if _ligada and automatico:
		ritmo_da_horda.entre_bandos()
		arg["n"] = str(ritmo_da_horda.teto())


func _process(delta: float) -> void:
	if _ligada:
		var agora := Time.get_ticks_usec()
		ritmo_da_horda.quadro(agora - _de, multidao.vivos)
		_de = agora
		tela.mostrar(ritmo_da_horda.por_segundo, multidao.vivos, int(arg["n"]), automatico, vida / float(_a["vida"]), 1.0 - _area_s / float(_a["area"]["espera_s"]), ELEMENTOS[_elemento])
		_vezes += 1
		if _vezes % 10 == 0 and OS.has_feature("web"):  # para quem prova a página de fora (tocar_web.js)
			JavaScriptBridge.eval("document.body.dataset.horda='%s'" % JSON.stringify({"q": ritmo_da_horda.por_segundo, "vivos": multidao.vivos, "teto": int(arg["n"]), "auto": automatico, "vida": vida, "x": p.x, "z": p.y, "impactos": _impactos, "areas": _areas.size(), "abates": _abates, "tiros": multidao.tiros.size(), "caido": tela.caido, "passo": _q}))
	super(delta)


func _levou(quem: int, qual: int, dano: int) -> void:
	super(quem, qual, dano)
	if not _ligada or qual != 0 or vida <= 0.0:
		return
	vida -= dano
	if vida <= 0.0:
		heroi.agir("death")
		tela.caido = true


func _heroi(d: float) -> void:
	if not _ligada:
		super(d)
		return
	_area_s = maxf(_area_s - d, 0.0)
	_ergue -= d
	if vida <= 0.0:
		return
	vida = minf(vida + float(_a["volta_por_s"]) * d, float(_a["vida"]))
	# o pedido espera o gesto de agora acabar; conta-se em tempo de jogo, para um celular lento não o perder
	for b: String in _pedidos:
		_pedidos[b] = float(_a[b]["lembra_s"]) if tela.pedido(b) or (tela.golpe if b == "golpe" else tela.area) else maxf(float(_pedidos[b]) - d, 0.0)
	var quer := tela.andar()
	var golpeia := heroi.ocupado()
	var v := camera.no_chao(quer) * float(_a["correr"]) * (float(_a["a_golpear"]) if golpeia else 1.0)
	if quer != Vector2.ZERO:
		p = multidao._pisar(p, p + Vector2(v.x, v.z) * d)
		if not golpeia:
			heroi.rotation.y = lerp_angle(heroi.rotation.y, atan2(v.x, v.z), minf(12.0 * d, 1.0))
	heroi.locomover(v.length())
	heroi.position = Vector3(p.x, 0, p.y)
	_marca.position = Vector3(p.x, 0.05, p.y)
	if not golpeia and float(_pedidos["area"]) > 0.0 and _area_s <= 0.0:
		_virar_para_o_mais_perto()
		_area_s = float(_a["area"]["espera_s"])
		_pedidos["area"] = 0.0
		heroi.agir("burst", float(_a["area"]["ritmo"]))
	elif not golpeia and float(_pedidos["golpe"]) > 0.0:
		_virar_para_o_mais_perto()
		_pedidos["golpe"] = 0.0
		heroi.agir("attack", float(_a["golpe"]["ritmo"]))
	if _ergue <= 0.0:
		_ergue = float(_a["ergue_a_cada_s"])
		var c := multidao.corpo_perto(p, 7.0)
		if c >= 0 and tropa.erguer(multidao.lugar[c], multidao.giro[c]):
			_fagulha(multidao.lugar[c], 0.4, Color(0.3, 1.0, 0.75), 2.4)
			multidao.afundar(c)


func _virar_para_o_mais_perto() -> void:
	var menor := pow(float(_a["mira_a"]), 2.0)
	for i in multidao.maximo:
		var o := multidao.lugar[i] - p
		if multidao.em_pe(i) and o.length_squared() < menor:
			menor = o.length_squared()
			heroi.rotation.y = atan2(o.x, o.y)


## O dano acontece quando o gesto chega, não no toque.
func _bateu(acao: String) -> void:
	if vida <= 0.0:
		return
	var f := Vector2(sin(heroi.rotation.y), cos(heroi.rotation.y))
	if acao == "attack":
		var g: Dictionary = _a["golpe"]
		_impacto(multidao.atingir(p, float(g["alcance"]), float(g["dano"]), float(g["empurra"]), f, float(g["cone"])))
	elif acao == "burst":
		var g: Dictionary = _a["area"]
		arg["elemento"] = ELEMENTOS[_elemento]
		_area(p + f * float(g["a_frente"]), float(g["raio"]), float(g["dano"]), float(g["empurra"]))
		_elemento = (_elemento + 1) % ELEMENTOS.size()
