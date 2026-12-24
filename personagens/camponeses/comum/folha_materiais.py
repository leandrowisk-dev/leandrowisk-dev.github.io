"""Fotos com o material final, tiradas do `.glb` entregue na pasta do personagem (lido de uma cópia): quadro 1 do `idle-loop`
e, no tpose, a pose de repouso.

    python3 personagens/camponeses/comum/folha_materiais.py <slug> tomar  <cheia|leve> [de] [ate]   # tira as fotos que faltam
    python3 personagens/camponeses/comum/folha_materiais.py <slug> montar                           # monta materiais.png, preview.png e tpose.png
    python3 personagens/camponeses/comum/folha_materiais.py dupla  montar                           # monta camponeses/dupla.png
"""
import importlib.util
import pathlib
import shutil
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI.parent), str(AQUI.parents[2] / "estudio")]
from comum import materiais as MT                             # noqa: E402

PERS = AQUI.parents[1]
FOTOS = MT.TRABALHO / "fotos"
A = (0, -.10, .87)
CORPO = [("frente", 0, 6, A, 1.36, 0), ("costas", 180, 8, A, 1.36, 0), ("3/4", 32, 10, A, 1.36, 0), ("câmera do jogo, 52 graus", 14, 52, (0, -.12, .92), 1.36, 0)]


