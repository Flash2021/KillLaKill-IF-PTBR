r"""Descobre quem fala cada legenda da história, pelos scripts de cena (script_story.pac / script_demo.pac):
no .spb, cada bloco de legendas "MES_xxxxSTS_..." vem depois das referências de voz "VOI_xxxxVOI_STS_xx_<COD>nn".
Grava dados\falantes.json {rotulo: [códigos das vozes do bloco, na ordem]} e acrescenta 'falante' em dados\pares.json."""
import os, re, json, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = r'C:\Program Files (x86)\Steam\steamapps\common\KILL la KILL -IF\ResourceWin\script'
res = {}
for pac in ('script_story.pac', 'script_demo.pac'):
    b = open(os.path.join(G, pac), 'rb').read()
    toks = [(m.start(), m.group().decode()) for m in re.finditer(rb'(?:VOI_\w{4}VOI_[A-Z0-9_]+|MES_\w{4}(?:STS|A|REV)_[A-Za-z0-9_]+)', b)]
    vozes = []; ultimo_mes = False
    for pos, t in toks:
        if t.startswith('VOI_'):
            if ultimo_mes: vozes = []
            m = re.search(r'_([A-Z]{3})\d+[a-z]?$', t)
            vozes.append(m.group(1) if m else t[13:]); ultimo_mes = False
        else:
            rot = t[8:]
            res.setdefault(rot, list(vozes)); ultimo_mes = True
json.dump(res, open(os.path.join(P, 'dados', 'falantes.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
L = json.load(open(os.path.join(P, 'dados', 'pares.json'), encoding='utf-8'))
n = 0
for o in L:
    if o['rotulo'] in res:
        o['falante'] = '/'.join(dict.fromkeys(res[o['rotulo']])); n += 1
json.dump(L, open(os.path.join(P, 'dados', 'pares.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
hist = [o for o in L if o['arquivo'].startswith('KlkStory') and o['jp'].strip()]
print(len(res), 'rótulos com bloco de voz;', n, 'pares marcados;', sum(1 for o in hist if o.get('falante')), '/', len(hist), 'falas da história com falante')
print(collections.Counter(c for v in res.values() for c in dict.fromkeys(v)).most_common(30))
