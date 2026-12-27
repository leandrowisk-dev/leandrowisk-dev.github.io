class_name BotaoDeLuta
extends Control
## Botão redondo da luta. `lado` é o que se toca; o aro do arquivo passa um pouco para fora.

const SOBRA := 400.0 / 374.0
var lado := 94.0
var aro: Texture2D
var icone: Texture2D
var letra: Font
var conta: Texture2D
var sem_mana: Texture2D
var falta := 0.0                  ## 0 = pronto, 1 = acabou de usar
var segundos := 0
var tem_mana := true
var _cinza: ShaderMaterial


func _ready() -> void:
	custom_minimum_size = Vector2(lado, lado)
	size = custom_minimum_size
	var c := size / 2.0
	var e := lado * SOBRA
	_folha(aro, c, e)
	var i := _folha(icone, c, e * 0.78)
	if falta > 0.0 or not tem_mana:
		var s := Shader.new()
		s.code = "shader_type canvas_item; void fragment() { float l = dot(COLOR.rgb, vec3(.3, .59, .11)); COLOR.rgb = mix(COLOR.rgb, vec3(l), .85) * .8; }"
		_cinza = ShaderMaterial.new()
		_cinza.shader = s
		i.material = _cinza
	var v := Control.new()        # a fatia e o número ficam por cima do ícone
	v.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	v.mouse_filter = MOUSE_FILTER_IGNORE
	v.draw.connect(_por_cima.bind(v))
	add_child(v)


func _folha(t: Texture2D, c: Vector2, l: float) -> TextureRect:
	var n := TextureRect.new()
	n.texture = t
	n.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	n.mouse_filter = MOUSE_FILTER_IGNORE
	n.size = Vector2(l, l)
	n.position = c - n.size / 2.0
	add_child(n)
	return n


func _por_cima(v: Control) -> void:
	var c := size / 2.0
	var r := lado * SOBRA * 0.345
	if falta > 0.0:
		var p := PackedVector2Array([c])
		for k in 33:
			p.append(c + Vector2.from_angle(-PI / 2.0 + TAU * falta * k / 32.0) * r)
		v.draw_colored_polygon(p, Color(0, 0, 0, 0.66))
		var n := lado * 0.44
		var m := c + Vector2(0, r - n * 0.12)
		v.draw_texture_rect(conta, Rect2(m - Vector2(n, n) / 2.0, Vector2(n, n)), false, Color("cfd8d6"))
		var tam := int(n * 0.74)
		var t := str(segundos)
		var w := letra.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x
		v.draw_string(letra, m + Vector2(-w / 2.0, tam * 0.34), t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam)
	elif not tem_mana:
		v.draw_texture_rect(sem_mana, Rect2(c + Vector2(-15, r - 22), Vector2(30, 38)), false)
