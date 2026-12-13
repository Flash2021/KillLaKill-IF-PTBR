r"""Gera os _EN.mes traduzidos em build\ResourceWin\... (base: originais em backup\EN) e, com --instalar,
copia para o jogo. Unidades sem tradução ficam com o texto original em inglês.
Uso: python build.py [--instalar]"""
import os, sys, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mes, valida
sys.stdout.reconfigure(encoding='utf-8')
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BK = os.path.join(P, 'backup', 'EN'); OUT = os.path.join(P, 'build', 'ResourceWin')
G = r'C:\Program Files (x86)\Steam\steamapps\common\KILL la KILL -IF\ResourceWin'
fila, pt, av = valida.carrega(avisar=False)
mapa = {}
for i, u in fila.items():
    if i in pt:
        for oc in u['ocorrencias']: mapa[oc] = pt[i]
n = tot = 0
for r, _, fs in os.walk(BK):
    if '_EN.mes' not in fs: continue
    rel = os.path.relpath(r, BK)
    m = mes.Mes(os.path.join(r, '_EN.mes'))
    for e in m.ent:
        k = f"{rel.replace(os.sep, '/')}:{e['rot'].decode('cp932', 'replace')}"
        tot += 1
        if k in mapa: e['txt'] = mapa[k]; n += 1
    os.makedirs(os.path.join(OUT, rel), exist_ok=True)
    m.grava(os.path.join(OUT, rel, '_EN.mes'))
print(f'{n}/{tot} entradas traduzidas ({len(pt)}/{len(fila)} unidades), {len(av)} avisos')
if '--instalar' in sys.argv:
    for r, _, fs in os.walk(OUT):
        for f in fs:
            rel = os.path.relpath(os.path.join(r, f), OUT); shutil.copyfile(os.path.join(r, f), os.path.join(G, rel))
    print('instalado no jogo')
