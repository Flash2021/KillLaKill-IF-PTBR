r"""Releitura so em portugues: le_pt.py <pasta_saida>  -> pecas de ate 28 KB: historia, tutoriais/lutas, menus. 'ID quem rotulo| texto' (/ = quebra)
e repetidas.txt = mesmo japones (sem pontuacao) com portugues diferente."""
import os,sys,json,re,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from valida import carrega
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F,pt,_=carrega(False);S=sys.argv[1];os.makedirs(S,exist_ok=True)
U={(u['jp'],u['en']):u['id'] for u in F.values()}
L=json.load(open(P+'/dados/pares.json',encoding='utf-8'))
def g(o):
    a=o['arquivo'];return 0 if a.startswith('KlkStory') else 1 if 'STORY_BATTLE' in a or 'TUTORIAL' in a else 3 if a.startswith('message/') else 2
visto=set();G={0:[],1:[],2:[],3:[]};ult=None
for o in sorted(L,key=lambda o:(g(o),o['arquivo'],o['i'])):
    k=U.get((o['jp'],o['en']))
    if not k or k in visto or k not in pt: continue
    visto.add(k);n=g(o)
    if o['arquivo']!=ult: ult=o['arquivo'];G[n].append('=== '+ult.split('/')[-1])
    r=re.sub(r'^(STS_|MES_)','',o['rotulo']);G[n].append(f"{int(k[1:])} {o.get('falante','')} {r}| "+pt[k].replace('\n',' / '))
i=0
for n in G:
    b='';
    for l in G[n]+[None]:
        if l is None or len((b+l).encode())>28000:
            if b: open(f'{S}/{i:02d}_{n}.txt','w',encoding='utf-8',newline='\n').write(b);i+=1
            b=''
        if l: b+=l+'\n'
nj=lambda s:re.sub(r'[\W_]|[ぁぃぅぇぉっッー]','',s);np=lambda s:re.sub(r'\W+',' ',s.lower()).strip()
D=collections.defaultdict(list)
for u in F.values():
    if len(nj(u['jp']))>=3: D[nj(u['jp'])].append(u)
with open(S+'/repetidas.txt','w',encoding='utf-8',newline='\n') as f:
    for us in D.values():
        if len({np(pt[u['id']]) for u in us})>1:
            f.write('## '+us[0]['jp'].replace('\n',' ')+'\n')
            for u in us:f.write(f"  {int(u['id'][1:])} {u['ocorrencias'][0].split('/')[-1]}(+{len(u['ocorrencias'])-1})| "+pt[u['id']].replace('\n',' / ')+'\n')
