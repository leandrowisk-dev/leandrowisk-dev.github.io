class_name Corrupcao
extends RefCounted
## A mancha: uma foto do mundo de cima, 2 m por ponto, que chão, casas e folhas leem.
## r = quanto o lugar foi tomado, g = janelas mortas, b = o evento de agora, a = o rasto do último. Cresce a partir do marco e come o chão aos poucos.

const METROS := 2.0
## Pontos que uma frente pinta por quadro: a mancha anda sem pesar.
const POR_QUADRO := 420
## Do evento, por quadro: cerca de 1 ms no pior caso medido.
const DO_EVENTO_POR_QUADRO := 160
const NADA := Color(0, 0, 0, 0)
const EVENTO := 2
const RASTO := 3

var textura: ImageTexture
var regiao: Regiao
var _foto: Image
var _canto := Vector2.ZERO
var _frentes: Array[Dictionary] = []
## O que falta pintar nos canais do evento e do rasto: [{canal, dentro, alem, borda, valor, pontos, n}].
var _tarefas: Array[Dictionary] = []
## Canal -> os pontos que já pintou, para apagar só esses.
var _usado: Dictionary = {}
var _regra: Dictionary = Dados.tabela("mundo")["corrupcao"]["por_lugar"]


func _init(da_regiao: Regiao) -> void:
	regiao = da_regiao
	var f := Regiao.FRANJA + 4.0
	_canto = Vector2(-f, -f)  # (x, avanço)
	_foto = Image.create(ceili((regiao.tamanho.x + f * 2.0) / METROS), ceili((regiao.tamanho.y + f * 2.0) / METROS), false, Image.FORMAT_RGBA8)
	_foto.fill(NADA)
	textura = ImageTexture.create_from_image(_foto)


## O que os sombreadores chamam de `mundo`.
func janela() -> Vector4:
	return Vector4(_canto.x, _canto.y, _foto.get_width() * METROS, _foto.get_height() * METROS)


func quanto(c: Vector2) -> float:
	var p := _ponto_de(c)
	return _foto.get_pixelv(p).r


func janelas_mortas(c: Vector2) -> bool:
	return _foto.get_pixelv(_ponto_de(c)).g > 0.5


func crescendo() -> bool:
	return not _frentes.is_empty()


## Um quarteirão caiu: a mancha sai do marco e toma a parte dele.
func tomar_quarteirao(l: Planta, i: int, na_hora := false) -> void:
	var q: Dictionary = l.quarteiroes[i]
	_abrir({"lugar": l, "q": i, "de": q["c"], "caixa": l.retangulo().grow(4.0), "forca": float(_regra["ate_o_dobre"]) / 100.0}, na_hora)


## O dobre acabou: o lugar inteiro, e mais um tanto de campo em volta.
func tomar_lugar(l: Planta, na_hora := false) -> void:
	_abrir({"lugar": l, "q": -1, "de": l.praca["c"], "caixa": l.retangulo().grow(float(_regra["passa_da_borda_m"])), "forca": 1.0}, na_hora)


## O lugar foi retomado (ou o jogo recomeçou).
func limpar(l: Planta) -> void:
	_frentes = _frentes.filter(func(f: Dictionary) -> bool: return f["lugar"] != l)
	var r := _em_pontos(l.retangulo().grow(float(_regra["passa_da_borda_m"]) + 2.0))
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x):
			var antes := _foto.get_pixel(x, y)
			_foto.set_pixel(x, y, Color(0, 0, antes.b, antes.a))
	textura.update(_foto)


# --- evento e rasto: canais à parte, a corrupção de baixo não se perde ---

func do_evento(c: Vector2) -> float:
	return _foto.get_pixelv(_ponto_de(c)).b


func do_rasto(c: Vector2) -> float:
	return _foto.get_pixelv(_ponto_de(c)).a


## Pinta à volta de `dentro`, até `alem` metros da borda dela. `borda`: em quantos metros a cor cai de 1 a 0 (0 = na distância toda).
func pintar(canal: int, dentro: Rect2, alem: float, borda := 0.0, na_hora := false, valor := 1.0) -> void:
	var t := {"canal": canal, "dentro": dentro, "alem": alem, "borda": borda if borda > 0.0 else alem, "valor": valor, "pontos": _em_pontos(dentro.grow(alem + METROS)), "n": 0}
	_usado[canal] = (t["pontos"] as Rect2i).merge(_usado[canal]) if _usado.has(canal) else t["pontos"]
	if na_hora:
		_passar(t, (t["pontos"] as Rect2i).get_area())
		textura.update(_foto)
	else:
		_tarefas.append(t)


