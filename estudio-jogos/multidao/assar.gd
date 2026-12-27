extends SceneTree
## Transforma um modelo leve aprovado em gente de multidão. Não modela nada: só reduz a malha e grava a animação.
## Chamado por `multidao.py`, em duas idas, com `cozer.py` no meio:
##   godot --headless --path <projeto> --script <isto> -- --malhas --bruto=<pasta> --gente=<slug>:<triângulos>,...
##   godot --headless --path <projeto> --script <isto> -- --bruto=<pasta> --gente=...
## A 1ª reduz e abre uma costura nova (reduzir com a antiga para em 2.000 a 3.200 triângulos: as emendas da pintura travam).
## A 2ª junta tudo em res://multidao/: <slug>.res (malha para o MultiMesh, dois ossos por canto em CUSTOM0), <slug>_ossos.res
## (uma linha por quadro, três pontos por osso), <slug>_cor.res (cor já com a sombra das dobras) e <slug>.json (as ações).

## Quadros por segundo a que a ação é lida. Só ficam os que fazem falta: entre dois guardados, a mistura do sombreador não afasta
## nenhum ponto do corpo mais do que ERRO_M do movimento lido. Um parado longo fica com poucos, o golpe com quase todos.
const LIDA_POR_S := 30.0
const ERRO_M := 0.03
## À volta de cada osso, onde se mede o erro: a carne que ele leva.
const EM_VOLTA := 0.16
const PASTA := "res://multidao"
## Onde o olho procura primeiro: a redução gasta mais triângulos aqui. [pedaço do nome do osso, quanto vale a mais]
const VALE_MAIS := [["Head", 2.2], ["Foot", 1.8], ["Toe", 1.8], ["sec_arma", 1.6], ["cabeca", 1.6], ["queixo", 1.6], ["orelha", 1.6]]

var _bruto := ""


func _initialize() -> void:
	await process_frame  # antes disto nada está na árvore, e as ações não mexem nos ossos
	var gente: PackedStringArray = []
	var so_malhas := false
	for a in OS.get_cmdline_user_args():
		if a == "--malhas":
			so_malhas = true
		elif a.begins_with("--bruto="):
			_bruto = a.trim_prefix("--bruto=")
		elif a.begins_with("--gente="):
			gente = a.trim_prefix("--gente=").split(",")
	DirAccess.make_dir_recursive_absolute(PASTA)
	for quem in gente:
		if so_malhas:
			_abrir_malha(quem.get_slice(":", 0), int(quem.get_slice(":", 1)))
		else:
			_assar(quem.get_slice(":", 0))
	quit()


