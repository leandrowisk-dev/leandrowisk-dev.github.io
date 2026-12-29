"""O relevo das formas finas passado para as malhas do jogo, texel a texel: normal, e as máscaras de que a tinta precisa.

    m = assa(partes, encaixe, versao)   -> {"normal" h x w x 3, "id" h x w, "P" posição em descanso, "tela" coordenadas do cabelo, "cheio"}
"""
import math

import bpy
import numpy as np
from scipy import ndimage as ndi

import montar
import planta
from cavalo import unit
from parte import _arv, da_grelha

IDS = ("vazio", "pele", "olhos", "cabelo", "la_ferrugem", "la_carvao", "saia", "couro_queimado", "correia", "cobre")


def pinta_triangulos(UV, w, h, dono, B, k0):
    """Por texel: triângulo e baricêntricas. v para cima; a imagem tem a linha 0 em cima."""
    X = UV * [w, h]
    X[..., 1] = h - X[..., 1]
    for k, (a, b, c) in enumerate(X):
        x0, y0 = np.maximum(np.floor(np.minimum(np.minimum(a, b), c)).astype(int) - 1, 0)
        x1, y1 = np.minimum(np.ceil(np.maximum(np.maximum(a, b), c)).astype(int) + 1, (w, h))
        d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(d) < 1e-9 or x1 <= x0 or y1 <= y0:
            continue
        x, y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        w1 = ((x - a[0]) * (c[1] - a[1]) - (y - a[1]) * (c[0] - a[0])) / d
        w2 = ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / d
        ok = (w1 >= -1e-6) & (w2 >= -1e-6) & (w1 + w2 <= 1 + 1e-6)
        iy, ix = y[ok].astype(int), x[ok].astype(int)
        dono[iy, ix] = k0 + k
        B[iy, ix] = np.stack([1 - w1[ok] - w2[ok], w1[ok], w2[ok]], -1)


def tangentes(p, m):
    """(tangente, sinal, normal) de cada canto, como as calculam os motores (Mikktspace)."""
    o = montar.objeto(p, m, nome="_t")
    me = o.data
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", p.UV.astype(np.float32).ravel())
    me.calc_tangents()
    n = len(me.loops)
    T, S, N = np.empty(n * 3, np.float32), np.empty(n, np.float32), np.empty(n * 3, np.float32)
    me.loops.foreach_get("tangent", T)
    me.loops.foreach_get("bitangent_sign", S)
    me.loops.foreach_get("normal", N)
    bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.meshes.remove(me)
    return T.reshape(-1, 3, 3).astype(float), S.reshape(-1, 3).astype(float), N.reshape(-1, 3, 3).astype(float)


def da_fina(fina, P, N, longe):
    """Normal da forma fina no ponto mais perto que olha para o mesmo lado."""
    V, M = fina
    d, i = _arv(V).query(P, k=16)
    g = (M[i] * N[:, None]).sum(-1)
    w = np.exp(-(d / (d[:, :1] + .0016)) ** 2 * 1.5) * np.clip(g - .25, 0, 1)
    n = np.einsum("nk,nkx->nx", w, M[i])
    q = (w.sum(1) > 1e-4) & (d[:, 0] < longe)
    k = np.where(q, np.clip((longe - d[:, 0]) / (longe * .4), 0, 1), 0)[:, None]
    return unit(N * (1 - k) + k * unit(n + N * 1e-9))


def fios(t):
    """Altura (0 a 1) dos fios penteados: u atravessa a mecha, v vai ao comprido (m)."""
    u, v = t.T
    h = .5 + .26 * np.sin(u * 2 * math.pi / .0105 + 1.6 * np.sin(v * 21 + u * 190)) + .16 * np.sin(u * 2 * math.pi / .0047 + 1.2 * np.sin(v * 34)) + .10 * np.sin(u * 2 * math.pi / .0024)
    return np.clip(h, 0, 1)