def fotos(slug):
    """[(arquivo, título, az, el, alvo, largura, px, amostras, tipo)] de cada versão."""
    s = importlib.util.spec_from_file_location("_mat_" + slug.replace("-", "_"), PERS / slug / "materiais.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    r = {}
    G = getattr(m, "LARGURA", 0)                             # quem tem arma atravessada pede quadro mais largo, no centro dela
    dx = m.CENTRO_X if G else -.12
    dz = getattr(m, "SOBE", 0)                               # quem tem arma acima da cabeça sobe o quadro
    tp = getattr(m, "TPOSE", ((0, -.05, .86), 1.95))
    for v in ("cheia", "leve"):
        L = [(f"{v}_{i}", f"{v}: {t}" if i == 0 else t, az, el, (al[0] + m.CENTRO_X, al[1], al[2] + dz), max(la, G), (640, 860), 20, "") for i, (t, az, el, al, la, _) in enumerate(CORPO)]
        L += [(f"{v}_c{i}", ("leve: " if v == "leve" else "") + t, az, el, al, la, (640, 640), 24, lz) for i, (t, az, el, al, la, lz) in enumerate(m.CLOSES if v == "cheia" else m.CLOSES_LEVE)]
        if v == "cheia":
            L += [("dupla_frente_cheia", "", 14, 6, (dx, -.10, .87 + dz), max(1.62, G), (900, 1125), 24, ""), ("dupla_cima_cheia", "", 14, 52, (dx, -.12, .92 + dz), max(1.62, G), (900, 1125), 24, ""), ("preview", "", getattr(m, "PREVIEW", 28), 8, (dx, -.06, .87 + dz), max(1.62, G), (900, 1200), 40, ""), ("tpose", "", 0, 6, *tp, (1200, 1200), 24, "tpose")]
        r[v] = L
    return r


def como_no_jogo(ob):
    """Uma face só, como no motor: a câmera atravessa o avesso, e o avesso virado para a luz não faz sombra. Sem a segunda parte,
    a face que está 1 mm atrás de um avesso saía preta no Cycles (os pontos pretos da gola do Estêvão na leve). Material de duas
    faces (o normal desde a segunda dupla) fica como está: o motor também mostra o avesso."""
    for m in ob.data.materials:
        if not m.use_backface_culling:
            continue
        N, L = m.node_tree.nodes, m.node_tree.links
        sai = next(x for x in N if x.type == "OUTPUT_MATERIAL")
        de = sai.inputs["Surface"].links[0].from_socket
        g, t, x, lp = (N.new(k) for k in ("ShaderNodeNewGeometry", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader", "ShaderNodeLightPath"))

        def conta(op, a, b):
            n = N.new("ShaderNodeMath")
            n.operation = op
            for i, q in enumerate((a, b)):
                if isinstance(q, (int, float)):
                    n.inputs[i].default_value = q
                else:
                    L.new(q, n.inputs[i])
            return n.outputs[0]
        b = g.outputs["Backfacing"]
        colado = conta("LESS_THAN", lp.outputs["Ray Length"], .004)      # lâmina fina: a face de trás, a décimos de mm, granulava a da frente
        sombra = conta("MULTIPLY", conta("MAXIMUM", conta("SUBTRACT", 1, b), colado), lp.outputs["Is Shadow Ray"])
        L.new(conta("ADD", conta("MULTIPLY", b, lp.outputs["Is Camera Ray"]), sombra), x.inputs[0])
        L.new(de, x.inputs[1])
        L.new(t.outputs[0], x.inputs[2])
        L.new(x.outputs[0], sai.inputs["Surface"])


def paineis():
    """Estúdio de metal: painéis claros e vãos escuros em volta, que é o que a lâmina reflete."""
    import bpy
    w = bpy.context.scene.world.node_tree
    N, L = w.nodes, w.links
    out = next(n for n in N if n.type == "OUTPUT_WORLD")
    bg, tc, sp, ma, rp = (N.new(k) for k in ("ShaderNodeBackground", "ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMath", "ShaderNodeValToRGB"))
    at = N.new("ShaderNodeMath")
    at.operation = "ARCTAN2"
    L.new(tc.outputs["Generated"], sp.inputs[0])
    L.new(sp.outputs[0], at.inputs[0])
    L.new(sp.outputs[1], at.inputs[1])
    ma.operation = "PINGPONG"
    L.new(at.outputs[0], ma.inputs[0])
    ma.inputs[1].default_value = .55
    e = rp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = .50, (.05, .055, .065, 1), .66, (1.5, 1.5, 1.55, 1)
    n = N.new("ShaderNodeMath")
    n.operation = "DIVIDE"
    L.new(ma.outputs[0], n.inputs[0])
    n.inputs[1].default_value = .55
    L.new(n.outputs[0], rp.inputs[0])
    L.new(rp.outputs[0], bg.inputs[0])
    lp, mx, fu = (N.new(k) for k in ("ShaderNodeLightPath", "ShaderNodeMixShader", "ShaderNodeBackground"))
    fu.inputs[0].default_value = (.0225, .0262, .0395, 1)      # a câmera vê o fundo escuro de sempre
    gl, am = N.new("ShaderNodeMixShader"), N.new("ShaderNodeBackground")
    am.inputs[0].default_value = (.27, .29, .36, 1)            # o pano recebe a luz de sempre; só o reflexo vê os painéis
    L.new(lp.outputs["Is Glossy Ray"], gl.inputs[0])
    L.new(am.outputs[0], gl.inputs[1])
    L.new(bg.outputs[0], gl.inputs[2])
    L.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
    L.new(gl.outputs[0], mx.inputs[1])
    L.new(fu.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs["Surface"])


def abrir_glb(slug, versao, repouso=False):
    """Importa uma cópia do .glb da pasta numa cena vazia. Devolve a malha. Enquanto o Animador não entregou as ações, a pose parada
    vem da cena da etapa `base` (mesma malha, mesmos mapas)."""
    import bpy
    if not repouso and not MT._animado(PERS / slug / (MT.nome(slug, versao) + ".glb")):
        return MT.abrir(slug, versao)[0]
    d = FOTOS / slug
    d.mkdir(parents=True, exist_ok=True)
    f = shutil.copy(PERS / slug / (MT.nome(slug, versao) + ".glb"), d)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(f))
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    ob = max((o for o in bpy.data.objects if o.type == "MESH" and o.find_armature() == arm), key=lambda o: len(o.data.vertices))
    for o in bpy.data.objects:                                # o importador cria uma esfera para desenhar os ossos
        o.hide_render = o is not ob
    ad = arm.animation_data
    if ad:
        for n in ad.nla_tracks:
            n.mute = True
        ad.action = None
    for b in arm.pose.bones:
        b.matrix_basis.identity()
    if ad and not repouso:
        a = next(a for a in bpy.data.actions if a.name.startswith("idle-loop"))
        ad.action = a
        if ad.action_slot is None:
            ad.action_slot = a.slots[0]
        bpy.context.scene.frame_set(int(a.frame_range[0]))
    bpy.context.view_layer.update()
    return ob


def tomar(slug, versao, de=0, ate=99):
    import bpy
    from comum import vista as VI
    d = FOTOS / slug
    d.mkdir(parents=True, exist_ok=True)
    L = fotos(slug)[versao][int(de):int(ate)]
    for tipo in ("", "paineis", "tpose"):
        q = [f for f in L if f[8] == tipo]
        if not q:
            continue
        ob = abrir_glb(slug, versao, tipo == "tpose")
        como_no_jogo(ob)
        luz = VI.estudio()
        for o in luz[2:]:                                     # contraluz larga como um painel: ponto de sol estourava a lâmina inteira
            o.data.angle = 1.0
        if tipo == "paineis":
            paineis()
        else:                                                 # painel do reflexo menos forte: com 2,6 a lâmina virava uma mancha branca
            next(n for n in bpy.context.scene.world.node_tree.nodes if n.type == "VALTORGB").color_ramp.elements[1].color = (1.2, 1.2, 1.2, 1)
        s = bpy.context.scene
        s.render.use_persistent_data = True
        s.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
        s.cycles.denoising_prefilter = "ACCURATE"
        s.cycles.sample_clamp_direct = 8                      # lâmina estourada confunde o limpador de ruído
        for n, _, az, el, al, la, px, am, _ in q:
            VI.foto(d / f"{n}.png", az, el, al, la, px, am, True)
            MT.diz(slug, n)


def montar(slug):
    from PIL import Image, ImageDraw
    from comum.vista import _fonte
    if slug == "dupla":
        from comum import dupla
        import tempfile
        for s in ("constanca-gil", "estevao-gil"):
            t = pathlib.Path(tempfile.gettempdir()) / "camponeses" / s
            t.mkdir(parents=True, exist_ok=True)
            for f in (FOTOS / s).glob("dupla_*.png"):
                shutil.copy(f, t / f.name)
        dupla.folha(["constanca-gil", "estevao-gil"], AQUI.parent / "dupla.png")
        return
    d, F = FOTOS / slug, fotos(slug)
    linhas = [[f for f in F[v] if f[0].startswith(v + "_") and (f[0][len(v) + 1] == "c") == c] for v, c in (("cheia", False), ("cheia", True), ("leve", False), ("leve", True))]
    linhas = [li[i:i + 4] for li in linhas for i in range(0, len(li), 4)]
    T = Image.new("RGB", (4 * 640, sum(li[0][6][1] for li in linhas)), "#2A2D3A")
    g, y = ImageDraw.Draw(T), 0
    for li in linhas:
        for k, f in enumerate(li):
            T.paste(Image.open(d / f"{f[0]}.png").convert("RGB"), (k * 640, y))
            g.text((k * 640 + 12, y + 10), f[1], fill="#D8DCE8", font=_fonte(17))
        y += li[0][6][1]
    T.save(PERS / slug / "materiais.png", optimize=True)
    for n in ("preview", "tpose"):
        shutil.copy(d / f"{n}.png", PERS / slug / f"{n}.png")


if __name__ == "__main__":
    slug, acao, *r = sys.argv[1:]
    tomar(slug, *r) if acao == "tomar" else montar(slug)
