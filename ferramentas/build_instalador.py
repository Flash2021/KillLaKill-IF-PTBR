r"""Copia os arquivos traduzidos (build\ResourceWin = textos, build_tex = texturas) para instalador\arquivos\
e gera instalador\hashes.iss (tabela SHA-1 original/traduzido) e instalador\arquivos.iss (seção [Files]).
Rodar depois de build.py e tex.py gera."""
import os, hashlib, shutil
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
I = os.path.join(P, 'instalador'); A = os.path.join(I, 'arquivos'); os.makedirs(A, exist_ok=True)
# (pasta traduzida, pasta dos originais) -> caminhos relativos a ResourceWin
FONTES = [(os.path.join(P, 'build', 'ResourceWin'), os.path.join(P, 'backup', 'EN')),
          (os.path.join(P, 'build_tex'), os.path.join(P, 'backup', 'tex'))]
sha = lambda p: hashlib.sha1(open(p, 'rb').read()).hexdigest()
itens = []
for trad, orig in FONTES:
    for r, _, fs in os.walk(trad):
        for f in fs:
            rel = os.path.relpath(os.path.join(r, f), trad)
            itens.append((rel, os.path.join(r, f), os.path.join(orig, rel)))
itens.sort()
for f in os.listdir(A): os.remove(os.path.join(A, f))   # pasta gerada: só contém cópias
linhas, files = [], []
for k, (rel, t, o) in enumerate(itens):
    pac = rel.replace(os.sep, '_')          # nome estável entre versões (o backup do jogo usa este nome)
    shutil.copyfile(t, os.path.join(A, pac))
    ho, ht = sha(o), sha(t)
    assert ho != ht, rel
    linhas += [f"  Pacote[{k}] := '{pac}';", f"  Rel[{k}] := 'ResourceWin\\{rel}';",
               f"  HOrig[{k}] := '{ho}';", f"  HTrad[{k}] := '{ht}';"]
    files.append(f'Source: "arquivos\\{pac}"; DestDir: "{{tmp}}"; Flags: dontcopy')
open(os.path.join(I, 'hashes.iss'), 'w', encoding='utf-8-sig').write(
    '// gerado por ferramentas\\build_instalador.py\n'
    f'const\n  N = {len(itens)};\nvar\n  Pacote, Rel, HOrig, HTrad: array[0..{len(itens) - 1}] of String;\n\n'
    'procedure CarregaTabela;\nbegin\n' + '\n'.join(linhas) + '\nend;\n')
open(os.path.join(I, 'arquivos.iss'), 'w', encoding='utf-8-sig').write(
    '; gerado por ferramentas\\build_instalador.py\n' + '\n'.join(files) + '\n')
print('ok:', len(itens), 'arquivos')
