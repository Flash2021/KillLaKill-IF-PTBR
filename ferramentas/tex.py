r"""Texturas com texto de KILL la KILL -IF (.mtex = pacote DGKP com TSUB + TEXD).
  TSUB: cabeçalho 32 B ("BUST", ..., u32 qtd em +12); depois qtd x 64 B:
        nome .tga (32 B), u16 larg, u16 alt, lixo, 4 floats u0 v0 u1 v1 em +48.
  TEXD: 0x50 B de cabeçalho próprio + DDS. layout_tex = RGBA8 sem mipmaps (pf 0x41);
        KlkResources = DXT5.
Uso como biblioteca: Mtex(caminho) -> .recortes {nome: (caixa, Image)}, .cola(nome, img), .grava(caminho)
Gerador: python tex.py gera <backup_tex> <saida> <texturas.tsv> [--so mtex1,mtex2] [--previa pasta]
"""
import sys, os, io, struct, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONTES = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fontes')

class Mtex:
    def __init__(self, caminho):
        b = bytearray(open(caminho, 'rb').read()); self.b = b; self.sujo = []
        n = int.from_bytes(b[12:16], 'little'); self.sec = {}
        for i in range(n):
            off = 0x30 + i * 0x90; sz, st = struct.unpack_from('<II', b, off + 8)
            self.sec[bytes(b[off:off + 4])] = (st, sz)
        st, sz = self.sec[b'TEXD']; d = b[st:st + sz]; p = d.find(b'DDS |')
        self.dds_off = st + p
        h = struct.unpack_from('<31I', b, self.dds_off + 4)
        self.H, self.W = h[2], h[3]; self.cru = (h[19] == 0x41 and h[21] == 32)
        if self.cru:
            px = self.dds_off + 128
            self.img = Image.frombuffer('RGBA', (self.W, self.H), bytes(b[px:px + self.W * self.H * 4]), 'raw', 'RGBA', 0, 1).copy()
        else:
            self.img = Image.open(io.BytesIO(bytes(b[self.dds_off:st + sz]))).convert('RGBA')
        st, sz = self.sec[b'TSUB']; t = b[st:st + sz]; qtd, = struct.unpack_from('<I', t, 12)
        self.caixas = {}
        for k in range(qtd):
            e = t[32 + 64 * k:96 + 64 * k]; nm = bytes(e[:32]).split(b'\0')[0].decode()
            u0, v0, u1, v1 = struct.unpack_from('<4f', e, 48)
            self.caixas[nm[:-4] if nm.endswith('.tga') else nm] = (round(u0 * self.W), round(v0 * self.H), round(u1 * self.W), round(v1 * self.H))

    def chave(self, nome):
        if nome in self.caixas: return nome
        c = [k for k in self.caixas if k.startswith(nome)]
        if len(c) != 1: raise KeyError(f'{nome}: {len(c)} recortes compatíveis')
        return c[0]

    def recorte(self, nome): return self.img.crop(self.caixas[self.chave(nome)])

    def cola(self, nome, im):
        x0, y0, x1, y1 = self.caixas[self.chave(nome)]
        assert im.size == (x1 - x0, y1 - y0), (nome, im.size, (x1 - x0, y1 - y0))
        self.img.paste(im, (x0, y0)); self.sujo.append((x0, y0, x1, y1))

    def grava(self, caminho):
        px = self.dds_off + 128
        if self.cru:
            self.b[px:px + self.W * self.H * 4] = self.img.tobytes()
        else:  # DXT5: recomprime só os blocos 4x4 das caixas alteradas
            a = np.asarray(self.img, np.uint8)
            nbx = self.W // 4
            for (x0, y0, x1, y1) in self.sujo:
                bx0, by0 = x0 // 4, y0 // 4; bx1, by1 = (x1 + 3) // 4, (y1 + 3) // 4
                blocos = dxt5(a[by0 * 4:by1 * 4, bx0 * 4:bx1 * 4])
                for j in range(by1 - by0):
                    o = px + ((by0 + j) * nbx + bx0) * 16
                    self.b[o:o + (bx1 - bx0) * 16] = blocos[j].tobytes()
        open(caminho, 'wb').write(self.b)

