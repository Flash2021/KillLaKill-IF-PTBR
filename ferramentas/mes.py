r"""Leitor/gravador dos .mes ("GSAM") de KILL la KILL -IF.
Layout:
  0x00 cabeçalho (0x40): "GSAM", 0x40, 1, off_entradas, n, 0,0,0, off_hash, n_baldes(0x100), ..., 0x10000, 0
  off_entradas: n x 32 B  = u32 off_rótulo, u32 tam_rótulo(bytes, ASCII/SJIS), u32 off_texto, u32 tam_texto(chars UTF-16), u32 1, 3x u32 0
  off_hash: n_baldes x 8 B = (u32 qtd, u32 off_lista)  — listas no fim do arquivo (dependem só dos rótulos)
  rótulos e textos: rótulo + NUL (alinhado a 8), texto UTF-16LE + NUL (alinhado a 8), entrada por entrada
  fim: listas da tabela de busca; arquivo completado com zeros até múltiplo de 0x80 (ver _fecha)
Uso:
  python mes.py conta <ResourceWin> [LANG]
  python mes.py teste <ResourceWin> [LANG]      (lê e regrava sem mudar nada; tem que sair idêntico)"""
import sys, os, struct, re

def _al(x, a=8): return (x + a - 1) // a * a

class Mes:
    def __init__(self, caminho):
        b = open(caminho, 'rb').read(); self.bruto = b
        assert b[:4] == b'GSAM', caminho
        self.cab = bytearray(b[:0x40])
        off, n = struct.unpack_from('<II', b, 0x0c)
        self.off_hash, self.n_baldes = struct.unpack_from('<II', b, 0x20)
        self.ent = []
        for i in range(n):
            e = list(struct.unpack_from('<8I', b, off + i * 32))
            lo, ll, to, tl = e[:4]
            self.ent.append({'rot': b[lo:lo + ll], 'txt': b[to:to + tl * 2].decode('utf-16le'), 'resto': e[4:]})
        self.baldes = [struct.unpack_from('<II', b, self.off_hash + 8 * i) for i in range(self.n_baldes)]
        usados = [o for q, o in self.baldes if q]
        self.ini_listas = min(usados) if usados else None
        fim_txt = max(self._fim_texto(i, b) for i in range(n)) if n else off + 0
        self.fim_textos = fim_txt
        self.listas = b[self.ini_listas:] if self.ini_listas else b''
        self.tam_original = len(b)

    def _fim_texto(self, i, b):
        e = struct.unpack_from('<4I', b, 0x40 + i * 32)
        return e[2] + e[3] * 2 + 2

    def textos(self): return [(e['rot'].decode('cp932', 'replace'), e['txt']) for e in self.ent]

    def grava(self, caminho=None):
        n = len(self.ent)
        pos = self.off_hash + 8 * self.n_baldes
        tabela = bytearray()
        for e in self.ent:
            bloco = e['rot'] + b'\0'; bloco += b'\0' * (_al(len(bloco)) - len(bloco))   # rótulo + NUL alinhado a 8
            pos_r = pos; pos += len(bloco)
            t = e['txt'].encode('utf-16le') + b'\0\0'; t += b'\0' * (_al(len(t)) - len(t))
            pos_t = pos; pos += len(t)
            tabela += struct.pack('<8I', pos_r, len(e['rot']), pos_t, len(e['txt']), *e['resto'])
            e['_b'] = bloco + t
        dados = b''.join(e.pop('_b') for e in self.ent)
        ini_listas = self.off_hash + 8 * self.n_baldes + len(dados)
        delta = (ini_listas - self.ini_listas) if self.ini_listas else 0
        baldes = b''.join(struct.pack('<II', q, (o + delta) if q else o) for q, o in self.baldes)
        out = bytes(self.cab) + bytes(tabela) + b'\0' * (self.off_hash - 0x40 - len(tabela)) + baldes + dados + self.listas
        if caminho: open(caminho, 'wb').write(out)
        return out

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    cmd, raiz = sys.argv[1], sys.argv[2]; lang = sys.argv[3] if len(sys.argv) > 3 else 'EN'
    arqs = [os.path.join(r, f) for r, _, fs in os.walk(raiz) for f in fs if f == f'_{lang}.mes']
    if cmd == 'teste':
        ok = 0
        for a in arqs:
            m = Mes(a); novo = m.grava()
            if novo == m.bruto: ok += 1
            else:
                dif = next((i for i in range(min(len(novo), len(m.bruto))) if novo[i] != m.bruto[i]), None)
                print('DIFERENTE', os.path.relpath(a, raiz), len(novo), len(m.bruto), 'primeira dif', dif)
        print(f'{ok}/{len(arqs)} idênticos')
    elif cmd == 'conta':
        uni = set(); n = 0
        for a in arqs:
            t = Mes(a).textos(); n += len(t)
            uni.update(re.sub(r'<[^>]*>', '', x) for _, x in t if x.strip())
        print(f'{lang}: {n} entradas, {len(uni)} únicos, {sum(len(s) for s in uni)} caracteres')
