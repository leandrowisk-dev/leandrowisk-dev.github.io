class_name SalaDoCarro
extends SalaDaMasmorra
## Acompanhar. Um carro de palha com um braseiro atrás anda por um caminho riscado no chão enquanto ele estiver junto. É o carro que pega
## fogo às filas: para diante delas, espera a cinza e segue. Não fere, não fecha o chão, não se parte, e só ele o faz andar.

const SOA_A_CADA_M := 4.0

var onde := Vector2.ZERO
var giro := 0.0
## Quantos metros já andou, para as rodas.
var andou := 0.0
var _caminho := PackedVector2Array()
## O ponto do caminho a que vai. Igual ao tamanho = chegou.
var _para := 1
## A fila que está à espera de ver em cinza. -1 = nenhuma.
var _espera := -1
var _vieram: Array[String] = []


func _mais_grupos() -> void:
	for p: Array in regra["carro"]["caminho"]:
		_caminho.append(m.galeria.na_sala(n, float(p[0]), float(p[1])))
	onde = _caminho[0]
	giro = _rumo()
	_por_o_lume()


func passo(delta: float, sem_luta: float) -> void:
	super(delta, sem_luta)
	if m.fase != Masmorra.Fase.SALA or chegou():
		return
	_ver_a_fila()
	if _espera < 0 and junto():
		_andar(delta * float(regra["carro"]["velocidade"]))
		_por_o_lume()


func _por_o_lume() -> void:
	fardos.lumes = [Regiao.em3(onde) + CoisasDaMasmorra.BRASEIRO.rotated(Vector3.UP, giro)]


func chegou() -> bool:
	return _para >= _caminho.size()


func junto() -> bool:
	var h := luta.heroi_perto(Regiao.em3(onde))
	return h.vivo() and Vector2(h.position.x, h.position.z).distance_to(onde) <= float(regra["carro"]["junto_m"])


func _rumo() -> float:
	var d := _caminho[mini(_para, _caminho.size() - 1)] - _caminho[mini(_para, _caminho.size() - 1) - 1]
	return atan2(d.x, d.y)


func _andar(quanto: float) -> void:
	if int(andou / SOA_A_CADA_M) != int((andou + quanto) / SOA_A_CADA_M) or andou == 0.0:
		Eventos.no_lugar.emit("carro_anda", Regiao.em3(onde))
	andou += quanto
	while quanto > 0.0 and not chegou():
		var falta := onde.distance_to(_caminho[_para])
		if falta > quanto:
			onde = onde.move_toward(_caminho[_para], quanto)
			break
		onde = _caminho[_para]
		quanto -= falta
		_chega("ponto_%d" % _para)
		_para += 1
		if chegou():
			_chega("fim")
	giro = rotate_toward(giro, _rumo(), 0.06)


## A fila que lhe corta o caminho: acende-a, se ninguém o fez, e espera até ela o deixar passar.
func _ver_a_fila() -> void:
	_espera = -1
	for i in fardos.filas.size():
		var f := fardos.filas[i]
		if f["aberta"]:
			_chega("fila_%d" % i)
		var q := fardos.trocos[f["ponta"]]
		if q["como"] != FardosDaMasmorra.Troco.CINZA and onde.distance_to(q["c"]) <= float(regra["carro"]["acende_a_m"]):
			_espera = i
			if not f["acesa"] and junto():
				fardos.acender(i, false)


func _chega(quando: String) -> void:
	if quando in _vieram:
		return
	_vieram.append(quando)
	for q: Array in regra["carro"]["chegam"]:
		if q[0] == quando:
			fila.append(q[1])


func metros_que_faltam() -> float:
	if chegou():
		return 0.0
	var total := onde.distance_to(_caminho[_para])
	for i in range(_para, _caminho.size() - 1):
		total += _caminho[i].distance_to(_caminho[i + 1])
	return total


func feita() -> bool:
	return chegou() and super()


func frase() -> String:
	if chegou():
		return "Limpe a sala: faltam %d" % (restam() + por_vir())
	if _espera >= 0 and fardos.filas[_espera]["acesa"]:
		return "O carro espera que os fardos ardam"
	return "%s: faltam %d m" % [regra["diz"] if junto() else "Volte para o carro", ceili(metros_que_faltam())]


func alvo() -> Vector3:
	return super() if chegou() else Regiao.em3(onde)


## O chão que conta como junto. Arredonda-se para não refazer a malha a cada quadro.
func marcas() -> Array[Dictionary]:
	if chegou():
		return []
	return [{"c": (Regiao.em3(onde) * 10.0).round() / 10.0, "raio": float(regra["carro"]["junto_m"]), "cor": Atividade.CONVITE if junto() else Color(0.62, 0.6, 0.58), "alto": 0.0}]


func coisas() -> Array[Dictionary]:
	var saida := que_fica()
	if not chegou():
		saida.append({"que": "caminho", "ha": true, "c": Vector3.ZERO, "giro": 0.0, "pontos": _caminho})
	return saida


func que_fica() -> Array[Dictionary]:
	return [{"que": "carro", "ha": true, "c": Regiao.em3(onde), "giro": giro, "andou": andou}]
