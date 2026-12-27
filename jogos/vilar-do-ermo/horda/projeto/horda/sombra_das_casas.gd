class_name SombraDasCasas
extends RefCounted
## A sombra das casas numa imagem só, feita uma vez por região: para cada raio de sol que chega ao chão, até que altura uma casa o tapa.
## A multidão lê um ponto dela por vértice e não paga a passada de sombra do motor. O sol do jogo não anda; se andar, refaz-se.
## As casas entram como caixas (corpo e telhado), que é o que se nota num camponês a 14 m da câmera.

const CELULA := 0.4
const ALTO := 12.0
## O que não faz sombra que se note, ou a folhagem, que no jogo também não a faz.
const SEM := ["castanheiro", "amieiro", "salgueiro", "carvalho_torto", "mata"]

var largura := 0
var fundo := 0
var alturas := PackedByteArray()
var _k := Vector2.ZERO


## `sol_para` = direção do chão para o sol.
func _init(tamanho: Vector2, pecas: Array[Dictionary], sol_para: Vector3) -> void:
	largura = ceili(tamanho.x / CELULA)
	fundo = ceili(tamanho.y / CELULA)
	alturas.resize(largura * fundo)
	_k = Vector2(sol_para.x, sol_para.z) / sol_para.y
	for q in pecas:
		if q["oque"] in SEM:
			continue
		var c: Vector2 = q["c"]
		var m: Vector2 = q["meia"]
		var g: float = q["giro"]
		var alto: float = q["alto"]
		match q["oque"]:
			"casa":
				_caixa(c, m, g, alto)
				_caixa(c, Vector2(m.x, m.y * 0.55), g, alto + m.y * 0.42)
				_caixa(c, Vector2(m.x, m.y * 0.2), g, alto + m.y * 0.72)
			"igreja":
				_caixa(c, m, g, alto * 0.6)
				_caixa(c, Vector2(m.x * 0.74, m.y), g, alto)
				_caixa(c, Vector2(m.x * 0.35, m.y), g, alto + m.x * 0.25)
				_caixa(c + Vector2(-m.x + 0.9, m.y - 1.6).rotated(-g), Vector2.ONE * 1.3, g, alto * 1.75)
			_:
				_caixa(c, m, g, Regiao.topo_de(q))


func _caixa(c: Vector2, m: Vector2, g: float, h: float) -> void:
	var co := cos(g)
	var se := sin(g)
	var volta := Vector2(m.x * absf(co) + m.y * absf(se), m.x * absf(se) + m.y * absf(co))
	var r := Rect2(c - volta, volta * 2.0)
	r = r.merge(Rect2(r.position - _k * h, r.size))  # a sombra cai para o lado contrário ao sol
	var v := Vector2(_k.x * co - _k.y * se, _k.x * se + _k.y * co)
	for y in range(maxi(int(-r.end.y / CELULA), 0), mini(int(-r.position.y / CELULA) + 1, fundo - 1) + 1):
		for x in range(maxi(int(r.position.x / CELULA), 0), mini(int(r.end.x / CELULA) + 1, largura - 1) + 1):
			# o raio que toca o chão aqui: entra na caixa a que altura, e sai a que altura?
			var d := Vector2((x + 0.5) * CELULA, -(y + 0.5) * CELULA) - c
			var o := Vector2(d.x * co - d.y * se, d.x * se + d.y * co)
			var entra := 0.0
			var sai := h
			for e in 2:
				if absf(v[e]) < 0.0001:
					if absf(o[e]) > m[e]:
						sai = -1.0
					continue
				var a := (-m[e] - o[e]) / v[e]
				var b := (m[e] - o[e]) / v[e]
				entra = maxf(entra, minf(a, b))
				sai = minf(sai, maxf(a, b))
			if sai > entra:
				var i := y * largura + x
				alturas[i] = maxi(alturas[i], mini(int(sai / ALTO * 255.0), 255))


func textura() -> ImageTexture:
	return ImageTexture.create_from_image(Image.create_from_data(largura, fundo, false, Image.FORMAT_R8, alturas))


## Está à sombra neste ponto? (para os testes; o desenho faz a mesma conta na placa)
func tapa(onde: Vector3) -> bool:
	var pe := Vector2(onde.x, onde.z) - _k * onde.y
	var x := int(pe.x / CELULA)
	var y := int(-pe.y / CELULA)
	return x >= 0 and y >= 0 and x < largura and y < fundo and alturas[y * largura + x] / 255.0 * ALTO > onde.y
