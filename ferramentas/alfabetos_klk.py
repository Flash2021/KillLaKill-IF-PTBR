"""Alfabetos com as letras ORIGINAIS das texturas de KILL la KILL -IF (fidelidade de fonte).
Letras ausentes no original são montadas a partir de letras parecidas da mesma fonte; acentos são
desenhados na grossura do traço da fonte. Saída: ferramentas/alfabetos/<nome>/.
Uso: python alfabetos_klk.py [pasta_previa]"""
import os, sys
import numpy as np
from PIL import Image
F = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(F)
sys.path.insert(0, F)
import alfabeto as A
from alfabeto import H0, TOPO, BAIXO, corridas, poligono
from tex import Mtex

BKP = os.path.join(R, 'backup', 'tex')
_idx = {}
for r, _, fs in os.walk(BKP):
    for f in fs:
        if f.endswith('.mtex') and f[:-5] not in _idx: _idx[f[:-5]] = os.path.join(r, f)
_cache = {}
def rec(m, r):
    if m not in _cache: _cache[m] = Mtex(_idx[m])
    return np.asarray(_cache[m].recorte(r).convert('RGBA'))

BRILHO = 'expr=(np.minimum(r,g)>170)*(a>200)'     # miolo claro dos textos com brilho laranja
BRANCO = 'claro=170'
VERMELHO = 'expr=(r>140)*(a>220)*(g<200)'

def junta_amostras(nome, amostras, prev=None):
    alf = A.Alfabeto(nome)
    for m, r, t, c in amostras:
        alf.adiciona(A.extrai(rec(m, r), t, c), f'{m[5:] if m.startswith("mtex_") else m} {t}')
    alf.nivela()   # letras de amostras diferentes na mesma linha de base
    return alf

def fecha(alf, prev, acentos, espaco=0.30, **kw):
    A.acentua(alf, acentos, **{'alt': 0.19, 'folga': 0.05, 'esp': 0.55, 'larg': 0.6, 'ced': 0.75, **kw})
    alf.espaco = espaco * H0
    alf.salva(os.path.join(F, 'alfabetos', alf.nome))
    if prev: alf.folha(os.path.join(prev, f'alfabeto_{alf.nome}.png'))
    return alf

