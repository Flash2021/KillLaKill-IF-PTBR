"""Gera traduções para as listas repetitivas da galeria (músicas, vozes) a partir do JP."""
import sys, json, re, os
sys.stdout.reconfigure(encoding='utf-8')
T = os.path.join(os.path.dirname(__file__), '..', 'traducao')
fila = json.load(open(os.path.join(T, 'fila.json'), encoding='utf-8'))
NOMES = {'鬼龍院 皐月': 'Kiryuin Satsuki', '纏 流子': 'Matoi Ryuko', '蟇郡 苛': 'Gamagori Ira', '猿投山 渦': 'Sanageyama Uzu',
         '犬牟田 宝火': 'Inumuta Houka', '蛇崩 乃音': 'Jakuzure Nonon', '針目 縫': 'Harime Nui', '鬼龍院 羅暁': 'Kiryuin Ragyo',
         '満艦飾 マコ': 'Mankanshoku Mako', 'ヌーディストビーチ': 'Nudist Beach', '伊織 糸郎': 'Iori Shiro',
         '皐月＆流子': 'Satsuki & Ryuko', '四天王': 'Elite dos Quatro', '皐月': 'Satsuki', '流子': 'Ryuko', '縫': 'Nui',
         '羅暁': 'Ragyo', 'マコ': 'Mako', '蟇郡': 'Gamagori', '猿投山': 'Sanageyama', '犬牟田': 'Inumuta', '蛇崩': 'Jakuzure',
         '鮮血': 'Senketsu', '纏 流子＆鮮血': 'Matoi Ryuko & Senketsu'}
TIPO = {'愚弄': 'Deboche', '挑発': 'Provocação', '罵倒': 'Ofensa'}
FW = str.maketrans('ＡＢＣＤＥＦＧＨ', 'ABCDEFGH')

def nome(n):
    return NOMES.get(n.strip(), None)

def traduz(jp):
    s = jp.replace('　', ' ').translate(FW).strip()
    ver = ''
    m = re.search(r'\s*Ver\s*([A-Z])$', s)
    if m: ver = ' Ver. ' + m.group(1); s = s[:m.start()].strip()
    m = re.match(r'^(.+?)のテーマ(?: (最終戦|血威圧倒)Remix)?（イントロ＆ループ）$', s)
    if m and nome(m.group(1)):
        r = 'Tema de ' + nome(m.group(1))
        if m.group(2) == '最終戦': r += ' - Remix da Batalha Final'
        elif m.group(2): r += ' - Remix Ketsui Avassalador'
        return r + ' (Intro e Loop)'
    m = re.match(r'^(.+?)の勝利曲（イントロ＆ループ）$', s)
    if m and nome(m.group(1)): return 'Música de Vitória de ' + nome(m.group(1)) + ' (Intro e Loop)'
    m = re.match(r'^(登場|勝利)演出 VS (.+)$', s)
    if m and nome(m.group(2)): return ('Entrada' if m.group(1) == '登場' else 'Vitória') + ' vs. ' + nome(m.group(2)) + ver
    m = re.match(r'^(?:ストーリーバトル([A-D]?)用 )?血威表明縁絶 主張 (愚弄|挑発|罵倒) 血威レベル(\d)$', s)
    if m:
        p = f'História {m.group(1)}: ' if m.group(1) else ''
        return f'{p}Ketsui Hyoumei Enzetsu: Argumentar/{TIPO[m.group(2)]} Nv.{m.group(3)}{ver}'
    m = re.match(r'^(ストーリーバトル用 )?血威表明縁絶 反論 (愚弄|挑発|罵倒)(?: 対 (.+))?$', s)
    if m:
        p = 'História: ' if m.group(1) else ''
        r = f'{p}Ketsui Hyoumei Enzetsu: Rebater/{TIPO[m.group(2)]}'
        if m.group(3):
            if not nome(m.group(3)): return None
            r += ' vs. ' + nome(m.group(3))
        return r + ver
    return None

if __name__ == '__main__':
    ini, fim = int(sys.argv[1]), int(sys.argv[2])
    saida = []; falta = []
    for u in fila:
        n = int(u['id'][1:])
        if ini <= n <= fim and any('GALLERY_TEXT_' in oc for oc in u['ocorrencias']):
            t = traduz(u['jp'])
            if t: saida.append(f"{u['id']}\t{t}")
            else: falta.append(u['id'] + ' ' + u['jp'])
    print('\n'.join(saida))
    print('FALTA:', *falta, sep='\n', file=sys.stderr)
