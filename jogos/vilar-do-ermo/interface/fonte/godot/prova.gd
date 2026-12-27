extends Control
var tit: Font; var txt: Font; var num: Font
func P(n: String) -> Texture2D: return load("res://pecas/" + n)
func letra(n: String) -> Font:
	var v := FontVariation.new(); v.base_font = load("res://letras/" + n + ".ttf")
	v.opentype_features = {TextServerManager.get_primary_interface().name_to_tag("lnum"): 1}
	return v
func fig(n: String, x: float, y: float, w: float, h: float, cor := Color.WHITE) -> TextureRect:
	var t := TextureRect.new(); t.texture = P(n); t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.position = Vector2(x, y); t.size = Vector2(w, h); t.modulate = cor; add_child(t); return t
func dizer(s: String, x: float, y: float, f: Font, tam: int, cor := Color("f0ead8")) -> Label:
	var l := Label.new(); l.text = s; l.position = Vector2(x, y); l.add_theme_font_override("font", f); l.add_theme_font_size_override("font_size", tam); l.add_theme_color_override("font_color", cor); add_child(l); return l
func quadro(x: float, y: float, w: float, h: float, b: StyleBox) -> void:
	var p := Panel.new(); p.position = Vector2(x, y); p.size = Vector2(w, h); p.add_theme_stylebox_override("panel", b); add_child(p)
func botao(s: String, x: float, y: float, w: float, h: float, fechado := false, viva := false) -> void:
	var b := Button.new(); b.text = s; b.position = Vector2(x, y); b.size = Vector2(w, h); b.disabled = fechado; b.toggle_mode = viva; b.button_pressed = viva
	add_child(b)
