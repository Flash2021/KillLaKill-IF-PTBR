r"""Telas do modo evento (versão de demonstração de evento) e "PRESS ANY BUTTON" do título.
Telas opacas: apaga o texto em inglês reconstruindo o fundo (difusão a partir das bordas da máscara)
e escreve o PT na mesma cor/altura, com a largura calibrada pelo texto original.
Uso: python tex_evento.py <backup_tex> <saida> [--previa pasta]"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tex import Mtex, mascara_linha, fonte, desenha, APELIDOS

ARCH = ('ArchivoBlack-Regular.ttf', None)
MONT = ('Montserrat[wght].ttf', 560)
LAR, BRA, AMA = (250, 54, 12), (246, 246, 246), (249, 237, 139)

def mascara_texto(a, caixa, tipo):
    x0, y0, x1, y1 = caixa; R, G, B = (a[y0:y1, x0:x1, c] for c in range(3))
    if tipo == 'lar': m = (R > 120) & (R - G > 60) & (R - B > 70)
    elif tipo == 'ama': m = (R > 150) & (G > 130) & (B < 170) & (R - B > 40)
    else: m = np.minimum(np.minimum(R, G), B) > 120
    M = np.zeros(a.shape[:2], bool); M[y0:y1, x0:x1] = m
    return M

def preenche(a, M):
    """reconstrói os pixels de M a partir dos vizinhos (média gaussiana normalizada, de fino a grosso)"""
    conhecido = (~M).astype(np.float32); out = a.copy(); falta = M.copy()
    for s in (3, 6, 12, 24, 48, 96):
        num = np.stack([ndimage.gaussian_filter(a[..., c] * conhecido, s) for c in range(3)], -1)
        den = ndimage.gaussian_filter(conhecido, s)
        ok = falta & (den > 0.25)
        out[ok] = num[ok] / den[ok][:, None]; falta &= ~ok
    return out

def escreve(a, txt, fnt, cap, x, y_cap, cor, sombra=(0, 0, 0), raio=4, forca=0.7, estica=1.0, larg_max=1900, alinha='esq'):
    m, topo = mascara_linha(txt, fnt[0], fnt[1], cap, larg_max, sx_min=0.6, estica=estica)
    H, W = a.shape[:2]; mh, mw = m.shape
    if alinha == 'centro': x = int(round(x - mw / 2))
    elif alinha == 'dir': x = int(round(x - mw + 4))
    y = int(round(y_cap - topo)); x -= 4
    cam = np.zeros((H, W), np.float32)
    ys, xs = max(0, y), max(0, x); ye, xe = min(H, y + mh), min(W, x + mw)
    cam[ys:ye, xs:xe] = m[ys - y:ye - y, xs - x:xe - x]
    if forca:
        gl = ndimage.gaussian_filter(cam, raio); gl = np.clip(gl * 2.0 * forca, 0, 1)[..., None]
        a[..., :3] = a[..., :3] * (1 - gl) + np.array(sombra, np.float32) * gl
    c = cam[..., None]; a[..., :3] = a[..., :3] * (1 - c) + np.array(cor, np.float32) * c

def largura(txt, fnt, cap):
    m, _ = mascara_linha(txt, fnt[0], fnt[1], cap, 99999, sx_min=0.01)
    return m.shape[1] - 8

# (caixa de busca, tipo, texto EN original, texto PT, fonte, cap, alinhamento)
CTRL = [
    ((255, 98, 1548, 156), 'lar', 'KETSUI BURST & KETSUI DEMONSTRATION', 'KETSUI BURST E KETSUI HYOUMEI', ARCH, 47, 'esq'),
    ((255, 156, 730, 201), 'bra', 'Consumes 50% SP Gauge', 'Gasta 50% do Medidor de SP', MONT, 27, 'esq'),
    ((1348, 170, 1700, 228), 'lar', 'FIBER LOST', "SEN'I SOUSHITSU", ARCH, 47, 'esq'),
    ((1138, 228, 1342, 258), 'bra', 'KETSUI LEVEL3', 'NÍVEL DE KETSUI 3', MONT, 18, 'dir'),
    ((1348, 228, 1850, 272), 'bra', 'Consumes 100% SP Gauge', 'Gasta 100% do Medidor de SP', MONT, 27, 'esq'),
    ((478, 300, 700, 358), 'lar', 'GUARD', 'DEFESA', ARCH, 47, 'esq'),
    ((785, 355, 1452, 412), 'lar', 'LONG RANGE ATTACK', 'ATAQUE À DISTÂNCIA', ARCH, 47, 'esq'),
    ((798, 485, 1278, 542), 'lar', 'BREAK ATTACK', 'ATAQUE BREAK', ARCH, 47, 'esq'),
    ((1333, 562, 1866, 618), 'lar', 'SPECIAL ATTACK', 'ESPECIAL', ARCH, 47, 'esq'),
    ((1335, 620, 1812, 665), 'bra', 'Consumes 50% SP Gauge', 'Gasta 50% do Medidor de SP', MONT, 27, 'esq'),
    ((788, 615, 955, 672), 'lar', 'JUMP', 'PULO', ARCH, 47, 'esq'),
    ((785, 745, 1485, 802), 'lar', 'CLOSE RANGE ATTACK', 'ATAQUE CORPO A CORPO', ARCH, 47, 'esq'),
    ((1026, 808, 1890, 854), 'ama', 'You can also attack while jumping or dashing.', 'Também dá para atacar pulando ou na investida.', MONT, 26, 'esq'),
    ((115, 885, 290, 942), 'lar', 'MOVE', 'MOVER', ARCH, 47, 'esq'),
    ((113, 945, 465, 992), 'bra', 'R1+left stick  Step', 'R1 + analógico esquerdo: Passo', MONT, 27, 'esq'),
]

def tela_ctrl(im):
    a = np.asarray(im.convert('RGB'), np.float32).copy()
    M = np.zeros(a.shape[:2], bool); itens = []
    for caixa, tipo, en, pt, fnt, cap, al in CTRL:
        m = mascara_texto(a, caixa, tipo)
        ys, xs = np.where(m); itens.append((xs.min(), xs.max(), ys.min(), tipo, en, pt, fnt, cap, al))
        M |= ndimage.binary_dilation(m, iterations=7 if tipo == 'lar' else 5)
    a = preenche(a, M)
    for x0, x1, y0, tipo, en, pt, fnt, cap, al in itens:
        est = (x1 - x0) / largura(en, fnt, cap)          # calibra a largura pela do texto original
        cor = {'lar': LAR, 'bra': BRA, 'ama': AMA}[tipo]
        sombra = (0, 0, 0) if tipo == 'lar' else (30, 0, 0)
        y_cap = y0 if tipo != 'bra' or en[0].isupper() else y0
        lim = 1910 - x0 if al == 'esq' else x1 - 20
        escreve(a, pt, fnt, cap, x1 if al == 'dir' else x0, y_cap, cor, sombra, raio=5 if tipo == 'lar' else 3,
                forca=0.6, estica=est, larg_max=lim, alinha=al)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')

def tela_thx(im):
    a = np.asarray(im.convert('RGB'), np.float32).copy()
    m = mascara_texto(a, (650, 480, 1270, 590), 'lar'); ys, xs = np.where(m)
    est = (xs.max() - xs.min()) / largura('THANK YOU!!', ARCH, ys.max() - ys.min())
    a = preenche(a, ndimage.binary_dilation(m, iterations=6))
    escreve(a, 'OBRIGADO!!', ARCH, ys.max() - ys.min(), (xs.min() + xs.max()) / 2, ys.min(), LAR, forca=0, estica=est, alinha='centro')
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')

def tela_titulo(im):
    """troca 'DEMO VERSION' (branco com brilho vermelho) por 'VERSÃO DE DEMONSTRAÇÃO'"""
    a = np.asarray(im.convert('RGB'), np.float32).copy()
    x0, y0, x1, y1 = 1135, 578, 1565, 636
    reg = a[y0:y1, x0:x1]; m = np.zeros(a.shape[:2], bool)
    m[y0:y1, x0:x1] = (reg.min(axis=2) > 140) | ((reg[..., 0] > 200) & (reg[..., 1] > 90))
    ys, xs = np.where(m); cap = ys.max() - ys.min()
    a = preenche(a, ndimage.binary_dilation(m, iterations=9))
    cx = (xs.min() + xs.max()) / 2
    escreve(a, 'VERSÃO DE DEMONSTRAÇÃO', ('Montserrat[wght].ttf', 500), cap, cx, ys.min(), (255, 240, 238),
            sombra=(230, 20, 10), raio=5, forca=0.75, larg_max=760, alinha='centro')
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')

def fight(orig):
    """'○ FIGHT': mantém o círculo e troca só a palavra"""
    al = np.asarray(orig)[..., 3]; col = al.max(axis=0) > 40
    # fim do círculo = primeira coluna vazia depois do primeiro trecho com tinta
    i = int(np.argmax(col));
    while i < len(col) and col[i]: i += 1
    corte = i + 2
    dir_ = orig.crop((corte, 0, orig.width, orig.height))
    novo_dir = desenha(dir_, 'LUTAR', 'Montserrat-Italic[wght].ttf', 800)
    out = orig.copy(); out.paste(Image.new('RGBA', dir_.size, (0, 0, 0, 0)), (corte, 0)); out.alpha_composite(novo_dir, (corte, 0))
    return out

def main(raiz_bkp, raiz_out, previa=None):
    L = os.path.join('layout_tex', 'EN')
    trabalhos = {
        'mtex_Event_Ctrl': [('PIC_EV_CTRL_00', tela_ctrl), ('PIC_FONT_FIGHT_00', fight)],
        'mtex_Event_Thx': [('PIC_GAME_END_00', tela_thx)],
        'mtex_Event_Title': [('PIC_FONT_PUSH_00', lambda o: desenha(o, 'APERTE QUALQUER BOTÃO', *APELIDOS['archivo']))],
    }
    for mt, itens in trabalhos.items():
        M = Mtex(os.path.join(raiz_bkp, L, mt + '.mtex'))
        for rec, fn in itens:
            novo = fn(M.recorte(rec)); M.cola(rec, novo)
            if previa: os.makedirs(previa, exist_ok=True); novo.save(os.path.join(previa, f'{mt}__{rec}.png'))
        os.makedirs(os.path.join(raiz_out, L), exist_ok=True)
        M.grava(os.path.join(raiz_out, L, mt + '.mtex')); print('ok', mt)

if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    pv = sys.argv[sys.argv.index('--previa') + 1] if '--previa' in sys.argv else None
    if pv in a: a.remove(pv)
    main(a[0], a[1], pv)