## Um canal inteiro a zero, já.
func apagar(canal: int) -> void:
	_tarefas = _tarefas.filter(func(t: Dictionary) -> bool: return t["canal"] != canal)
	var bytes := _foto.get_data()
	var r: Rect2i = _usado.get(canal, Rect2i())
	for y in range(r.position.y, r.end.y):
		var linha := (y * _foto.get_width() + r.position.x) * 4 + canal
		for i in range(linha, linha + r.size.x * 4, 4):
			bytes[i] = 0
	_usado.erase(canal)
	_foto.set_data(_foto.get_width(), _foto.get_height(), false, Image.FORMAT_RGBA8, bytes)
	textura.update(_foto)


func pintando() -> bool:
	return not _tarefas.is_empty()


## Verdadeiro quando a tarefa acabou.
func _passar(t: Dictionary, quantos: int) -> bool:
	var r: Rect2i = t["pontos"]
	var dentro: Rect2 = t["dentro"]
	var n: int = t["n"]
	var ate := mini(n + quantos, r.get_area())
	while n < ate:
		var p := r.position + Vector2i(n % r.size.x, n / r.size.x)
		n += 1
		var c := Vector2(_canto.x + (p.x + 0.5) * METROS, -(_canto.y + (p.y + 0.5) * METROS))
		var v := clampf((float(t["alem"]) - c.distance_to(c.clamp(dentro.position, dentro.end))) / float(t["borda"]), 0.0, 1.0)
		if v > 0.0:
			var antes := _foto.get_pixelv(p)
			antes[t["canal"]] = maxf(antes[t["canal"]], v) if float(t["valor"]) > 0.0 else 0.0
			_foto.set_pixelv(p, antes)
	t["n"] = n
	return n >= r.get_area()


func _abrir(f: Dictionary, na_hora: bool) -> void:
	var r := _em_pontos(f["caixa"])
	var de: Vector2 = f["de"]
	var longe := 0.0
	var caixa: Rect2 = f["caixa"]
	for canto: Vector2 in [caixa.position, caixa.end, Vector2(caixa.position.x, caixa.end.y), Vector2(caixa.end.x, caixa.position.y)]:
		longe = maxf(longe, canto.distance_to(de))
	if f["q"] >= 0:
		longe = minf(longe, 48.0)
	f.merge({"pontos": r, "n": 0, "t": 0.0, "longe": longe + 3.0})
	if na_hora:
		f["t"] = 1.0e6
		_pintar(f, r.get_area())
		textura.update(_foto)
	else:
		_frentes.append(f)


## Chame uma vez por quadro.
func passo(delta: float) -> void:
	if not _tarefas.is_empty():
		if _passar(_tarefas[0], DO_EVENTO_POR_QUADRO):
			_tarefas.pop_front()
		if _frentes.is_empty():
			textura.update(_foto)
	if _frentes.is_empty():
		return
	for f: Dictionary in _frentes.duplicate():
		f["t"] = float(f["t"]) + delta
		if _pintar(f, POR_QUADRO) and float(f["t"]) > float(_regra["espalha_s"]):
			if f.has("ultima"):
				_frentes.erase(f)
			f["ultima"] = true
	textura.update(_foto)


## Pinta os próximos pontos da caixa. Verdadeiro quando deu a volta inteira.
func _pintar(f: Dictionary, quantos: int) -> bool:
	var r: Rect2i = f["pontos"]
	var l: Planta = f["lugar"]
	var raio := float(f["longe"]) * clampf(float(f["t"]) / float(_regra["espalha_s"]), 0.0, 1.0)
	var dentro := l.retangulo().grow(1.0)
	var de: Vector2 = f["de"]
	var area := r.get_area()
	var n: int = f["n"]
	for k in mini(quantos, area):
		var p := r.position + Vector2i(n % r.size.x, n / r.size.x)
		n = (n + 1) % area
		var c := Vector2(_canto.x + (p.x + 0.5) * METROS, -(_canto.y + (p.y + 0.5) * METROS))
		var chega := clampf((raio - c.distance_to(de)) / 5.0, 0.0, 1.0)
		if chega <= 0.0 or f["q"] >= 0 and l.quarteirao_em(c) != f["q"]:
			continue
		var fora := c.distance_to(c.clamp(dentro.position, dentro.end))
		var valor := chega * float(f["forca"]) * (1.0 - fora / (f["caixa"] as Rect2).position.distance_to(dentro.position) * 1.42)
		var antes := _foto.get_pixelv(p)
		_foto.set_pixelv(p, Color(maxf(antes.r, valor), 1.0 if chega > 0.6 and fora < 3.0 else antes.g, antes.b, antes.a))
	f["n"] = n
	return n < quantos or quantos >= area


func _ponto_de(c: Vector2) -> Vector2i:
	return Vector2i(((Vector2(c.x, -c.y) - _canto) / METROS).floor()).clamp(Vector2i.ZERO, _foto.get_size() - Vector2i.ONE)


func _em_pontos(caixa: Rect2) -> Rect2i:
	var a := _ponto_de(Vector2(caixa.position.x, caixa.end.y))
	var b := _ponto_de(Vector2(caixa.end.x, caixa.position.y))
	return Rect2i(a, b - a + Vector2i.ONE)
