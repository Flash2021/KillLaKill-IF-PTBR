r"""Lê traducao\pt\*.tsv (ID<TAB>PT, '\n' literal = quebra) e confere contra traducao\fila.json:
 - ID existe e não repete; - variáveis/ícones ({XX}, %d, %ls, %s, %%) iguais ao JP ou ao EN;
 - linha visível não muito maior que a maior linha do EN (aviso).
Uso: python valida.py   → imprime avisos e o progresso. Função carrega() é usada pelo build."""
import os, re, json, sys, glob
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(P, 'traducao')
VAR = re.compile(r'\{[A-Z0-9_]+\}|%l?[sd]|%\d*d|%%|<[^>]+>')

def carrega(avisar=True):
    fila = {u['id']: u for u in json.load(open(os.path.join(T, 'fila.json'), encoding='utf-8'))}
    pt = {}; avisos = []
    for arq in sorted(glob.glob(os.path.join(T, 'pt', '*.tsv'))):
        for n, linha in enumerate(open(arq, encoding='utf-8-sig').read().split('\n'), 1):
            if not linha.strip() or linha.startswith('#'): continue
            if '\t' not in linha: avisos.append(f'{os.path.basename(arq)}:{n} sem TAB'); continue
            i, txt = linha.split('\t', 1)
            i = i.strip(); txt = txt.rstrip('\r').replace('\\n', '\n')
            if i not in fila: avisos.append(f'{os.path.basename(arq)}:{n} ID desconhecido {i}'); continue
            if i in pt: avisos.append(f'{os.path.basename(arq)}:{n} {i} repetido')
            u = fila[i]
            v = sorted(VAR.findall(txt))
            if v != sorted(VAR.findall(u['jp'])) and v != sorted(VAR.findall(u['en'])):
                avisos.append(f'{i}: variáveis {v} ≠ JP {sorted(VAR.findall(u["jp"]))} / EN {sorted(VAR.findall(u["en"]))}')
            ref = u['en'] if u['en'].strip() else u['jp']
            linhas_ref = VAR.sub('', ref).split('\n')
            maior = max([len(x) for x in linhas_ref] + [0]) * (1 if u['en'].strip() else 2)   # JP: 1 caractere ≈ 2 latinos
            # texto já quebrado à mão (balões de chat etc.): respeitar a largura; senão, folga maior
            lim = max(maior + 3, 21) if len(linhas_ref) > 1 and maior <= 30 else max(maior + 14, 40)
            if any('MES_CMD_LIST' in oc for oc in u['ocorrencias']): lim = max(lim, 41)   # tela de golpes: EN chega a ~41
            if any('KlkStory' in oc and ':STS_' in oc for oc in u['ocorrencias']): lim = max(lim, 72)   # caixa de diálogo da história: EN usa linhas de 80-90
            for x in VAR.sub('', txt).split('\n'):
                if len(x) > lim: avisos.append(f'{i}: linha longa ({len(x)} > {lim}): {x[:60]}')
            pt[i] = txt
    if avisar:
        for a in avisos: print('AVISO', a)
    return fila, pt, avisos

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    fila, pt, av = carrega()
    tc = lambda us: sum(len(u['jp']) for u in us)
    print(f'{len(pt)}/{len(fila)} unidades ({100*len(pt)/len(fila):.1f}%), '
          f'texto JP {100*tc(fila[i] for i in pt)/tc(fila.values()):.1f}%, {len(av)} avisos')
