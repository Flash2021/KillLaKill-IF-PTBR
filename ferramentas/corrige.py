# uso: corrige.py arquivo.tsv  (ID<TAB>texto novo, \n literal; ou ID<TAB>=velho=>novo para trocar um trecho)
import sys,glob,os
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
novo={}
for l in open(sys.argv[1],encoding='utf8'):
    l=l.rstrip('\n')
    if l: a,b=l.split('\t',1); novo['U%05d'%int(a)]=b
feito=0
for f in sorted(glob.glob(P+'/traducao/pt/lote_*.tsv')):
    cru=open(f,encoding='utf8',newline='').read(); L=cru.split('\n'); mud=False
    for i,l in enumerate(L):
        k,_,v=l.partition('\t'); cr='\r' if v.endswith('\r') else ''; v=v.rstrip('\r')
        if k in novo:
            n=novo.pop(k)
            if n.startswith('='):
                a,b=n[1:].split('=>'); assert a in v,(k,a,v); n=v.replace(a,b)
            if n==v: print('igual',k); continue
            print(k,v,'=>',n); L[i]=k+'\t'+n+cr; mud=True; feito+=1
    if mud: open(f,'w',encoding='utf8',newline='').write('\n'.join(L))
print('mudadas',feito,'nao achadas',list(novo))
