r"""Extrai pares JP/EN de todos os .mes (dos originais: EN do backup\EN, JP do jogo) para dados\pares.json
[{arquivo, i, rotulo, jp, en}] e mostra estatística dos códigos de personagem nos rótulos."""
import os, sys, json, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mes
sys.stdout.reconfigure(encoding='utf-8')
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = r'C:\Program Files (x86)\Steam\steamapps\common\KILL la KILL -IF\ResourceWin'
BK = os.path.join(P, 'backup', 'EN')
out = []
for r, _, fs in os.walk(G):
    if '_JP.mes' not in fs: continue
    rel = os.path.relpath(r, G)
    jp = mes.Mes(os.path.join(r, '_JP.mes')).textos()
    en = mes.Mes(os.path.join(BK, rel, '_EN.mes')).textos()
    assert [k for k, _ in jp] == [k for k, _ in en], rel
    for i, ((k, j), (_, e)) in enumerate(zip(jp, en)):
        out.append({'arquivo': rel.replace('\\', '/'), 'i': i, 'rotulo': k, 'jp': j, 'en': e})
os.makedirs(os.path.join(P, 'dados'), exist_ok=True)
json.dump(out, open(os.path.join(P, 'dados', 'pares.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(out), 'entradas;', sum(1 for o in out if o['en'].strip()), 'com texto EN')
cod = collections.Counter()
for o in out:
    if not o['en'].strip(): continue
    for c in re.findall(r'(?<![A-Z])([A-Z]{3})(?![A-Z])', o['rotulo']): cod[c] += 1
print(cod.most_common(60))
