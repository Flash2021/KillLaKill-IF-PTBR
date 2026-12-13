"""Legenda pequena (PT) sobre/ao lado de kanji, sem usar a versão japonesa.
caixa = retângulo (px) das letras inglesas no recorte EN. Apaga só elas, mede preenchimento, sombra
dura (dx,dy) ou contorno/brilho por distância, e escreve o PT sem encostar no kanji."""
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from tex import mascara_linha

OITO = np.ones((3, 3), bool)

def _dentro(sl, c, f): return sl[0].start >= c[1] - f and sl[0].stop <= c[3] + f and sl[1].start >= c[0] - f and sl[1].stop <= c[2] + f

def _rola(m, dx, dy):
    o = np.zeros_like(m); H, W = m.shape
    o[max(0, dy):H + min(0, dy), max(0, dx):W + min(0, dx)] = m[max(0, -dy):H + min(0, -dy), max(0, -dx):W + min(0, -dx)]
    return o

def _extrusao(m, dx, dy):
    n = max(abs(dx), abs(dy)); o = m.copy()
    for i in range(1, n + 1): o = np.maximum(o, _rola(m, round(dx * i / n), round(dy * i / n)))
    return o

def mede(E, caixa):
    """separa letras (preenchimento) do kanji e mede o estilo"""
    H, W = E.shape[:2]; A = E[..., 3]; x0, y0, x1, y1 = caixa
    cx = np.zeros((H, W), bool); cx[max(0, y0):y1, max(0, x0):x1] = True
    op = cx & (A > 200)
    lum = E[..., :3].max(2); cor = np.median(E[op & (lum >= np.percentile(lum[op], 60))][:, :3], 0)
    fill = (A > 140) & (np.abs(E[..., :3] - cor).max(2) < 75)
    lab, n = nd.label(fill, OITO); let = np.zeros((H, W), bool); tam = []
    for i, s in enumerate(nd.find_objects(lab), 1):
        if _dentro(s, caixa, 3):
            let |= lab == i; tam.append((s[0].stop - s[0].start, s[0].start, s[0].stop))
    if y1 - y0 < 18:   # selos pequenos do HUD: letras e kanji se encostam, a própria caixa é a legenda
        let = fill & cx; tam = [(y1 - y0, y0, y1)]
    return fill, let, tam, cor