func _assar(slug: String) -> void:
	var par := _cena(slug)
	var cena: Node3D = par[0]
	var malha: MeshInstance3D = par[1]
	var esq: Skeleton3D = cena.find_children("*", "Skeleton3D", true, false)[0]
	var toca: AnimationPlayer = cena.find_children("*", "AnimationPlayer", true, false)[0]
	var pronta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("%s/%s_pronta.json" % [_bruto, slug]))
	toca.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var a := _malha_pronta(pronta)
	_prender_os_dedos(a, toca, esq, malha.skin)
	var usados: Array[int] = []
	for v: Array in _dois_pesos(a):
		for b: int in [v[0], v[1]]:
			if b not in usados:
				usados.append(b)
	usados.sort()
	ResourceSaver.save(_de_multidao(a, usados), "%s/%s.res" % [PASTA, slug], ResourceSaver.FLAG_COMPRESS)
	_cor(slug)

	var ficha := {"triangulos": (a[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3, "duas_faces": pronta.get("duas_faces", false), "clipes": {}, "pontos": {}}
	for osso: String in pronta.get("pontos", []):
		ficha["pontos"][osso] = []
	var linhas: Array[PackedFloat32Array] = []
	var centros: Array[Vector3] = []
	for b in usados:
		centros.append(malha.skin.get_bind_pose(b).affine_inverse().origin)
	var fora: Array = pronta.get("sem", [])
	for nome in toca.get_animation_list():
		if nome in fora:
			continue
		var anim := toca.get_animation(nome)
		var ciclo := anim.loop_mode != Animation.LOOP_NONE
		toca.play(nome, 0.0)
		var n := maxi(1, roundi(anim.length * LIDA_POR_S))
		var lidas: Array[PackedFloat32Array] = []
		var lugares := {}
		for q in n + 1:  # nos ciclos o último repete o primeiro: a mistura entre quadros nunca sai da ação
			toca.seek(0.0 if ciclo and q == n else minf(anim.length * q / n, anim.length - 0.0001), true)
			esq.force_update_all_bone_transforms()
			lidas.append(_ossos(esq, malha.skin, usados))
			for osso: String in ficha["pontos"]:
				lugares[[osso, q]] = _ponto(esq, osso)
		var ficam := _os_que_ficam(lidas, centros)
		ficha["clipes"][nome] = {"linha": linhas.size(), "dura": anim.length, "ciclo": ciclo, "em": ficam.map(func(q: int) -> float: return snappedf(anim.length * q / n, 0.0001))}
		for q: int in ficam:
			linhas.append(lidas[q])
			for osso: String in ficha["pontos"]:
				(ficha["pontos"][osso] as Array).append(lugares[[osso, q]])
	var queda: Dictionary = ficha["clipes"]["death"]
	if linhas[queda["linha"]] == linhas[int(queda["linha"]) + (queda["em"] as Array).size() - 1]:
		push_error("%s: a queda não mexeu os ossos" % slug)
	var larg := usados.size() * 3
	var img := Image.create_from_data(larg, linhas.size(), false, Image.FORMAT_RGBAF, _juntar(linhas).to_byte_array())
	img.convert(Image.FORMAT_RGBAH)
	ResourceSaver.save(ImageTexture.create_from_image(img), "%s/%s_ossos.res" % [PASTA, slug], ResourceSaver.FLAG_COMPRESS)
	var f := FileAccess.open("%s/%s.json" % [PASTA, slug], FileAccess.WRITE)
	f.store_string(JSON.stringify(ficha, "", true, true))
	f.close()
	print("ASSADO %s: %d triângulos, %d ossos, %d quadros" % [slug, ficha["triangulos"], usados.size(), linhas.size()])
	cena.queue_free()


## Salta de quadro em quadro, cada vez o mais longe que o erro deixa.
func _os_que_ficam(lidas: Array[PackedFloat32Array], centros: Array[Vector3]) -> Array[int]:
	var ficam: Array[int] = [0]
	while ficam[-1] < lidas.size() - 1:
		var de := ficam[-1]
		var ate := de + 1
		while ate + 1 < lidas.size() and _erro(lidas, de, ate + 1, centros) <= ERRO_M:
			ate += 1
		ficam.append(ate)
	return ficam


## O maior afastamento, em metros, se entre estes dois quadros só houver a mistura deles.
func _erro(lidas: Array[PackedFloat32Array], de: int, ate: int, centros: Array[Vector3]) -> float:
	var pior := 0.0
	for q in range(de + 1, ate):
		var t := float(q - de) / (ate - de)
		for b in centros.size():
			for canto: Vector3 in [Vector3(EM_VOLTA, 0, 0), Vector3(0, EM_VOLTA, 0), Vector3(0, 0, EM_VOLTA)]:
				var p := centros[b] + canto
				var d := Vector3.ZERO
				for e in 3:
					var k := b * 12 + e * 4
					for j in 4:
						d[e] += (lidas[q][k + j] - lerpf(lidas[de][k + j], lidas[ate][k + j], t)) * (p[j] if j < 3 else 1.0)
				pior = maxf(pior, d.length_squared())
	return sqrt(pior)


func _juntar(linhas: Array[PackedFloat32Array]) -> PackedFloat32Array:
	var tudo := PackedFloat32Array()
	for l in linhas:
		tudo.append_array(l)
	return tudo


func _cena(slug: String) -> Array:
	var elenco: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://dados/elenco.json"))
	var cena: Node3D = (load(elenco[slug]["cena"]) as PackedScene).instantiate()
	root.add_child(cena)
	return [cena, cena.find_children("*", "MeshInstance3D", true, false)[0]]


## Só a forma: solda por posição, reduz (meshoptimizer, o da própria Godot) e abre uma costura nova (xatlas).
func _abrir_malha(slug: String, alvo: int) -> void:
	var par := _cena(slug)
	var dados := (par[1] as MeshInstance3D).mesh.surface_get_arrays(0)
	var pos: PackedVector3Array = dados[Mesh.ARRAY_VERTEX]
	var inchada := _inchar(dados, (par[1] as MeshInstance3D).skin)
	var solda := {}
	var unicos := PackedVector3Array()
	var medida := PackedVector3Array()
	var ind := PackedInt32Array()
	var fora := _escondidos(slug)
	var todos: PackedInt32Array = dados[Mesh.ARRAY_INDEX]
	for t in range(0, todos.size(), 3):
		if _esta(fora, (pos[todos[t]] + pos[todos[t + 1]] + pos[todos[t + 2]]) / 3.0):
			continue
		for i: int in [todos[t], todos[t + 1], todos[t + 2]]:
			if not solda.has(pos[i]):
				solda[pos[i]] = unicos.size()
				unicos.append(pos[i])
				medida.append(inchada[i])
			ind.append(solda[pos[i]])
	var limpo := []
	limpo.resize(Mesh.ARRAY_MAX)
	limpo[Mesh.ARRAY_VERTEX] = medida
	limpo[Mesh.ARRAY_INDEX] = ind
	var st := SurfaceTool.new()
	st.create_from_arrays(limpo)
	var b := SurfaceTool.new()
	b.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in st.generate_lod(1.0, alvo * 3):
		b.add_vertex(unicos[i])
	b.index()
	b.generate_normals()
	var m := b.commit()
	if m.lightmap_unwrap(Transform3D.IDENTITY, 0.01) != OK:
		push_error("%s: não consegui abrir a costura" % slug)
	var a := m.surface_get_arrays(0)
	var f := FileAccess.open("%s/%s.json" % [_bruto, slug], FileAccess.WRITE)
	f.store_string(JSON.stringify({"p": _chato(a[Mesh.ARRAY_VERTEX]), "uv": _chato(a[Mesh.ARRAY_TEX_UV2]), "i": Array(a[Mesh.ARRAY_INDEX])}, "", true, true))
	f.close()
	(par[0] as Node).queue_free()


## Os centros dos triângulos que ninguém vê (`cozer.escondidos`), por casa de 1 cm.
func _escondidos(slug: String) -> Dictionary:
	var casas := {}
	var c: Array = JSON.parse_string(FileAccess.get_file_as_string("%s/%s_escondidos.json" % [_bruto, slug]))
	for i in range(0, c.size(), 3):
		var p := Vector3(c[i], c[i + 1], c[i + 2])
		(casas.get_or_add(Vector3i((p * 100.0).floor()), []) as Array).append(p)
	return casas


func _esta(casas: Dictionary, p: Vector3) -> bool:
	for canto in 8:  # na beira de uma casa pode ter ficado na vizinha
		var q := p + Vector3(canto & 1, canto >> 1 & 1, canto >> 2) * 0.0002 - Vector3.ONE * 0.0001
		if (casas.get(Vector3i((q * 100.0).floor()), []) as Array).any(func(o: Vector3) -> bool: return o.distance_squared_to(p) < 1e-8):
			return true
	return false


## A redução decide pelo tamanho do erro. Com a cabeça e os pés inchados só para essa conta, o erro ali pesa mais e eles ficam.
## Os cantos que sobram são os originais: nada muda de lugar.
func _inchar(dados: Array, pele: Skin) -> PackedVector3Array:
	var pos: PackedVector3Array = dados[Mesh.ARRAY_VERTEX]
	var o: PackedInt32Array = dados[Mesh.ARRAY_BONES]
	var p: PackedFloat32Array = dados[Mesh.ARRAY_WEIGHTS]
	var k := o.size() / pos.size()
	var vezes := {}
	var centro := {}
	for b in pele.get_bind_count():
		for v: Array in VALE_MAIS:
			if String(v[0]) in String(pele.get_bind_name(b)):
				vezes[b] = float(v[1]) - 1.0
				centro[b] = pele.get_bind_pose(b).affine_inverse().origin
	var saida := pos.duplicate()
	for i in pos.size():
		for j in k:
			var b := o[i * k + j]
			if vezes.has(b):
				saida[i] += (pos[i] - (centro[b] as Vector3)) * float(vezes[b]) * p[i * k + j]
	return saida


func _chato(v: Variant) -> Array:
	var s := []
	for p: Variant in v:
		s.append_array([p.x, p.y, p.z] if p is Vector3 else [p.x, p.y])
	return s


## Quanto este osso move a carne, da pose de modelar para a de agora.
func _mexido(esq: Skeleton3D, pele: Skin, b: int) -> Transform3D:
	var nome := pele.get_bind_name(b)
	return esq.get_bone_global_pose(esq.find_bone(nome) if nome != &"" else pele.get_bind_bone(b)) * pele.get_bind_pose(b)


## Os dedos são quase metade dos ossos e, à distância da multidão, não se veem mexer: ficam fechados como no parado e seguem a mão.
func _prender_os_dedos(a: Array, toca: AnimationPlayer, esq: Skeleton3D, pele: Skin) -> void:
	toca.play("idle", 0.0)
	toca.seek(0.0, true)
	esq.force_update_all_bone_transforms()
	var mao_de := {}
	var leva := {}
	for b in pele.get_bind_count():
		for lado: String in ["LeftHand", "RightHand"]:
			var nome := String(pele.get_bind_name(b))
			if lado in nome and not nome.ends_with(lado):
				for m in pele.get_bind_count():
					if String(pele.get_bind_name(m)).ends_with(lado):
						mao_de[b] = m
						leva[b] = _mexido(esq, pele, m).affine_inverse() * _mexido(esq, pele, b)
	var pos: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var normais: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
	var o: PackedInt32Array = a[Mesh.ARRAY_BONES]
	var p: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]
	var k := o.size() / pos.size()
	for i in pos.size():
		var v := Vector3.ZERO
		var n := Vector3.ZERO
		var na_mao := {}
		for j in k:
			var b := o[i * k + j]
			var t: Transform3D = leva.get(b, Transform3D.IDENTITY)
			v += t * pos[i] * p[i * k + j]
			n += t.basis * normais[i] * p[i * k + j]
			# os pesos dos dedos somam-se num só, o da mão
			var dono: int = mao_de.get(b, b)
			if na_mao.has(dono):
				p[int(na_mao[dono])] += p[i * k + j]
				p[i * k + j] = 0.0
			else:
				na_mao[dono] = i * k + j
				o[i * k + j] = dono
		pos[i] = v
		normais[i] = n.normalized()
	a[Mesh.ARRAY_VERTEX] = pos
	a[Mesh.ARRAY_NORMAL] = normais
	a[Mesh.ARRAY_BONES] = o
	a[Mesh.ARRAY_WEIGHTS] = p


## Os dois ossos que mais mandam em cada canto: [osso, osso, peso do primeiro].
func _dois_pesos(a: Array) -> Array:
	var saida := []
	var o: PackedInt32Array = a[Mesh.ARRAY_BONES]
	var p: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]
	var k := o.size() / (a[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()
	for i in o.size() / k:
		var m1 := 0
		var m2 := -1
		for j in range(1, k):
			if p[i * k + j] > p[i * k + m1]:
				m2 = m1
				m1 = j
			elif m2 < 0 or p[i * k + j] > p[i * k + m2]:
				m2 = j
		var soma := p[i * k + m1] + p[i * k + m2]
		saida.append([o[i * k + m1], o[i * k + m2] if p[i * k + m2] > 0.0 else o[i * k + m1], p[i * k + m1] / soma])
	return saida


func _de_multidao(a: Array, usados: Array[int]) -> ArrayMesh:
	var pares := PackedFloat32Array()
	for v: Array in _dois_pesos(a):
		pares.append_array([usados.find(v[0]), usados.find(v[1]), v[2], 0.0])
	var b := a.duplicate()
	b[Mesh.ARRAY_BONES] = null
	b[Mesh.ARRAY_WEIGHTS] = null
	b[Mesh.ARRAY_CUSTOM0] = pares
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, b, [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	return m


## Do esqueleto até a raiz da cena.
func _ate_a_cena(esq: Skeleton3D) -> Transform3D:
	var t := Transform3D.IDENTITY
	var no: Node = esq
	while no is Node3D and no.get_parent() != root:
		t = (no as Node3D).transform * t
		no = no.get_parent()
	return t


func _ossos(esq: Skeleton3D, pele: Skin, usados: Array[int]) -> PackedFloat32Array:
	var linha := PackedFloat32Array()
	var ate := _ate_a_cena(esq)
	for b in usados:
		var t := ate * _mexido(esq, pele, b)
		linha.append_array([t.basis.x.x, t.basis.y.x, t.basis.z.x, t.origin.x, t.basis.x.y, t.basis.y.y, t.basis.z.y, t.origin.y, t.basis.x.z, t.basis.y.z, t.basis.z.z, t.origin.z])
	return linha


## Onde está um osso e para onde olha, sem a escala: [giro x, y, z, w, lugar x, y, z]. É a conta de `Ator.osso_em`.
func _ponto(esq: Skeleton3D, nome: String) -> Array:
	var osso := esq.find_bone(nome)
	if osso < 0:
		push_error("não há o osso %s" % nome)
		return [0, 0, 0, 1, 0, 0, 0]
	var pai := _ate_a_cena(esq) * esq.get_bone_global_pose(esq.get_bone_parent(osso))
	var g := (pai.basis.orthonormalized() * Basis(esq.get_bone_pose_rotation(osso))).get_rotation_quaternion()
	var p := pai * esq.get_bone_pose_position(osso)
	return [g.x, g.y, g.z, g.w, p.x, p.y, p.z].map(func(x: float) -> float: return snappedf(x, 0.0001))


## A malha já com a costura nova, os pesos e a luz de cada canto (feita por `cozer.py`).
func _malha_pronta(d: Dictionary) -> Array:
	var saida := []
	saida.resize(Mesh.ARRAY_MAX)
	saida[Mesh.ARRAY_VERTEX] = _em3(d["p"])
	saida[Mesh.ARRAY_NORMAL] = _em3(d["n"])
	var uv := PackedVector2Array()
	for i in range(0, (d["uv"] as Array).size(), 2):
		uv.append(Vector2(d["uv"][i], d["uv"][i + 1]))
	saida[Mesh.ARRAY_TEX_UV] = uv
	saida[Mesh.ARRAY_BONES] = PackedInt32Array(d["o"])
	saida[Mesh.ARRAY_WEIGHTS] = PackedFloat32Array(d["w"])
	saida[Mesh.ARRAY_INDEX] = PackedInt32Array(d["i"])
	return saida


func _em3(a: Array) -> PackedVector3Array:
	var v := PackedVector3Array()
	for i in range(0, a.size(), 3):
		v.append(Vector3(a[i], a[i + 1], a[i + 2]))
	return v


func _cor(slug: String) -> void:
	var cor := Image.load_from_file("%s/%s.png" % [_bruto, slug])
	cor.generate_mipmaps()
	var final := PortableCompressedTexture2D.new()
	final.keep_compressed_buffer = true  # sem isto a imagem sai vazia
	final.create_from_image(cor, PortableCompressedTexture2D.COMPRESSION_MODE_LOSSY, false, 0.85)
	ResourceSaver.save(final, "%s/%s_cor.res" % [PASTA, slug])
