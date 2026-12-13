from pathlib import Path
import json
w=Path('build/native-game-runtime/iteration-0447')
a=json.loads((w/'original.json').read_bytes())
assert len(a)==100
for name in ['plain','asan']:
    raw=(w/('test-'+name+'.txt')).read_text().splitlines()
    assert len(raw)==101 and raw[-1]=='events 156 157 158 writes 1 lookups 1'
    for row,text in zip(a,raw):
        *head,events,probes,top=row
        assert all(m==0x2000011 for h,m in probes)
        expected=head+[len(events)]+(events+[0,0])[:2]+([h for h,m in probes]+[0,0])[:2]+[top]
        result=list(map(int,text.split()))
        assert expected==result,(expected,result)
print('cases',len(a),'probes',sum(len(r[-2]) for r in a),'events',sum(len(r[-3]) for r in a),'double',sum(len(r[-3])==2 for r in a),'held',sum(r[3] for r in a),'suppressed',sum(len(r[8])-len(s[8]) for r,s in zip(sorted(a,key=lambda r:r[3])[:50],sorted(a,key=lambda r:r[3])[50:])))
