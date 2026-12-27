class_name AtividadeCovas
extends Atividade
## Covas: a campainha acende algumas em ordem; ele pisa nelas na mesma ordem. Errou, vêm dois. Três erros calam as covas.

enum Passo { MOSTRA, PISA, RESPIRO }

var passo_de := Passo.MOSTRA
var rodada := 0
var erros := 0
var ordem: Array[int] = []
## Quantas da ordem já pisou.
var certas := 0
## A que está acesa enquanto mostra (-1 = nenhuma).
var brilha := -1
var relogio_s := 0.0
var _t := 0.0
var _em := -1
var _erro_s := 0.0


func rotulo() -> String:
	return "Tocar" if estado in [Estado.LIVRE, Estado.ANDANDO] and passo_de != Passo.RESPIRO and ponto_perto("usar") >= 0 else ""


func gesto() -> Dictionary:
	var g: Dictionary = regra()["campainha"]
	return {"anim": g["animacao"], "ritmo": float(g["ritmo"]), "efeito": float(g["efeito_anim_s"])}


## A primeira vez começa; no meio, mostra a ordem de novo (o relógio não volta).
func valer() -> void:
	if estado == Estado.LIVRE:
		rodada = 0
		erros = 0
		comecar()
		_sortear()
	elif andando():
		_mostrar()


func _sortear() -> void:
	ordem.clear()
	var quantas := int(regra()["sequencias"][rodada])
	while ordem.size() < quantas:
		var k := luta.sorte.randi_range(0, int(regra()["covas"]) - 1)
		if k not in ordem:
			ordem.append(k)
	certas = 0
	relogio_s = float(regra()["tempo_por_sequencia_s"])
	_mostrar()


func _mostrar() -> void:
	passo_de = Passo.MOSTRA
	brilha = -1
	_t = -0.35


func _andar(delta: float, sem_luta: float) -> void:
	_erro_s -= delta
	_t += delta
	match passo_de:
		Passo.MOSTRA:
			var cada := float(regra()["acesa_s"]) + float(regra()["intervalo_s"])
			var i := floori(_t / cada)
			var agora := ordem[i] if i >= 0 and i < ordem.size() and _t - i * cada < float(regra()["acesa_s"]) else -1
			if agora != brilha:
				brilha = agora
				if agora >= 0:
					Eventos.no_lugar.emit("cova_acende", ponto("cova", agora))
			if i >= ordem.size():
				passo_de = Passo.PISA
				_em = _debaixo_dele()
				if _em != ordem[certas]:
					return
				_pisar(_em, true)
		Passo.PISA:
			# com gente em cima dele o relógio para, e só o passo certo conta
			var calmo := sem_luta > 1.0
			if calmo:
				relogio_s -= delta
			var agora := _debaixo_dele()
			if agora != _em:
				_em = agora
				if agora >= 0:
					_pisar(agora, calmo)
			if relogio_s <= 0.0 and passo_de == Passo.PISA:
				_errar()
		Passo.RESPIRO:
			if _t >= float(regra()["respiro_s"]):
				if certas >= ordem.size():
					rodada += 1
					_sortear()
				else:
					certas = 0
					relogio_s = float(regra()["tempo_por_sequencia_s"])
					_mostrar()


func _debaixo_dele() -> int:
	return ponto_perto("cova", float(regra()["pisar_a"]))


func _pisar(qual: int, calmo: bool) -> void:
	if qual == ordem[certas]:
		certas += 1
		Eventos.no_lugar.emit("cova_certa", ponto("cova", qual))
		if certas == ordem.size():
			if rodada + 1 == (regra()["sequencias"] as Array).size():
				acabar()
				return
			passo_de = Passo.RESPIRO
			_t = 0.0
	elif calmo and qual not in ordem.slice(0, certas):
		_errar()


func _errar() -> void:
	erros += 1
	_erro_s = 0.8
	Eventos.no_lugar.emit("cova_errada", luta.heroi_perto(centro).position)
	var e: Dictionary = regra()["erro"]
	if erros >= int(regra()["erros_maximo"]):
		zerar(float(regra()["fecha_s"]), "errou")
		return
	chamar(int(e["inimigos"]), float(e["vem_de_m"]))
	certas = 0
	passo_de = Passo.RESPIRO
	_t = 0.0


func _limpar() -> void:
	brilha = -1
	certas = 0
	passo_de = Passo.MOSTRA


func frase() -> String:
	match estado:
		Estado.LIVRE:
			return "Toque a campainha no cruzeiro"
		Estado.FECHADA:
			return "As covas calaram: voltam em %s" % relogio()
		Estado.ANDANDO:
			if passo_de == Passo.MOSTRA:
				return "Veja a ordem das covas"
			if passo_de == Passo.RESPIRO:
				return "Certo. Agora mais uma" if certas > 0 else "Errou: vem gente. Veja de novo"
			return "Pise na ordem: %d de %d (%d s)" % [certas, ordem.size(), ceili(relogio_s)]
	return ""


func marcas() -> Array[Dictionary]:
	if not andando():
		return super()
	var saida: Array[Dictionary] = []
	for i in (local["pontos"]["cova"] as Array).size():
		var m := {"c": ponto("cova", i), "raio": 0.9, "cor": Color(CONVITE, 0.35), "alto": 0.0, "y": 0.17}
		if _erro_s > 0.0:
			m["cor"] = ERRADO
		elif i == brilha:
			m.merge({"cor": CONVITE, "alto": 3.2, "raio": 1.15}, true)
		elif i in ordem.slice(0, certas):
			m.merge({"cor": CERTO, "alto": 1.2}, true)
		saida.append(m)
	return saida