def b_de_p(P, D, trc):
    """B: duas barrigas (a do P em cima, a mesma um pouco mais larga embaixo) na haste"""
    mid = TOPO + H0 // 2
    r_ = corridas(P[:, int(trc) + 6])                  # barras do P: cima e fim da barriga
    fim = r_[1][1] if len(r_) > 1 else mid
    bar = P[TOPO:fim]                                   # barriga do P
    w = P.shape[1]
    sup = np.asarray(Image.fromarray(bar, 'F').resize((int(w * 0.95), H0 // 2 + int(trc * 0.25)), Image.BICUBIC), np.float32)
    inf = np.asarray(Image.fromarray(bar, 'F').resize((w, H0 - sup.shape[0] + int(trc * 0.5)), Image.BICUBIC), np.float32)
    g = np.zeros((P.shape[0], w), np.float32)
    g[TOPO:TOPO + sup.shape[0], :sup.shape[1]] = np.maximum(g[TOPO:TOPO + sup.shape[0], :sup.shape[1]], sup)
    y0 = TOPO + H0 - inf.shape[0]
    g[y0:TOPO + H0] = np.maximum(g[y0:TOPO + H0], inf)
    g[TOPO:TOPO + H0, :int(trc)] = np.maximum(g[TOPO:TOPO + H0, :int(trc)], P[TOPO:TOPO + H0, :int(trc)])
    return np.clip(g, 0, 1)

def ordinal(Ag, trc):
    """ª: A pequeno no alto + sublinhado"""
    h = int(H0 * 0.5); w = max(1, int(Ag.shape[1] * 0.5))
    a = np.asarray(Image.fromarray(Ag[TOPO:TOPO + H0], 'F').resize((w, h), Image.BICUBIC), np.float32)
    g = np.zeros((Ag.shape[0], w + 4), np.float32)
    g[TOPO:TOPO + h, 2:2 + w] = a
    t = max(2, int(trc * 0.5)); y = TOPO + h + int(H0 * 0.08)
    g[y:y + t, 2:2 + w] = 1
    return g

def monta(prev=None):
    out = []
    # ---- condensada pesada (menu principal, online, história, galeria)
    alf = junta_amostras('klk_cond', [
        ('mtex_MainMenu', 'PIC_PRA_FONT_TUTO_00', 'TUTORIAL', BRILHO),
        ('mtex_MainMenu', 'PIC_FONT_VS_FREE_ON_00', 'FREE BATTLE', BRILHO),
        ('mtex_MainMenu', 'PIC_FONT_VS_ONLINE_ON_00', 'PLAYER MATCH', BRILHO),
        ('mtex_MainMenu', 'PIC_FONT_VS_RANKING_ON_00', 'RANKED MATCH', BRILHO),
        ('mtex_MainMenu', 'PIC_FONT_VS_TOURNAMENT_ON_00', 'SURVIVAL', BRILHO),
        ('mtex_MainMenu', 'PIC_PRA_FONT_CO_00', 'COVERS CHALLENGE', BRILHO),
        ('mtex_Gallery', 'PIC_GALL_FONT_FIG_00', 'DIGITAL FIGURE', BRILHO),
        ('mtex_Gallery', 'PIC_GALL_FONT_GLO_00', 'GLOSSARY', BRILHO),
        ('mtex_Gallery', 'PIC_GALL_FONT_REPLAY_00', 'REPLAY LIST', BRILHO),
        ('mtex_Gallery', 'PIC_GALL_FONT_SOUND_00', 'SOUND TEST', BRILHO),
        ('mtex_Gallery', 'PIC_GALL_FONT_VOICE_00', 'VOICE LIBRARY', BRILHO),
        ('mtex_Gallery_Cmp', 'PIC_FONT_BG00_OFF_00', 'HONNOUJI ACADEMY', BRANCO),
        ('mtex_Gallery_Cmp', 'PIC_FONT_BG02_OFF_00', 'HONNOU-CHO', BRANCO),
    ] + [('mtex_StoryMenu', 'PIC_STORY_EP%02d_00' % n, 'EPISODE%d' % n, BRILHO) for n in range(2, 11)])
    trc = alf.trc
    alf.g['Q'] = A.q_de_o(alf.g['O'], trc); alf.fontes['Q'] = 'O + perna'
    alf.g['X'] = A.x_diagonais(alf.g['V'].shape[1] * 0.95, trc * 1.15); alf.fontes['X'] = 'diagonais do V'
    alf.g['Z'] = A.z_de_barras(alf.g['E'], alf.g['T'], trc, alf.g['E'].shape[1]); alf.fontes['Z'] = 'barras do T/E + diagonal'
    out.append(fecha(alf, prev, 'ÁÃÇÊÍÓÕÉÚÀÂÔ', 0.28))

    # ---- áspera larga (lista de comandos, opções de treino, resultado)
    alf = junta_amostras('klk_bruta', [
        ('mtex_ActionHud_Base', 'PIC_FONT_COMMANDLIST_00', 'COMMAND LIST', BRANCO),
        ('mtex_ActionHud_Base', 'PIC_FONT_TRA_OP_00', 'TRAINING SETTINGS', BRANCO),
        ('mtex_ActionHud_Base', 'PIC_FONT_DIF_RE_00', 'CHANGE DIFFICULTY AND RETRY', BRANCO),
        ('mtex_ActionResult', 'PIC_CO_RES_KILL_00_00', 'KILL COUNT', VERMELHO),
        ('mtex_ActionResult', 'PIC_FONT_CHAP_00', 'EPISODE', VERMELHO),
        ('mtex_ActionResult', 'PIC_FONT_CLEAR_00', 'CLEAR', VERMELHO),
    ])
    trc = alf.trc
    alf.g['B'] = b_de_p(alf.g['P'], alf.g['D'], trc); alf.fontes['B'] = 'haste + barrigas do P'
    alf.g['V'] = A.v_de_a(alf.g['A'], trc); alf.fontes['V'] = 'A de cabeça para baixo'
    alf.g['Q'] = A.q_de_o(alf.g['O'], trc); alf.fontes['Q'] = 'O + perna'
    U = alf.g['U'].copy(); r_ = corridas(U[TOPO + H0 // 3])
    if len(r_) >= 2: U[:TOPO + int(H0 * 0.62), :r_[0][1] + 1] = 0
    c = np.where(U.max(0) > 0.05)[0]; alf.g['J'] = U[:, max(0, c[0] - 2):]; alf.fontes['J'] = 'U sem a haste esquerda em cima'
    out.append(fecha(alf, prev, 'ÁÃÇÊÍÓÕÉÚÀÂÔ', 0.28))

    # ---- áspera estreita (patentes, estrelas, resultados, contra-ataque)
    amos = [('mtex_ActionHud_Network', 'PIC_FONT_IN_DANI1_00', 'THIRD CLASS SOLDIER', BRANCO),
            ('mtex_ActionHud_Network', 'PIC_FONT_IN_DANI2_00', 'SECOND CLASS SOLDIER', BRANCO),
            ('mtex_ActionHud_Network', 'PIC_FONT_IN_DANI8_00', 'MAJOR', BRANCO),
            ('mtex_ActionHud_Network', 'PIC_FONT_IN_DANI9_00', 'LIEUTENANT', BRANCO),
            ('mtex_ActionHud_Network', 'PIC_FONT_IN_DANI13_00', 'ADMIRAL', BRANCO),
            ('mtex_ActionHud_Network', 'PIC_FONT_IN_DANI14_00', 'ELITE FOUR', BRANCO),
            ('mtex_ActionHud_Network', 'PIC_FONT_IN_DANI4_00', 'BENCH', BRANCO),
            ('mtex_ActionHud_Network', 'PIC_FONT_IN_HUTATUBOSHI_00', 'TWO-STAR', BRANCO),
            ('mtex_ActionHud_Network', 'PIC_FONT_IN_DANI6_00', 'VICE CHAIR', BRANCO),
            ('mtex_ActionResult', 'PIC_FONT_RESULT_BA_00', 'BASIC ACTION', VERMELHO),
            ('mtex_ActionResult', 'PIC_FONT_RESULT_OA_00', 'TECHNICAL ATTACKS', VERMELHO),
            ('mtex_ActionResult', 'PIC_FONT_RESULT_LA_00', 'LONG RANGE ATTACKS', VERMELHO),
            ('mtex_ActionResult', 'PIC_FONT_PHY_00', 'HP', VERMELHO)]
    amos += [('mtex_ActionHud_Network', 'PIC_FONT_IN_NUM%d_00' % n, str(n), BRANCO) for n in range(10)]
    alf = junta_amostras('klk_brutacond', amos)
    trc = alf.trc
    alf.g['Q'] = A.q_de_o(alf.g['O'], trc); alf.fontes['Q'] = 'O + perna'
    alf.g['X'] = A.x_diagonais(alf.g['V'].shape[1] * 0.95, trc * 1.15); alf.fontes['X'] = 'diagonais do V'
    alf.g['ª'] = ordinal(alf.g['A'], trc); alf.fontes['ª'] = 'A pequeno + traço'
    out.append(fecha(alf, prev, 'ÁÀÂÃÇÉÊÍÓÕÚÔ', 0.28))

    # ---- Ketsui (efeitos): todas as letras existem no original
    alf = junta_amostras('klk_ketsui', [
        ('mtex_Ketsui', 'PIC_KE3KOUKABA_00', 'LIFE RECOVERY', BRANCO),
        ('mtex_Ketsui', 'PIC_KE3KOUKAGU_00', 'ADDITIONAL DAMAGE', BRANCO),
        ('mtex_Ketsui', 'PIC_KE3KOUKATYO_00', 'INCREASE SP GAUGE', BRANCO)])
    out.append(fecha(alf, prev, '', 0.30))

    # ---- golpe final da Ryuko (SCISSOR BLADE: DECAPITATION MODE): itálica condensada própria
    alf = junta_amostras('klk_golpe', [('MTE_RYU_SP03', 'sp2_text00', 'SCISSOR BLADE: DECAPITATION MODE', VERMELHO)])
    trc = alf.trc; O = alf.g['O']; mid = TOPO + H0 // 2
    U = O.copy(); r_ = corridas(O[mid]); 
    if len(r_) >= 2:
        U[:mid] = 0
        U[TOPO:mid, r_[0][0]:r_[0][1]] = 1; U[TOPO:mid, r_[-1][0]:r_[-1][1]] = 1
    alf.g['U'] = U; alf.fontes['U'] = 'O aberto em cima + hastes'
    E = alf.g['E']; rb = corridas(E[:, E.shape[1] // 2]); t = (rb[1][1] - rb[1][0]) if len(rb) >= 3 else int(trc)
    hf = np.zeros((E.shape[0], int(H0 * 0.42)), np.float32); hf[mid - t // 2:mid - t // 2 + t] = 1
    alf.g['-'] = hf; alf.fontes['-'] = 'barra do E'
    out.append(fecha(alf, prev, 'ÂÃÇÁÉÊÍÓÕÚ', 0.30))

    # ---- NO RECORD (seleção de personagem): S e M montados
    alf = junta_amostras('klk_recorde', [('mtex_CharacterSelect', 'PIC_FONT_NO_RE_00', 'NO RECORD', BRANCO)])
    trc = alf.trc; C = alf.g['C']; w = C.shape[1]; mid = TOPO + H0 // 2; t = int(round(trc))
    S = np.zeros_like(C)
    S[:mid] = C[:mid]                                   # metade de cima do C (barra + haste esquerda)
    S[mid:] = C[mid:, ::-1]                             # metade de baixo do C espelhado (haste direita + barra)
    S[mid - t // 2:mid - t // 2 + t, :] = 1             # barra do meio
    alf.g['S'] = S; alf.fontes['S'] = 'metades do C + barra'
    N = alf.g['N']; wn = N.shape[1]
    M = np.zeros_like(N); M[:, :t + 1] = N[:, :t + 1]; M[:, wn - t - 1:] = N[:, wn - t - 1:]
    M = np.maximum(M, poligono(M.shape, [(0, TOPO), (t, TOPO), (wn / 2 + t / 2, TOPO + H0 * 0.62), (wn / 2 - t / 2, TOPO + H0 * 0.62)]))
    M = np.maximum(M, poligono(M.shape, [(wn, TOPO), (wn - t, TOPO), (wn / 2 - t / 2, TOPO + H0 * 0.62), (wn / 2 + t / 2, TOPO + H0 * 0.62)]))
    alf.g['M'] = M; alf.fontes['M'] = 'hastes do N + V no meio'
    out.append(fecha(alf, prev, '', 0.35))
    return out

if __name__ == '__main__':
    for a in monta(sys.argv[1] if len(sys.argv) > 1 else None):
        print(a.nome, ascii(''.join(sorted(a.g))), 'traço %.1f vão %.1f' % (a.trc, a.gap))
