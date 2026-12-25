import sys,json,os
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,P+'/ferramentas')
from valida import carrega
F,pt,_=carrega(False)
for a in sys.argv[1:]:
    x,_,y=a.partition('-')
    for n in range(int(x),int(y or x)+1):
        u=F.get(f'U{n:05d}')
        if u:print(n,u['ocorrencias'][0].split(':')[-1],'|',u['jp'].replace('\n','/'),'|',pt[u['id']].replace('\n',' / '))
