r"""Teste-piloto: o PT-BR ocupa o slot do INGLÊS (decisão do usuário, 2026-12-07: sem mexer no executável).
1) guarda os _EN.mes originais em backup\EN\ (só na primeira vez);
2) grava cada _EN.mes = inglês original com algumas frases de teste em PT (acentos) no menu principal.
Restaurar: python piloto.py restaura"""
import os, sys, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mes
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = r'C:\Program Files (x86)\Steam\steamapps\common\KILL la KILL -IF\ResourceWin'
BK = os.path.join(P, 'backup', 'EN')
TESTE = {
    'MAINMENU_DESC_00_00': 'Avance pela história lutando. (teste: ã õ ç á é í ó ú â ê ô à — Ã Õ Ç É Ú)',
    'MAINMENU_DESC_01_00': 'Lute em vários modos de batalha. Ação e emoção!',
    'MAINMENU_DESC_02_00': 'Aprenda o básico e treine suas habilidades.',
    'MAINMENU_DESC_03_00': 'Confira os extras do jogo: galeria, músicas e ilustrações.',
    'BOOTMENU_POPUP_02_00': 'Verificando DLCs...',
}
arqs = [os.path.join(r, f) for r, _, fs in os.walk(G) for f in fs if f == '_EN.mes']
if len(sys.argv) > 1 and sys.argv[1] == 'restaura':
    for a in arqs: shutil.copyfile(os.path.join(BK, os.path.relpath(a, G)), a)
    print('restaurado', len(arqs)); sys.exit()
for a in arqs:
    b = os.path.join(BK, os.path.relpath(a, G))
    if not os.path.exists(b):
        os.makedirs(os.path.dirname(b), exist_ok=True); shutil.copyfile(a, b)
n = 0
for a in arqs:
    en = mes.Mes(os.path.join(BK, os.path.relpath(a, G)))      # sempre a partir do original
    for e in en.ent:
        k = e['rot'].decode('cp932', 'replace')
        if k in TESTE: e['txt'] = TESTE[k]; n += 1
    en.grava(a)
print(len(arqs), 'arquivos _EN.mes gravados,', n, 'frases de teste')