func _ready() -> void:
	tit = letra("Almendra-700"); txt = letra("AlegreyaSans-700"); num = letra("AlegreyaSans-800")
	var c := Vector2(60, 60); var chapa := P("fundo/chapa.jpg")
	var th := Theme.new(); th.default_font = txt; th.default_font_size = 22
	for par: Array in [["normal", "normal"], ["hover", "normal"], ["pressed", "tocada"], ["disabled", "fechada"], ["hover_pressed", "viva"]]:
		th.set_stylebox(par[0], "Button", CaixaRelicario.nova(P("laje/%s.png" % par[1]), c))
	th.set_stylebox("focus", "Button", StyleBoxEmpty.new())
	th.set_font("font", "Button", tit); th.set_font_size("font_size", "Button", 27)
	th.set_color("font_color", "Button", Color("f0ead8")); th.set_color("font_disabled_color", "Button", Color("8d908c"))
	theme = th
	fig("fundo/veludo.jpg", 0, 0, 1280, 720)
	botao("Herói", 22, 3, 128, 70); botao("Habilidades", 156, 3, 182, 70); botao("Fechado", 344, 3, 140, 70, true)
	quadro(500, 3, 116, 70, CaixaRelicario.nova(P("laje/viva.png"), c)); dizer("Mapa", 530, 18, tit, 27)
	quadro(20, 100, 320, 408, CaixaRelicario.nova(P("moldura/grossa.png"), Vector2(256, 256), 0.5, 11, chapa))
	quadro(370, 100, 240, 300, CaixaRelicario.nova(P("moldura/fina.png"), Vector2(136, 136), 0.5, 6, chapa))
	quadro(370, 420, 240, 88, CaixaRelicario.nova(P("moldura/fio.png"), Vector2(96, 96), 0.5, 5, chapa))
	dizer("Báculo do Abade", 50, 120, tit, 34, Color("ff8a2a")); dizer("Cajado lendário 30 · 1.240", 60, 165, txt, 24); dizer("+36% 1234567890", 60, 205, num, 30)
	quadro(40, 260, 280, 76, CaixaRelicario.nova(P("laje/escolhida.png"), c)); fig("simbolo/grupo.png", 56, 281, 34, 34, Color("5fe6b8")); dizer("Alcança mais longe", 100, 278, tit, 24)
	quadro(40, 560, 336, 100, CaixaRelicario.nova(P("botao/principal_normal.png"), Vector2(150, 70), 0.5)); dizer("Vestir", 156, 580, tit, 42, Color("2a1a0c"))
	var q := ["vazia", "comum", "magico", "raro", "lendario"]; var it := ["", "pes_t1", "bracos_t4", "peito_t4", "arma_t4"]; var cor := [Color.WHITE, Color.WHITE, Color("6fa8ff"), Color("ffd84a"), Color("ff8a2a")]
	for i in 5:
		var x := 640.0 + i * 100; fig("casa/fundo.png", x, 100, 84, 84)
		if i: fig("queda/halo.png", x + 4, 104, 76, 76, Color(cor[i], 0.45))
		if i: fig("item/%s.png" % it[i], x + 5, 105, 74, 74)
		fig("casa/%s.png" % q[i], x, 100, 84, 84)
		for k in maxi(0, i - 1): fig("simbolo/losango.png", x + 11 + k * 13, 111, 12, 12, cor[i])
	fig("casa/escolhida.png", 1040 - 8, 92, 100, 100)
	for k: Array in [["vida", 500], ["mana", 780]]:
		var o := TextureProgressBar.new(); o.texture_under = P("orbe/vazio.png"); o.texture_progress = P("orbe/%s.png" % k[0]); o.texture_over = P("orbe/vidro.png")
		o.fill_mode = TextureProgressBar.FILL_BOTTOM_TO_TOP; o.max_value = 100; o.value = 70 if k[0] == "vida" else 45; o.scale = Vector2(0.5, 0.5); o.position = Vector2(k[1] - 64, 640 - 64); add_child(o)
		fig("orbe/aro.png", k[1] - 72.5, 640 - 72.5, 145, 145)
	for d: Array in [["redondo", "estalar", 700, 300, 94, 0.0, 0, true], ["redondo", "avancar", 820, 300, 94, 0.62, 4, true], ["redondo", "cortejo", 940, 300, 94, 0.0, 0, false], ["suprema", "trevas", 1070, 300, 112, 0.0, 0, true], ["atacar", "atacar", 1174, 612, 156, 0.0, 0, true]]:
		var b := BotaoDeLuta.new(); b.aro = P("botao/%s.png" % d[0]); b.icone = P("habilidade/%s.png" % d[1]); b.lado = d[4]; b.falta = d[5]; b.segundos = d[6]; b.tem_mana = d[7]; b.letra = num; b.conta = P("botao/conta.png"); b.sem_mana = P("botao/sem_mana.png"); b.position = Vector2(d[2], d[3]) - Vector2.ONE * d[4] / 2.0
		if d[0] == "suprema": var h := fig("queda/halo.png", 1070 - 100, 200, 200, 200, Color("37ffc0")); h.show_behind_parent = false
		add_child(b)
	for i in 3:
		var w: float = [22, 34, 58][i]; var h: float = [70, 130, 200][i]; var x := 700.0 + i * 100; var y := 600.0 - 20
		fig("queda/halo.png", x - 50, y - 16, 100, 34, [Color("6fa8ff"), Color("ffd84a"), Color("ff8a2a")][i]); fig("queda/feixe.png", x - w / 2, y - h, w, h, [Color("6fa8ff"), Color("ffd84a"), Color("ff8a2a")][i])
	fig("queda/aro.png", 900 - 86, 580 - 42, 172, 84, Color("ff8a2a"))
	for i in 5: fig("casa/grau%s.png" % ("" if i < 3 else "_vazio"), 60 + i * 34, 360, 30, 30)
	fig("moldura/fio_divisor.png", 50, 410, 264, 13)
	await get_tree().create_timer(0.5).timeout
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("user://prova.png")
	print("desenhos ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " textura MB ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / 1e6)
	get_tree().quit()
