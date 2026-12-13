r"""Monta a fila de tradução: cada par único (JP, EN) vira uma unidade Unnnnn, na ordem:
menus/sistema (message\*), história (KlkStory, na ordem do arquivo), tutoriais/história de batalha, falas de batalha por personagem.
Saída: traducao\fila.json ({id, jp, en, ocorrencias:[arquivo:rotulo], falante}) e traducao\lotes\lote_NNN.txt (200 por lote)."""
import os, json, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = json.load(open(os.path.join(P, 'dados', 'pares.json'), encoding='utf-8'))
def ordem(o):
    a = o['arquivo']
    if a.startswith('message/'): g = 0
    elif a.startswith('KlkStory'): g = 1
    elif 'STORY_BATTLE' in a or 'TUTORIAL' in a: g = 2
    else: g = 3
    return (g, a, o['i'])
fila = {}; seq = []
for o in sorted(L, key=ordem):
    if not o['jp'].strip() and not o['en'].strip(): continue
    k = (o['jp'], o['en'])
    if k not in fila:
        fila[k] = {'id': f'U{len(fila) + 1:05d}', 'jp': o['jp'], 'en': o['en'], 'ocorrencias': [], 'falante': ''}
        seq.append(fila[k])
    u = fila[k]
    u['ocorrencias'].append(f"{o['arquivo']}:{o['rotulo']}")
    f = o.get('falante') or (o['arquivo'].split('_')[-2] if o['arquivo'].endswith('_ACT') else '')
    if f and f not in u['falante'].split('/'): u['falante'] = '/'.join(x for x in [u['falante'], f] if x)
T = os.path.join(P, 'traducao'); os.makedirs(os.path.join(T, 'lotes'), exist_ok=True); os.makedirs(os.path.join(T, 'pt'), exist_ok=True)
json.dump(seq, open(os.path.join(T, 'fila.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
N = 200
for n in range(0, len(seq), N):
    with open(os.path.join(T, 'lotes', f'lote_{n // N:03d}.txt'), 'w', encoding='utf-8') as s:
        for u in seq[n:n + N]:
            oc = u['ocorrencias'][0] + (f' (+{len(u["ocorrencias"]) - 1})' if len(u['ocorrencias']) > 1 else '')
            s.write(f"### {u['id']}  [{u['falante'] or '-'}]  {oc}\nJP: {u['jp']!r}\nEN: {u['en']!r}\n")
print(len(seq), 'unidades,', (len(seq) + N - 1) // N, 'lotes')
print(collections.Counter(ordem({'arquivo': u['ocorrencias'][0].split(':')[0], 'i': 0})[0] for u in seq))