def legenda2(en, texto, fnome, peso, caixa, cap_escala=1.0, folga=2, cresce=1.0, contorno=None):
    vertical = (caixa[3] - caixa[1]) > 2 * (caixa[2] - caixa[0])
    if vertical:   # letras deitadas: gira tudo, trata como horizontal e desvira
        W = en.width; x0, y0, x1, y1 = caixa
        r = legenda2(en.transpose(Image.ROTATE_90), texto, fnome, peso, (y0, W - x1, y1, W - x0), cap_escala, folga, cresce, contorno)
        return r[0].transpose(Image.ROTATE_270), r[1]
    E = np.asarray(en, np.float32).copy(); H, W = E.shape[:2]; A = E[..., 3]; x0, y0, x1, y1 = caixa
    fill, let, tam, cor = mede(E, caixa)
    if y1 - y0 < 18: folga = 0
    if not tam: raise ValueError('sem letras na caixa')
    hm = max(t[0] for t in tam); bons = [t for t in tam if t[0] >= .6 * hm]
    cap = float(np.median([t[0] for t in bons])); topo = float(np.median([t[1] for t in bons])); ys, xs = np.where(let)
    cxm = (xs.min() + xs.max()) / 2
    # ---- sombra / contorno medidos no original
    d_let = nd.distance_transform_edt(~let); kanji = fill & ~let; d_k = nd.distance_transform_edt(~kanji) if kanji.any() else np.full((H, W), 999.)
    perto = (d_let > 0) & (d_let <= 8) & (d_let + 1.5 < d_k)
    esc = perto & (A > 60) & (np.abs(E[..., :3] - cor).max(2) > 75); sombra = None; perfil = []
    alvo = let | esc
    if esc.sum() > .10 * let.sum():
        def iou(m): m = m & (perto | let); return (m & alvo).sum() / max(1, (m | alvo).sum())
        aura = max((iou(nd.binary_dilation(let, OITO, iterations=r)), r) for r in (1, 2, 3))
        ext = max((iou(_extrusao(let, dx, dy)), dx, dy) for dx in range(-5, 6) for dy in range(-5, 6) if dx or dy)
        if ext[0] >= aura[0]: sombra = (ext[1], ext[2], np.median(E[esc & (A > 160)][:, :3] if (esc & (A > 160)).sum() > 9 else E[esc][:, :3], 0))
    if sombra is None:
        for d in range(1, 8):
            m = perto & (d_let > d - .5) & (d_let <= d + .5)
            if m.sum() < 8: break
            a = float(A[m].mean()); w = m & (A > 25)
            if a < 25: break
            perfil.append((a, np.median(E[w][:, :3], 0)))
        if len(perfil) < 2: perfil = []   # 1 px = só a borda suave das letras
    if contorno:   # 'r,g,b,alfa1,alfa2...' quando as letras estão coladas demais no kanji para medir
        v = [float(q) for q in contorno.split(',')]; sombra = None; perfil = [(al, np.array(v[:3])) for al in v[3:]]
    # ---- apaga as letras inglesas
    lab, n = nd.label(A > 12, OITO); base = E.copy()
    isol = np.zeros((H, W), bool)
    ids = np.unique(lab[let]); sls = nd.find_objects(lab)
    for i in ids[ids > 0]:
        if _dentro(sls[i - 1], caixa, 9): isol |= lab == i
    base[isol] = 0
    resto = let & ~isol
    if resto.any():  # letra colada no kanji: limpa a faixa, preservando o kanji e a borda dele
        z = np.zeros((H, W), bool); z[max(0, y0 - 1):y1 + 1, max(0, x0 - 3):x1 + 4] = True
        z = (z | (d_let <= 4)) & (d_let < np.maximum(d_k, 2.1)) & (d_k > 1.5); base[z] = 0
    ocup = base[..., 3] > 60
    # ---- procura o maior tamanho que cabe
    melhor = None
    for ce in np.arange(1.0, .55, -.04):
        for sx in (1.0, .94, .88, .82, .76, .7):
            m, tp = mascara_linha(texto, fnome, peso, cap * cap_escala * cresce * ce, 99999, estica=sx); mh, mw = m.shape
            if mw - 8 > W - 2: continue
            for dy in range(-int(cap * .35) - 1, int(cap * .35) + 2):
                y = int(round(topo - tp + (cap - cap * ce * cap_escala * cresce) / 2)) + dy; tin = np.where(m.max(1) > .1)[0]
                if y + tin[0] < 0 or y + tin[-1] >= H - (sombra[1] if sombra and sombra[1] > 0 else 0): continue
                for dx in (0, -4, 4, -10, 10, -20, 20, -35, 35):
                    x = int(round(cxm - mw / 2 + dx)); x = min(max(x, 1 - 4), W - mw + 3)
                    cl = np.zeros((H, W), np.float32); a0, b0 = max(0, -y), max(0, -x); hh = min(mh - a0, H - max(0, y)); ww = min(mw - b0, W - max(0, x))
                    cl[max(0, y):max(0, y) + hh, max(0, x):max(0, x) + ww] = m[a0:a0 + hh, b0:b0 + ww]
                    t = cl > .3
                    if sombra: t = _extrusao(t, sombra[0], sombra[1])
                    col = (nd.binary_dilation(t, OITO, iterations=folga) if folga else t) & ocup
                    nota = ce * (.4 + .6 * sx) - .012 * abs(dy) - .006 * abs(dx) - (25.0 if col.any() else 0) * col.sum() / t.sum() - (.05 if col.any() else 0)
                    if melhor is None or nota > melhor[0]: melhor = (nota, cl, ce, sx, dy, dx, int(col.sum()))
                    if not col.any(): break
        if melhor and melhor[6] == 0 and melhor[2] - ce > .25: break
    _, cl, ce, sx, dy, dx, col = melhor
    # ---- desenha
    grad = []
    for yy in range(int(topo), int(topo + cap)):
        l = let[yy] & nd.binary_erosion(let, OITO)[yy] if cap > 14 else let[yy]; grad.append(np.median(E[yy][l][:, :3], 0) if l.any() else None)
    ok = [i for i, g in enumerate(grad) if g is not None]; grad = np.array([grad[min(ok, key=lambda j: abs(j - i))] for i in range(len(grad))]) if ok else np.array([cor])
    ty = np.where(cl.max(1) > .5)[0]; b = ty[-1]; hcap = cap * ce * cap_escala * cresce; t0 = max(ty[0], b - hcap)
    if 'Ç' in texto or ',' in texto: t0 = ty[0] if not any(c in texto for c in 'ÃÕÁÉÍÓÚÂÊÔ') else t0
    idx = np.clip((np.arange(H) - t0) / max(1, hcap) * len(grad), 0, len(grad) - 1).astype(int)
    out = base.copy()
    def sobre(rgb, al):
        a0 = out[..., 3:4] / 255; a1 = al[..., None]; ao = a1 + a0 * (1 - a1)
        out[..., :3] = np.where(ao > 0, (rgb * a1 + out[..., :3] * a0 * (1 - a1)) / np.maximum(ao, 1e-6), 0); out[..., 3:4] = ao * 255
    if sombra: sobre(np.broadcast_to(sombra[2], (H, W, 3)), _extrusao(cl, sombra[0], sombra[1]) * ~kanji)
    if perfil:
        d = nd.distance_transform_edt(cl < .5); al = np.zeros((H, W), np.float32); rgb = np.zeros((H, W, 3), np.float32)
        px = np.arange(1, len(perfil) + 2); al = np.interp(d, np.r_[0, px], np.r_[perfil[0][0], [p[0] for p in perfil], 0]) / 255
        for c in range(3): rgb[..., c] = np.interp(d, px[:-1], [p[1][c] for p in perfil])
        al[ocup & kanji] = 0; sobre(rgb, al.astype(np.float32))
    sobre(grad[idx][:, None, :].repeat(W, 1), cl)
    info = f'cap {cap:.0f} x{ce:.2f} larg x{sx:.2f} desl {dx},{dy} toque {col} ' + (f'sombra {sombra[:2]} {sombra[2].astype(int).tolist()}' if sombra else f'contorno {[round(p[0]) for p in perfil]}')
    return Image.fromarray(np.clip(np.rint(out), 0, 255).astype(np.uint8), 'RGBA'), info
