class_name JanelaDeQuem
extends Control
## Quem atende: a janela de costelas com o retrato, e por baixo o nome, o ofício e a fala. Em tela alta e estreita fica numa faixa.

const RETRATOS := {"Rui": ["rui.png", 1.16, -22.0, "Rui Fragoso", "Ferreiro"], "Aldara": ["aldara.png", 1.0, 34.0, "Aldara Tourém", "Mercadora"]}
const CHAPA := 158.0
## A vela atrás de quem atende.
const VELA := Color(0.80, 0.52, 0.22, 0.6)

var fala := "":
	set(v):
		fala = v
		_fala.text = v
var _quem: Array
var _fala := Estilo.rotulo("", 20)
var _nome: Label
var _oficio: Label


func _init(quem: String) -> void:
	_quem = RETRATOS[quem]
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_nome = Cartao.meio(Estilo.nome(_quem[3], 32))
	_oficio = Cartao.meio(Estilo.rotulo(_quem[4], 21, Estilo.TEXTO_FRACO))
	_fala.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_fala.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_fala.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	for l: Label in [_nome, _oficio, _fala]:
		l.add_theme_constant_override("line_spacing", -2)
		l.set_meta("letra_teto", 1.0)
		add_child(l)
	resized.connect(_arrumar)


func _em_faixa() -> bool:
	return size.x > size.y


func _arrumar() -> void:
	var r := _chapa()
	for l: Label in [_nome, _oficio, _fala]:
		l.custom_minimum_size.x = r.size.x - 28.0  # a largura antes da altura: sem ela o texto media-se letra a letra
	_nome.position = r.position + Vector2(8, 8)
	_nome.size = Vector2(r.size.x - 16.0, 36)
	_oficio.position = r.position + Vector2(8, 42)
	_oficio.size = Vector2(r.size.x - 16.0, 26)
	_fala.position = r.position + Vector2(14, 70)
	_fala.size = Vector2(r.size.x - 28.0, r.size.y - 78.0)
	queue_redraw()


func _chapa() -> Rect2:
	return Rect2(150, 0, size.x - 150.0, size.y) if _em_faixa() else Rect2(16, size.y - CHAPA, size.x - 32.0, CHAPA)


func _draw() -> void:
	Estilo.moldura("fio").por(get_canvas_item(), _chapa())
	var img := Folhas.imagem(_quem[0])
	if _em_faixa():  # só o busto
		var r := Rect2(0, 0, 142, size.y)
		Estilo.moldura("fio").por(get_canvas_item(), r)
		Folhas.por(self, "telas", "halo", r.grow(-6.0), VELA)
		var w: float = img.get_width() * (0.5 if _quem[0] == "rui.png" else 0.56)
		var d := r.grow(-7.0)
		draw_texture_rect_region(img, d, Rect2((img.get_width() - w) / 2.0, img.get_height() * (0.1 if _quem[0] == "rui.png" else 0.0), w, w * d.size.y / d.size.x))
		return
	var alto := size.y - CHAPA
	var k := alto / 472.0  # as medidas são as do desenho, onde a janela tem 472
	var m := size.x / 2.0
	Folhas.por(self, "telas", "halo", Rect2(m - 154.0 * k, 0, 308.0 * k, alto), VELA)
	draw_texture_rect(Folhas.imagem("amendoa.png"), Rect2(m - 160.0 * k, 0, 320.0 * k, alto), false)
	var h := 390.0 * float(_quem[1]) * k
	var w := h * img.get_width() / img.get_height()
	draw_texture_rect(img, Rect2(m - w / 2.0, (24.0 + float(_quem[2])) * k, w, h), false)
	Folhas.no_meio(self, "luta", "conta", Vector2(m, 16.0 * k), 50.0 * k)  # um cravo de ferro no fecho do arco
	Folhas.no_meio(self, "luta", "s_losango", Vector2(m, 16.0 * k), 24.0 * k, Estilo.DESTAQUE)
