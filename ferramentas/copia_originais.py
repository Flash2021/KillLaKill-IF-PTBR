"""Copia do jogo os arquivos originais que a montagem usa, conferindo o SHA-1:
- os 74 que a tradução troca (lista e SHA-1 em instalador/hashes.iss): .mes -> backup/EN/, .mtex -> backup/tex/;
- 9 texturas que só servem de referência para o tex.py (ferramentas/originais_extra.sha1) -> backup/tex/.
Uso: python ferramentas/copia_originais.py "<pasta do jogo>"   (ex.: "C:/Program Files (x86)/Steam/steamapps/common/KILL la KILL -IF")
Se o jogo já tiver a tradução, os originais vêm de "<pasta do jogo>/PTBR_Traducao/originais" (guardados pelo instalador)."""
import os, re, sys, shutil, hashlib
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv) < 2: sys.exit(__doc__)
J = sys.argv[1]
def sha1(p):
    d = hashlib.sha1()
    with open(p, 'rb') as a:
        for b in iter(lambda: a.read(1 << 20), b''): d.update(b)
    return d.hexdigest()
s = open(os.path.join(P, 'instalador', 'hashes.iss'), encoding='utf-8-sig').read()
campo = lambda n: dict(re.findall(n + r"\[(\d+)\] := '([^']*)';", s))
pac, rel, ho, ht = campo('Pacote'), campo('Rel'), campo('HOrig'), campo('HTrad')
itens = [(rel[k].replace('\\', '/'), ho[k], ht[k], pac[k]) for k in sorted(rel, key=int)]
for l in open(os.path.join(P, 'ferramentas', 'originais_extra.sha1'), encoding='utf-8'):
    h, n = l.split(None, 1); itens.append(('ResourceWin/' + n.strip(), h, None, None))
erro = n_ok = 0
for r, o_sha, t_sha, p in itens:
    sub = r[len('ResourceWin/'):]
    dest = os.path.join(P, 'backup', 'EN' if r.endswith('.mes') else 'tex', *sub.split('/'))
    cands = [os.path.join(J, *r.split('/'))] + ([os.path.join(J, 'PTBR_Traducao', 'originais', p)] if p else [])
    for c in cands:
        if os.path.exists(c) and sha1(c) == o_sha:
            os.makedirs(os.path.dirname(dest), exist_ok=True); shutil.copyfile(c, dest); n_ok += 1; break
    else:
        x = sha1(cands[0]) if os.path.exists(cands[0]) else None
        print(('JÁ TRADUZIDO no jogo e sem cópia em PTBR_Traducao/originais: ' if x and x == t_sha else 'FALTA ou DIFERENTE do original (a Steam atualizou o jogo?): ') + r); erro = 1
print('copiados', n_ok, 'de', len(itens))
sys.exit(erro)