def dxt5(rgba):
    """codifica uma região RGBA (altura e largura múltiplas de 4) em blocos DXT5 -> array (nby, nbx, 16) uint8"""
    h, w = rgba.shape[:2]; nby, nbx = h // 4, w // 4
    b = rgba.reshape(nby, 4, nbx, 4, 4).transpose(0, 2, 1, 3, 4).reshape(nby, nbx, 16, 4).astype(np.int32)
    out = np.zeros((nby, nbx, 16), np.uint8)
    # alfa: modo 8 valores (a0 > a1)
    A = b[..., 3]; a0 = A.max(axis=2); a1 = A.min(axis=2)
    igual = a0 == a1
    a0 = np.where(igual & (a0 < 255), a0 + 1, a0); a1 = np.where(igual & (a1 == 255), 254, a1)
    pal = np.stack([a0, a1] + [((7 - k) * a0 + k * a1) // 7 for k in range(1, 7)], axis=2)
    ia = np.abs(A[..., :, None] - pal[..., None, :]).argmin(axis=3).astype(np.uint64)
    bits = np.zeros((nby, nbx), np.uint64)
    for i in range(16): bits |= ia[..., i] << np.uint64(3 * i)
    out[..., 0] = a0; out[..., 1] = a1
    for k in range(6): out[..., 2 + k] = ((bits >> np.uint64(8 * k)) & np.uint64(255)).astype(np.uint8)
    # cor: extremos pela caixa de cores; diagonal escolhida pela covariância com o vermelho
    C = b[..., :3].astype(np.float32)
    mn = C.min(axis=2); mx = C.max(axis=2); md = C.mean(axis=2, keepdims=True)
    d = C - md
    c0 = mx.copy(); c1 = mn.copy()
    for ch in (1, 2):
        s = (d[..., 0] * d[..., ch]).sum(axis=2)
        c0[..., ch] = np.where(s < 0, mn[..., ch], mx[..., ch]); c1[..., ch] = np.where(s < 0, mx[..., ch], mn[..., ch])
    ins = (c0 - c1) / 16.0; c0 -= ins; c1 += ins
    def q565(c):
        r = np.clip(np.round(c[..., 0] * 31 / 255), 0, 31).astype(np.int32)
        g = np.clip(np.round(c[..., 1] * 63 / 255), 0, 63).astype(np.int32)
        bl = np.clip(np.round(c[..., 2] * 31 / 255), 0, 31).astype(np.int32)
        return (r << 11) | (g << 5) | bl
    def d565(v):
        r = (v >> 11) & 31; g = (v >> 5) & 63; bl = v & 31
        return np.stack([(r << 3) | (r >> 2), (g << 2) | (g >> 4), (bl << 3) | (bl >> 2)], axis=-1).astype(np.float32)
    # refinamento por mínimos quadrados (2 passadas): índices -> extremos ótimos
    W4 = np.array([1.0, 0.0, 2 / 3, 1 / 3], np.float32)
    for _ in range(2):
        pal = np.stack([c0, c1, (2 * c0 + c1) / 3, (c0 + 2 * c1) / 3], axis=2)
        ic = ((C[..., :, None, :] - pal[..., None, :, :]) ** 2).sum(axis=-1).argmin(axis=-1)
        w = W4[ic]; u = 1 - w                                   # (.,.,16)
        aa = (w * w).sum(-1); bb = (u * u).sum(-1); ab = (w * u).sum(-1)
        det = aa * bb - ab * ab
        ok = np.abs(det) > 1e-6
        xw = (w[..., None] * C).sum(2); xu = (u[..., None] * C).sum(2)
        n0 = (bb[..., None] * xw - ab[..., None] * xu) / np.where(ok, det, 1)[..., None]
        n1 = (aa[..., None] * xu - ab[..., None] * xw) / np.where(ok, det, 1)[..., None]
        c0 = np.where(ok[..., None], np.clip(n0, 0, 255), c0); c1 = np.where(ok[..., None], np.clip(n1, 0, 255), c1)
    v0 = q565(c0); v1 = q565(c1)
    v0, v1 = np.maximum(v0, v1), np.minimum(v0, v1)
    eq = v0 == v1
    v0 = np.where(eq & (v0 < 0xFFFF), v0 + 1, v0); v1 = np.where(eq & (v1 == 0xFFFF), v1 - 1, v1)
    p0, p1 = d565(v0), d565(v1)
    pal = np.stack([p0, p1, (2 * p0 + p1) / 3, (p0 + 2 * p1) / 3], axis=2)
    ic = ((C[..., :, None, :] - pal[..., None, :, :]) ** 2).sum(axis=-1).argmin(axis=-1).astype(np.uint32)
    cb = np.zeros((nby, nbx), np.uint32)
    for i in range(16): cb |= ic[..., i] << np.uint32(2 * i)
    out[..., 8] = v0 & 255; out[..., 9] = v0 >> 8; out[..., 10] = v1 & 255; out[..., 11] = v1 >> 8
    for k in range(4): out[..., 12 + k] = ((cb >> np.uint32(8 * k)) & np.uint32(255)).astype(np.uint8)
    return out

# ---------------------------------------------------------------- estilo
def _erode(m, k):
    im = Image.fromarray((m * 255).astype(np.uint8))
    for _ in range(k): im = im.filter(ImageFilter.MinFilter(3))
    return np.asarray(im) > 127

def _dilate(m, k):
    im = Image.fromarray((m * 255).astype(np.uint8))
    for _ in range(k): im = im.filter(ImageFilter.MaxFilter(3))
    return np.asarray(im) > 127

def _linhas(core):
    """faixas verticais de texto (y0,y1) separadas por linhas vazias"""
    rows = core.any(axis=1); fx = []; y = 0; H = len(rows)
    while y < H:
        if rows[y]:
            y0 = y
            while y < H and rows[y]: y += 1
            fx.append((y0, y - 1))
        else: y += 1
    # junta faixas muito próximas (acentos, pontos)
    out = []
    for a in fx:
        if out and (a[1] - a[0] < 0.25 * (out[-1][1] - out[-1][0]) or a[0] - out[-1][1] < 3): out[-1] = (out[-1][0], a[1])
        else: out.append(a)
    return [a for a in out if a[1] - a[0] >= 4]

def _desloca(m, dx, dy):
    """como np.roll, mas o que sai por um lado não volta pelo outro"""
    o = np.zeros_like(m); H, W = m.shape
    o[max(0, dy):H + min(0, dy), max(0, dx):W + min(0, dx)] = m[max(0, -dy):H + min(0, -dy), max(0, -dx):W + min(0, -dx)]
    return o

def perfil_brilho(a, core):
    """cor e opacidade medianas em função da distância à borda da letra (dentro: cor; fora: cor e alfa)"""
    from scipy import ndimage
    P = 1; c = np.pad(core, P); fora = ndimage.distance_transform_edt(~c)[P:-P, P:-P]; den = ndimage.distance_transform_edt(np.pad(core, 1, mode='edge'))[1:-1, 1:-1]
    rgb, A = a[..., :3], a[..., 3]; ext, inte = [], []
    for d in range(1, 25):
        m = (fora > d - .5) & (fora <= d + .5)
        if m.sum() < 12: break
        al = float(np.median(A[m])); v = m & (A > 3)
        if al < 2 or not v.any(): break
        ext.append((al, np.median(rgb[v], axis=0)))
    for d in range(1, 12):
        m = core & (den > d - .5) & (den <= d + .5)
        if m.sum() < 12: break
        inte.append(np.median(rgb[m], axis=0))
    return ext, inte

def analisa(im):
    a = np.asarray(im, dtype=np.float32); rgb = a[..., :3]; A = a[..., 3]
    core = A >= 245
    if core.sum() < 20: core = A >= 0.6 * A.max()
    ys, xs = np.where(core)
    er = _erode(core, 2)
    if er.sum() < 20: er = core
    # só o preenchimento (sem o brilho opaco colado nas letras), para achar as linhas de texto
    fm0 = np.median(rgb[er], axis=0)
    core_f = core & (np.abs(rgb - fm0).max(axis=2) < 110)
    if core_f.sum() < 0.3 * core.sum(): core_f = core
    ys, xs = np.where(core_f)
    er = er & core_f if (er & core_f).sum() >= 20 else er
    y0, y1 = ys.min(), ys.max()
    # cor do preenchimento por linha (degradê vertical), medida na linha de texto mais alta
    fx = _linhas(core_f)
    gy0, gy1 = max(fx, key=lambda a: a[1] - a[0]) if fx else (y0, y1)
    grad = []
    for y in range(gy0, gy1 + 1):
        m = er[y]
        grad.append(np.median(rgb[y][m], axis=0) if m.any() else None)
    ok = [i for i, g in enumerate(grad) if g is not None]
    grad = np.array([grad[min(ok, key=lambda j: abs(j - i))] for i in range(len(grad))])
    fill_med = np.median(rgb[er], axis=0)
    # contorno: camada externa do core com cor bem diferente do preenchimento
    cont_cor, cont_k = None, 0
    camada = core & ~_erode(core, 1)
    if camada.any():
        c = np.median(rgb[camada], axis=0)
        if np.abs(c - fill_med).max() > 70:
            cont_cor = c; k = 1
            while k < 8:
                inner = _erode(core, k) & ~_erode(core, k + 1)
                if not inner.any() or np.abs(np.median(rgb[inner], axis=0) - c).max() > 70: break
                k += 1
            cont_k = k
    # brilho/sombra: semitransparente fora do core
    halo = (A > 6) & (A < 245) & ~_dilate(core, 1)
    brilho = None
    # brilho só existe se a faixa de 3 a 5 px em volta das letras estiver de fato preenchida; senão é
    # apenas a borda suave das letras (medido: com brilho >= 0.20, sem brilho <= 0.03)
    from scipy import ndimage
    Ap = np.pad(A, 8); cp = np.pad(core, 8); dist = ndimage.distance_transform_edt(~cp); anel = (dist >= 3) & (dist <= 5)
    anel[:8] = anel[-8:] = False; anel[:, :8] = anel[:, -8:] = False
    if halo.sum() > 30 and ((Ap > 15) & anel).sum() >= 0.12 * max(1, anel.sum()):
        cor = np.median(rgb[halo], axis=0)
        hy, hx = np.where(halo)
        dist_core = np.asarray(Image.fromarray((~core * 255).astype(np.uint8)))  # placeholder
        # alcance: quantas dilatações até cobrir 95% do halo
        k = 1; tot = halo.sum()
        while k < 40:
            if (halo & _dilate(core, k)).sum() >= 0.95 * tot: break
            k += 2
        perto = halo & _dilate(core, 3)
        pico = np.percentile(A[perto], 90) if perto.any() else A[halo].max()
        cy, cx = ys.mean(), xs.mean()
        dy, dx = (hy.mean() - cy), (hx.mean() - cx)
        ext, inte = perfil_brilho(a, core)
        brilho = dict(ext=ext, inte=inte, cor=cor, raio=k, pico=float(pico), dx=float(np.clip(dx, -6, 6)), dy=float(np.clip(dy, -6, 6)))
    linhas = fx
    # sombra opaca deslocada (parte do core com cor diferente do preenchimento, de um lado só)
    sombra = None
    resto = core & ~core_f & ~_dilate(core_f, 0)
    if cont_cor is None and brilho is None and resto.sum() > 0.03 * core_f.sum():
        melhor = (0, 0, 0)
        for dy in range(-5, 6):
            for dx in range(-5, 6):
                if dx == 0 and dy == 0: continue
                sh = _desloca(core_f, dx, dy)
                ganho = (sh & resto).sum() - 0.5 * (sh & ~core).sum()
                if ganho > melhor[0]: melhor = (ganho, dx, dy)
        if melhor[0] > 0.3 * resto.sum():
            sombra = dict(cor=np.median(rgb[resto], axis=0), dx=melhor[1], dy=melhor[2])
    alin = 'c'
    esq, dir_ = xs.min(), im.width - 1 - xs.max()
    if esq < dir_ * 0.5 and esq < 20: alin = 'e'
    return dict(grad=grad, y0=y0, y1=y1, x0=xs.min(), x1=xs.max(), cont=(cont_cor, cont_k), brilho=brilho, linhas=linhas, alin=alin, sombra=sombra)

# ---------------------------------------------------------------- desenho
_cache = {}
def fonte(nome, tam, peso=None):
    k = (nome, tam, peso)
    if k not in _cache:
        f = ImageFont.truetype(os.path.join(FONTES, nome) if not os.path.isabs(nome) and os.path.exists(os.path.join(FONTES, nome)) else nome, tam)
        if peso:
            try: f.set_variation_by_axes([peso])
            except Exception: pass
        _cache[k] = f
    return _cache[k]

FONTE_PADRAO = ('ArchivoBlack-Regular.ttf', None)
APELIDOS = {
    'archivo': ('ArchivoBlack-Regular.ttf', None), 'anton': ('Anton-Regular.ttf', None),
    'bebas': ('BebasNeue-Regular.ttf', None), 'mont': ('Montserrat[wght].ttf', 900),
    'montb': ('Montserrat[wght].ttf', 800), 'monti': ('Montserrat-Italic[wght].ttf', 800),
    'impact': (r'C:\Windows\Fonts\impact.ttf', None),
    # alfabetos com as letras originais do jogo (ferramentas/alfabetos, gerados por alfabetos_klk.py)
    'cond': ('alfa:klk_cond', None), 'bruta': ('alfa:klk_bruta', None), 'brutacond': ('alfa:klk_brutacond', None),
    'brutaital': ('alfa:klk_brutacond', 'ital'), 'ketsui': ('alfa:klk_ketsui', None), 'recorde': ('alfa:klk_recorde', None),
    'golpe': ('alfa:klk_golpe', None),
}

_alfs = {}
def _alfabeto(nome):
    if nome not in _alfs:
        from alfabeto import Alfabeto
        _alfs[nome] = Alfabeto.carrega(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'alfabetos', nome))
    return _alfs[nome]

def mascara_alfa(txt, nome, peso, cap_alvo, larg_max, sx_min=0.70, estica=1.0):
    """igual a mascara_linha, mas com as letras originais (alfabeto); comprime na horizontal antes de diminuir"""
    alf = _alfabeto(nome)
    k = 0.2 if peso == 'ital' else None
    sx = estica; cap = cap_alvo
    while True:
        m, ytop, _ = alf.render(txt, cap, sx=sx, k=k)
        w = m.shape[1]
        if w <= larg_max or cap <= 8: break
        if sx > sx_min: sx = max(sx_min, sx * larg_max / w * 0.995)
        else: cap *= 0.97
    return np.pad(m, 4), ytop + 4

def mascara_linha(txt, fnome, peso, cap_alvo, larg_max, sx_min=0.70, estica=1.0):
    """renderiza 1 linha com altura de maiúscula = cap_alvo; comprime na horizontal se preciso"""
    if fnome.startswith('alfa:'): return mascara_alfa(txt, fnome[5:], peso, cap_alvo, larg_max, sx_min, estica)
    S = 4  # supersampling
    ref = fonte(fnome, 200, peso); bb = ref.getbbox('H'); cap200 = bb[3] - bb[1]
    tam = max(6, int(round(200 * cap_alvo / cap200)))
    while True:
        f = fonte(fnome, tam * S, peso)
        bx = f.getbbox(txt); capb = f.getbbox('H')
        w, h = bx[2] - bx[0], bx[3] - bx[1]
        im = Image.new('L', (w + 8 * S, max(bx[3], capb[3]) - min(bx[1], capb[1]) + 8 * S), 0)
        ImageDraw.Draw(im).text((4 * S - bx[0], 4 * S - min(bx[1], capb[1])), txt, font=f, fill=255)
        topo_cap = 4 * S + (capb[1] - min(bx[1], capb[1]))  # y do topo da maiúscula dentro da imagem
        W2 = im.width / S; sx = min(estica, larg_max / max(1, W2 - 8))
        if sx >= sx_min or tam <= 8:
            sx = max(sx, sx_min) if tam > 8 else sx
            nw = max(1, int(round(im.width * sx / S))); nh = max(1, int(round(im.height / S)))
            m = im.resize((nw, nh), Image.LANCZOS)
            return np.asarray(m, dtype=np.float32) / 255.0, topo_cap / S
        tam -= 1

def desenha(orig, texto, fnome=None, peso=None, est=None, cap_escala=1.0, estica=1.0):
    est = est or analisa(orig)
    W, H = orig.size
    br = est['brilho']; ck = est['cont'][1]
    if br: ck = 0   # o contorno já faz parte do perfil medido
    sbx = abs(est['sombra']['dx']) if est.get('sombra') else 0
    marg = max(2, int((br['raio'] if br else 0) * 0.8) + ck + 1) + sbx
    linhas_txt = texto.split('\n')
    fx = est['linhas']
    if len(fx) != len(linhas_txt):  # divide a altura original igualmente
        y0, y1 = est['y0'], est['y1']; n = len(linhas_txt); hh = (y1 - y0 + 1) / n
        fx = [(int(y0 + i * hh), int(y0 + (i + 1) * hh) - 1 - (3 if i < n - 1 else 0)) for i in range(n)]
    # cada linha tem uma faixa vertical permitida: até o meio do vão para a vizinha (ou a borda)
    mv = max(1, int((br['raio'] if br else 0) * 0.5) + ck)
    lim = []
    for i, (ly0, ly1) in enumerate(fx):
        cima = mv if i == 0 else (fx[i - 1][1] + ly0) // 2 + 1
        baixo = H - 1 - mv if i == len(fx) - 1 else (ly1 + fx[i + 1][0]) // 2 - 1
        lim.append((cima, baixo))
    camada = np.zeros((H, W), np.float32); por_linha = []
    ref_h = max((b - a + 1) for a, b in est['linhas']) if est['linhas'] else (est['y1'] - est['y0'] + 1)
    for ((ly0, ly1), (cima, baixo)), t in zip(zip(fx, lim), linhas_txt):
        esc = cap_escala
        for _ in range(12):
            cap = (ly1 - ly0 + 1) * esc
            m, topo = mascara_linha(t, fnome, peso, cap, W - 2 * marg, estica=estica)
            mh, mw = m.shape
            tinta = np.where(m.max(axis=1) > 0.08)[0]
            ti, tf = (tinta[0], tinta[-1]) if len(tinta) else (0, mh - 1)
            y = int(round(ly0 - topo + (ly1 - ly0 + 1 - cap) / 2))
            # acento/cedilha fora da faixa: primeiro desloca, depois diminui
            if y + ti < cima: y = cima - ti
            if y + tf > baixo: y = baixo - tf
            if y + ti >= cima - 1 and y + tf <= baixo + 1: break
            esc *= max(0.85, min(0.985, (baixo - cima + 1) / (tf - ti + 1)))   # diminui só o necessário para caber
        if est['alin'] == 'e': x = max(marg, est['x0'])
        else: x = (W - mw) // 2
        sx0, sy0 = max(0, -x), max(0, -y); dx0, dy0 = max(0, x), max(0, y)
        w = min(mw - sx0, W - dx0); h = min(mh - sy0, H - dy0)
        if w > 0 and h > 0:
            cl = np.zeros((H, W), np.float32); cl[dy0:dy0 + h, dx0:dx0 + w] = m[sy0:sy0 + h, sx0:sx0 + w]
            camada = np.maximum(camada, cl)
            por_linha.append((cl, max(0, int(round(ck * cap / ref_h))) if ck else 0))
    # degradê do preenchimento pela altura de cada linha
    g = est['grad']; ys = np.arange(H)
    cor = np.zeros((H, W, 3), np.float32)
    dist = np.array([[0 if a <= y <= b else min(abs(y - a), abs(y - b)) for (a, b) in fx] for y in ys])
    dono = dist.argmin(axis=1)
    for i, (ly0, ly1) in enumerate(fx):
        t = np.clip((ys - ly0) / max(1, ly1 - ly0), 0, 1); idx = (t * (len(g) - 1)).astype(int)
        sel = dono == i
        cor[sel] = g[idx[sel]][:, None, :]
    out = np.zeros((H, W, 4), np.float32)
    def sobre(rgb, alpha):
        a0 = out[..., 3:4] / 255.0; a1 = alpha[..., None]
        ao = a1 + a0 * (1 - a1)
        out[..., :3] = np.where(ao > 0, (rgb * a1 + out[..., :3] * a0 * (1 - a1)) / np.maximum(ao, 1e-6), 0)
        out[..., 3:4] = ao * 255
    base = camada
    if ck:
        base = np.zeros((H, W), np.float32)
        for cl, k in por_linha:
            mk = Image.fromarray((cl * 255).astype(np.uint8))
            for _ in range(k): mk = mk.filter(ImageFilter.MaxFilter(3))
            base = np.maximum(base, np.asarray(mk, np.float32) / 255.0)
    if br:
        from scipy import ndimage
        # suaviza o limiar da borda: distância medida numa versão 4x maior da máscara
        g4 = np.asarray(Image.fromarray((camada * 255).astype(np.uint8)).resize((W * 4, H * 4), Image.BICUBIC)) > 127
        mm = lambda x: np.asarray(Image.fromarray((x / 4).astype(np.float32)).resize((W, H), Image.BOX))
        fora = mm(ndimage.distance_transform_edt(~g4)); den = mm(ndimage.distance_transform_edt(g4))
        ext, inte = br['ext'], br['inte']; px = np.arange(1, len(ext) + 1)
        al = np.interp(fora + .5, np.r_[px, len(ext) + 1], np.r_[[e[0] for e in ext], 0]) / 255
        rgb = np.stack([np.interp(fora + .5, px, [e[1][c] for e in ext]) for c in range(3)], -1)
        sobre(rgb, al.astype(np.float32))
        if inte:   # tinta da borda para dentro, relativa à cor do miolo
            pi = np.arange(1, len(inte) + 1); miolo = inte[-1]
            cor = np.clip(cor + np.stack([np.interp(den + .5, pi, [i[c] - miolo[c] for i in inte]) for c in range(3)], -1), 0, 255)
    if est.get('sombra'):
        sb = est['sombra']; ref = (est['linhas'][0][1] - est['linhas'][0][0] + 1) if est['linhas'] else H
        sh = camada
        for cl, _ in por_linha: pass
        sh = _desloca(camada, sb['dx'], sb['dy'])
        sobre(np.broadcast_to(sb['cor'], (H, W, 3)), sh)
    if ck: sobre(np.broadcast_to(est['cont'][0], (H, W, 3)), base)
    sobre(cor, camada)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA')

# ---------------------------------------------------------------- legenda sobre kanji
def _alinha(en, jp):
    """deslocamento (dx,dy) que melhor encaixa o recorte JP sobre o EN (pela opacidade)"""
    ae = np.asarray(en, np.float32)[..., 3] > 128; aj = np.asarray(jp, np.float32)[..., 3] > 128
    H, W = ae.shape; h, w = aj.shape
    def nota(dx, dy, s):
        j = np.zeros_like(ae)
        ys0, xs0 = max(0, dy), max(0, dx); ys1, xs1 = min(H, dy + h), min(W, dx + w)
        if ys1 <= ys0 or xs1 <= xs0: return -1e9
        j[ys0:ys1, xs0:xs1] = aj[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
        e = ae[::s, ::s]; j = j[::s, ::s]
        return float((e & j).sum() - 0.5 * (e ^ j).sum())
    _, bx, by = max((nota(dx, dy, 4), dx, dy) for dy in range(-90, 91, 4) for dx in range(-24, 25, 4))
    _, bx, by = max((nota(dx, dy, 1), dx, dy) for dy in range(by - 4, by + 5) for dx in range(bx - 4, bx + 5))
    return bx, by

def legenda(en, jp, texto, fnome, peso, estica=1.0, cap_escala=1.0, area=None, usa_jp=False):
    """troca a legenda pequena em inglês (sobre/ao lado do kanji) pelo texto PT"""
    W, H = en.size
    dx, dy = _alinha(en, jp)
    jal = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    jc = jp.crop((max(0, -dx), max(0, -dy), jp.width, jp.height))
    jal.alpha_composite(jc.crop((0, 0, min(jc.width, W - max(0, dx)), min(jc.height, H - max(0, dy)))), (max(0, dx), max(0, dy)))
    E = np.asarray(en, np.float32); J = np.asarray(jal, np.float32)
    dif = (E[..., 3] > 60) & (np.abs(E - J).max(axis=2) > 70)
    if area:  # restringe à área indicada (frações x0,y0,x1,y1)
        m = np.zeros_like(dif); a = [float(v) for v in area.split(',')]
        m[int(a[1] * H):int(a[3] * H) + 1, int(a[0] * W):int(a[2] * W) + 1] = True; dif &= m
    ys, xs = np.where(_erode(dif, 1) if _erode(dif, 1).sum() > 30 else dif)
    if not len(ys): raise ValueError('legenda não encontrada')
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    zona = np.zeros_like(dif); zona[max(0, y0 - 4):y1 + 5, max(0, x0 - 4):x1 + 5] = True
    leg_mask = _dilate(dif, 4) & zona
    # base: EN; onde havia legenda, volta o que o JP tem ali se for kanji (opaco nos dois)
    base = E.copy()
    kanji = J[..., 3] > 0
    base[leg_mask] = np.where(kanji[leg_mask][:, None], J[leg_mask], 0) if usa_jp else 0
    # estilo da legenda: só os pixels da legenda inglesa
    sub = E.copy(); sub[~leg_mask] = 0
    sub_im = Image.fromarray(sub.astype(np.uint8), 'RGBA').crop((max(0, x0 - 4), max(0, y0 - 4), min(W, x1 + 5), min(H, y1 + 5)))
    vertical = (y1 - y0) > 2.2 * (x1 - x0)
    if vertical: sub_im = sub_im.transpose(Image.ROTATE_90)
    sw, sh = sub_im.size
    extra = int(sw * 0.6)
    lado = H if vertical else W
    extra = max(0, min(extra, (lado - sw) // 2))
    tela = Image.new('RGBA', (sw + 2 * extra, sh), (0, 0, 0, 0)); tela.alpha_composite(sub_im, (extra, 0))
    novo = desenha(tela, texto, fnome, peso, cap_escala=cap_escala, estica=estica)
    if vertical: novo = novo.transpose(Image.ROTATE_270)
    out = Image.fromarray(base.astype(np.uint8), 'RGBA')
    ox, oy = max(0, x0 - 4), max(0, y0 - 4)
    if vertical: px, py = ox, max(0, min(oy - extra, H - novo.height))
    else: px, py = max(0, min(ox - extra, W - novo.width)), oy
    cx0, cy0 = max(0, -px), max(0, -py)
    novo = novo.crop((cx0, cy0, min(novo.width, W - px), min(novo.height, H - py)))
    out.alpha_composite(novo, (max(0, px), max(0, py)))
    return out

def troca_palavras_sem_jp(en):
    if en.height > 2.2 * en.width:   # nome vertical: gira, troca e desvira
        return _troca_sem_jp(en.transpose(Image.ROTATE_90), True).transpose(Image.ROTATE_270)
    return _troca_sem_jp(en, False)

def _troca_sem_jp(en, girado):
    """como troca_palavras, mas acha as letras do romaji pelo tamanho (manchas pequenas ao lado de kanji
    enormes), sem usar o JP. Para recortes em que o JP tem outro layout (furigana)."""
    from scipy import ndimage
    E = np.asarray(en, np.float32); H, W = E.shape[:2]
    op = E[..., 3] > 40
    lab, n = ndimage.label(op)
    caixas = ndimage.find_objects(lab)
    peq = np.zeros(n + 1, bool)
    maxh = max(sl[0].stop - sl[0].start for sl in caixas)
    for k, sl in enumerate(caixas, 1):
        h = sl[0].stop - sl[0].start
        if (h < 0.4 * maxh if girado else h < min(0.17 * H, 90)): peq[k] = True
    letras = peq[lab] & op
    ys, xs = np.where(letras)
    # a legenda é a maior faixa horizontal contínua de letras (descarta pingos soltos)
    linhas = np.bincount(ys, minlength=H) > 0
    melhor, i = (0, 0, 0), 0
    while i < H:
        if linhas[i]:
            j = i
            while j < H and linhas[j]: j += 1
            tot = letras[i:j].sum()
            if tot > melhor[0]: melhor = (tot, i, j)
            i = j
        else: i += 1
    _, y0, y1 = melhor
    faixa = np.zeros_like(letras); faixa[y0:y1] = True; letras &= faixa
    ys, xs = np.where(letras); x0, x1 = xs.min(), xs.max()
    # pixels da legenda = letras + sombra/contorno em volta que não pertence a mancha grande
    grande = (~peq[lab]) & op
    leg = _dilate(letras, 3) & ~grande
    perfil = letras.sum(axis=0)[x0:x1 + 1]; nn = len(perfil)
    melhor = (0, None); i = 0
    while i < nn:
        if perfil[i] == 0:
            j = i
            while j < nn and perfil[j] == 0: j += 1
            if j - i > melhor[0]: melhor = (j - i, i)
            i = j
        else: i += 1
    g0, g1 = x0 + melhor[1], x0 + melhor[1] + melhor[0]
    sub = np.zeros_like(E); sub[leg] = E[leg]
    base = E.copy(); base[leg] = 0
    lo, hi = max(0, x0 - 3), min(W, x1 + 4)
    A = sub[:, lo:g0]; B = sub[:, g1:hi]; tB, tG = B.shape[1], g1 - g0
    novo = np.zeros_like(sub); novo[:, lo:lo + tB] = B; novo[:, lo + tB + tG:lo + tB + tG + A.shape[1]] = A
    out = Image.fromarray(base.astype(np.uint8), 'RGBA')
    out.alpha_composite(Image.fromarray(novo.astype(np.uint8), 'RGBA'))
    return out

def troca_palavras(en, jp):
    """inverte a ordem de duas palavras da legenda (nome ocidental -> ordem japonesa) reaproveitando
    os próprios pixels do EN: separa a legenda do kanji pela diferença com o JP, acha o espaço entre as
    palavras e troca os dois blocos de lugar ao longo do eixo do texto"""
    W, H = en.size
    dx, dy = _alinha(en, jp)
    jal = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    jc = jp.crop((max(0, -dx), max(0, -dy), jp.width, jp.height))
    jal.alpha_composite(jc.crop((0, 0, min(jc.width, W - max(0, dx)), min(jc.height, H - max(0, dy)))), (max(0, dx), max(0, dy)))
    E = np.asarray(en, np.float32); J = np.asarray(jal, np.float32)
    dif = (E[..., 3] > 60) & (np.abs(E - J).max(axis=2) > 70)
    ys, xs = np.where(_erode(dif, 1) if _erode(dif, 1).sum() > 30 else dif)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    zona = np.zeros_like(dif); zona[max(0, y0 - 4):y1 + 5, max(0, x0 - 4):x1 + 5] = True
    leg = _dilate(dif, 4) & zona
    base = E.copy(); kanji = J[..., 3] > 0
    base[leg] = np.where(kanji[leg][:, None], J[leg], 0)
    sub = np.zeros_like(E); sub[leg] = E[leg]
    vertical = (y1 - y0) > 2.2 * (x1 - x0)
    eixo = 0 if vertical else 1
    a0, a1 = (y0, y1) if vertical else (x0, x1)
    perfil = dif.sum(axis=1 - eixo)[a0:a1 + 1]
    # maior sequência de zeros no miolo = espaço entre as palavras
    melhor = (0, None); i = 0; n = len(perfil)
    while i < n:
        if perfil[i] == 0:
            j = i
            while j < n and perfil[j] == 0: j += 1
            if i > n * 0.1 and j < n * 0.9 and j - i > melhor[0]: melhor = (j - i, i)
            i = j
        else: i += 1
    if melhor[1] is None:  # sem coluna vazia (itálico): usa o ponto de menor densidade no miolo
        c = int(n * 0.2) + int(np.argmin(perfil[int(n * 0.2):int(n * 0.8)])); g0, g1 = c, c + 1
    else: g0, g1 = melhor[1], melhor[1] + melhor[0]
    g0 += a0; g1 += a0
    lo, hi = max(0, a0 - 4), min(H if vertical else W, a1 + 5)   # extensão com a sombra
    novo = np.zeros_like(sub)
    blocoA = sub[lo:g0] if vertical else sub[:, lo:g0]
    blocoB = sub[g1:hi] if vertical else sub[:, g1:hi]
    tB = blocoB.shape[eixo]; tG = g1 - g0
    if vertical:
        novo[lo:lo + tB] = blocoB; novo[lo + tB + tG:lo + tB + tG + blocoA.shape[0]] = blocoA
    else:
        novo[:, lo:lo + tB] = blocoB; novo[:, lo + tB + tG:lo + tB + tG + blocoA.shape[1]] = blocoA
    out = Image.fromarray(base.astype(np.uint8), 'RGBA')
    out.alpha_composite(Image.fromarray(novo.astype(np.uint8), 'RGBA'))
    return out

def _apaga_linhas(a, x0, y0, x1, y1):
    """apaga uma área de fundo opaco interpolando, linha a linha, entre as bordas esquerda e direita"""
    esq = a[y0:y1, max(0, x0 - 6):x0].mean(axis=1); dir_ = a[y0:y1, x1:x1 + 6].mean(axis=1)
    t = np.linspace(0, 1, x1 - x0, dtype=np.float32)[None, :, None]
    a[y0:y1, x0:x1] = esq[:, None, :] * (1 - t) + dir_[:, None, :] * t

def _texto_brilho(a, txt, fonte_, peso, x, y_topo_cap, cap, cor, cor_brilho, raio, forca=1.0, larg_max=None):
    m, topo = mascara_linha(txt, fonte_, peso, cap, larg_max or (a.shape[1] - x), sx_min=0.85)
    H, W = a.shape[:2]; mh, mw = m.shape
    y = int(round(y_topo_cap - topo))
    camada = np.zeros((H, W), np.float32)
    h = min(mh, H - y); w = min(mw, W - x); camada[y:y + h, x:x + w] = m[:h, :w]
    gl = np.asarray(Image.fromarray((camada * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(raio)), np.float32) / 255
    gl = np.clip(gl * 2.2 * forca, 0, 1)[..., None]
    a[..., :3] = a[..., :3] * (1 - gl) + np.array(cor_brilho, np.float32) * gl
    c = camada[..., None]
    a[..., :3] = a[..., :3] * (1 - c) + np.array(cor, np.float32) * c

def aviso(orig, titulo, corpo):
    """tela de aviso legal (1920x1080 opaca): troca 'WARNING' e o parágrafo"""
    a = np.asarray(orig, np.float32).copy()
    _apaga_linhas(a, 778, 330, 1150, 412)          # palavra WARNING (mantém o triângulo)
    _apaga_linhas(a, 150, 495, 1760, 775)          # parágrafo
    _texto_brilho(a, titulo, 'Montserrat[wght].ttf', 500, 783, 343, 58, (255, 40, 20), (150, 0, 0), 5, 0.8)
    seg = r'C:\Windows\Fonts\segoeui.ttf'
    # quebra automática do corpo em linhas de até 1580 px
    f = fonte(seg, 200); capb = f.getbbox('H'); escala = 35 / (capb[3] - capb[1])
    linhas, atual = [], ''
    for p in corpo.split():
        tent = (atual + ' ' + p).strip()
        if f.getlength(tent) * escala > 1580 and atual: linhas.append(atual); atual = p
        else: atual = tent
    linhas.append(atual)
    for i, ln in enumerate(linhas):
        _texto_brilho(a, ln, seg, None, 166, 509 + 72 * i, 35, (255, 245, 242), (170, 0, 0), 4, 0.9, larg_max=1600)
    a[..., 3] = 255
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')

JOGO = r'C:\Program Files (x86)\Steam\steamapps\common\KILL la KILL -IF\ResourceWin'

def mtex_jp(caminho_bkp, raiz_bkp):
    """mesmo .mtex na versão japonesa (pasta-mãe do EN no jogo)"""
    partes = os.path.relpath(caminho_bkp, raiz_bkp).split(os.sep); partes.remove('EN')
    return os.path.join(JOGO, *partes)

# ---------------------------------------------------------------- lote
def le_tsv(p):
    spec = {}
    for ln in open(p, encoding='utf-8-sig'):
        ln = ln.rstrip('\r\n')
        if not ln or ln.startswith('#'): continue
        c = ln.split('\t')
        mtex, rec, txt = c[0], c[1], c[2].replace('\\n', '\n')
        opt = dict(kv.split('=', 1) for kv in c[3:] if '=' in kv)
        spec.setdefault(mtex, []).append((rec, txt, opt))
    return spec

def gera(raiz_bkp, raiz_out, tsv, so=None, previa=None):
    spec = le_tsv(tsv)
    for mtex, itens in spec.items():
        if so and mtex not in so: continue
        cam = None
        for r, _, fs in os.walk(raiz_bkp):
            if mtex + '.mtex' in fs: cam = os.path.join(r, mtex + '.mtex'); break
        M = Mtex(cam); MJ = None
        for rec, txt, opt in itens:
            orig = M.recorte(rec)
            fn, pw = APELIDOS.get(opt.get('f', ''), FONTE_PADRAO)
            if opt.get('modo') == 'aviso':
                tit, corpo = txt.split('\n', 1)
                novo = aviso(orig, tit, corpo.replace('\n', ' '))
                M.cola(rec, novo)
                if previa:
                    os.makedirs(previa, exist_ok=True); novo.save(os.path.join(previa, f'{mtex}__{rec}.png'))
                continue
            if opt.get('modo') in ('leg', 'troca'):
                if MJ is None: MJ = Mtex(mtex_jp(cam, raiz_bkp))
                if 'caixa' in opt:
                    from legenda import legenda2
                    novo, info = legenda2(orig, txt, fn, pw, tuple(int(v) for v in opt['caixa'].split(',')), cap_escala=float(opt.get('cap', 1)), contorno=opt.get('contorno'))
                    print('  ', rec, info)
                else: novo = (troca_palavras_sem_jp(orig) if opt.get('jp') == '0' else troca_palavras(orig, MJ.recorte(rec))) if opt.get('modo') == 'troca' else legenda(orig, MJ.recorte(rec), txt, fn, pw, estica=float(opt.get('sx', 1.0)),
                               cap_escala=float(opt.get('cap', 1)), area=opt.get('area'), usa_jp=opt.get('jp') == '1')
                M.cola(rec, novo)
                if previa:
                    os.makedirs(previa, exist_ok=True)
                    pv = Image.new('RGBA', (orig.width, orig.height * 2 + 6), (60, 60, 90, 255))
                    pv.alpha_composite(orig, (0, 0)); pv.alpha_composite(novo, (0, orig.height + 6))
                    pv.save(os.path.join(previa, f'{mtex}__{rec}.png'))
                continue
            est_x = float(opt.get('sx', 1.12 if opt.get('f') == 'anton' else 1.0))
            gira = opt.get('gira') == '1'
            if gira: orig = orig.transpose(Image.ROTATE_90)
            novo = desenha(orig, txt, fn, pw, cap_escala=float(opt.get('cap', 1)), estica=est_x)
            if gira: orig = orig.transpose(Image.ROTATE_270); novo = novo.transpose(Image.ROTATE_270)
            M.cola(rec, novo)
            if previa:
                os.makedirs(previa, exist_ok=True)
                w = max(orig.width, novo.width); h = orig.height + novo.height + 6
                pv = Image.new('RGBA', (w, h), (60, 60, 90, 255))
                pv.alpha_composite(orig, (0, 0)); pv.alpha_composite(novo, (0, orig.height + 6))
                pv.save(os.path.join(previa, f'{mtex}__{rec}.png'))
        dst = os.path.join(raiz_out, os.path.relpath(cam, raiz_bkp))
        os.makedirs(os.path.dirname(dst), exist_ok=True); M.grava(dst)
        print('ok', mtex, len(itens))

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if sys.argv[1] == 'gera':
        a = sys.argv[2:]; so = None; previa = None
        if '--so' in a: i = a.index('--so'); so = a[i + 1].split(','); del a[i:i + 2]
        if '--previa' in a: i = a.index('--previa'); previa = a[i + 1]; del a[i:i + 2]
        gera(a[0], a[1], a[2], so, previa)