def assa(partes, encaixe, versao):
    w, h = planta.quadro(encaixe, versao)
    k2 = 2
    W, H = w * k2, h * k2                                             # assa ao dobro e reduz
    dono, Ba = np.full((H, W), -1, np.int32), np.zeros((H, W, 3), np.float32)
    feitas = [p for p in partes if not getattr(p, "par", None)]
    k0, ini = 0, []
    for p in feitas:
        pinta_triangulos(p.UV, W, H, dono, Ba, k0)
        ini.append(k0)
        k0 += len(p.F)
    out = dict(normal=np.zeros((H, W, 3), np.float32), id=np.zeros((H, W), np.uint8), P=np.zeros((H, W, 3), np.float32), tela=np.zeros((H, W, 2), np.float32), n0=np.zeros((H, W, 3), np.float32))
    out["normal"][:] = (0, 0, 1)
    m = bpy.data.materials.new("_t")
    for p, a in zip(feitas, ini):
        q = (dono >= a) & (dono < a + len(p.F))
        if not q.any():
            continue
        f, b = dono[q] - a, Ba[q].astype(float)
        P = np.einsum("nk,nkx->nx", b, p.V[p.F][f])
        T, S, N = tangentes(p, m)
        n0 = unit(np.einsum("nk,nkx->nx", b, N[f]))
        t = np.einsum("nk,nkx->nx", b, T[f])
        n = n0
        if p.fina is not None:
            n = da_fina(p.fina, P, n0, .020 if p.cor == "saia" else .012)
        if getattr(p, "grelha", None) is not None:
            n = da_grelha(p.grelha, np.einsum("nk,nkx->nx", b, p.T[f]))
            c = np.clip(((n * n0).sum(1, keepdims=True) - .05) / .4, 0, 1)
            n = unit(n * c + n0 * (1 - c))
        t = unit(t - n0 * (t * n0).sum(1, keepdims=True))
        bi = np.cross(n0, t) * S[f][:, :1]
        x = np.stack([(n * t).sum(1), (n * bi).sum(1), np.clip((n * n0).sum(1), .2, 1)], -1)
        tela = np.einsum("nk,nkx->nx", b, p.T[f]) if p.T is not None else np.zeros((len(P), 2))
        if p.cor == "cabelo" and p.T is not None and versao == "cheia" or p.nome in ("cabelo", "tranca_0", "tranca_1", "tranca_2"):
            e = .0002                                                 # declive dos fios, levado da planta em metros para a do quadro
            du = (fios(tela + [e, 0]) - fios(tela - [e, 0])) / (2 * e) * (.0011 if versao == "cheia" else .0016)
            u, v = p.UV[f], p.T[f]
            A = np.stack([v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]], -1)
            C = np.stack([u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]], -1)
            J = A @ np.linalg.pinv(C)                                 # d tela / d uv
            g = J[:, 0]                                               # direção em uv em que a mecha se atravessa
            g = g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9)
            x[:, :2] -= g * np.clip(du, -1.1, 1.1)[:, None]
        out["normal"][q] = unit(x)
        out["n0"][q] = n0
        out["id"][q] = IDS.index(p.cor)
        out["P"][q] = P
        out["tela"][q] = tela
    bpy.data.materials.remove(m)
    cheio = dono >= 0
    i = ndi.distance_transform_edt(~cheio, return_distances=False, return_indices=True)
    for k in out:
        out[k] = out[k][tuple(i)]                                     # as beiras transbordam: sem costuras na redução
    media = lambda x: x.reshape(h, k2, w, k2, -1).mean((1, 3))  # noqa: E731
    r = dict(normal=unit(media(out["normal"])), id=out["id"][::k2, ::k2], P=out["P"], tela=out["tela"], ids=out["id"], cheio=media(cheio.astype(np.float32))[..., 0], n0=out["n0"])
    return r
