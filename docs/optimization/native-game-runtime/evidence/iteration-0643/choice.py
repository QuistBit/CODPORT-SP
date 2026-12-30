"""Follow the path-dependent classifier, then stop at the step of a controlled MAIN."""
import graph
from pathlib import Path
import hashlib
assert hashlib.sha256(Path(graph.__file__).read_bytes().replace(b'\r\n',b'\n')).hexdigest()=='cf84f5d72820a7466b7b31998cff1c70a5b57aad42f0b7b15f60b7226c640e0e'
s=graph.s
def patch(a,b):
    global s
    assert s.count(a)==1
    s=s.replace(a,b)
patch('put(oldsource,0x197);put(idle,0x198)','put(oldsource,0x197);put(idle,0x198);put(idle+16,0x199);put(idle-16,0x19a)')
patch('assert arg(1)==slot and arg(2)==0 and arg(3)==0x198 and arg(4)==0',"""row['token']=arg(3)
            assert arg(1)==slot and arg(2)==0 and arg(4)==0
            assert arg(3)=={idle:0x198,idle+16:0x199,idle-16:0x19a}[get(actor+0x240)]""")
patch("0x200548c7:'classified',","0x200548c7:'classified',0x20057340:'lower',0x20057400:'upper',")
patch("elif op=='classified':row.update(result=reg(AX))","""elif op=='classified':row.update(result=reg(AX),until=get(actor+0x748))
        elif op in ('lower','upper'):row.update(until=get(actor+0x748))""")
exec(compile(s,'source.py','exec'))
results=[]
for flag in (0,1):
    for graph_name in ('direct','bend'):
        for threshold in (0.,2048.):
            for until in (0,24949,24950):
                key='%s-%d-%d-%d'%(graph_name,flag,int(threshold),until)
                t=trial(key,flag=flag,graph=graph_name,threshold=threshold,until=until)
                print(key,phases(t)[-1],len(hits(t,'trace')),[(r['result'],r['until'])for r in hits(t,'classified')],
                    [(hex(r['request']),r['requested'])for r in hits(t,'selector')[1:]],flush=True)
                results.append(t)
save(w/'CHOICE.json',dict(game=h(raw),input=h(prior('ENTRY.json')),cases=results))
