"""Recheck both toggles, same vs changed endpoint, and the 200 ms classifier branch."""
import initialized
from pathlib import Path
import hashlib
assert hashlib.sha256(Path(initialized.__file__).read_bytes().replace(b'\r\n',b'\n')).hexdigest()=='827a2718e17aa94c092fa3f16347375e3386ed2ff3e9a2ffc9f8e43bb08d3547'
s=initialized.s
def patch(a,b):
    global s
    assert s.count(a)==1
    s=s.replace(a,b)
patch("initialize=True,support=True,trim=False","initialize=True,support=True,trim=False,retained=False,tail_zero=False")
patch("        m.hook_add(unicorn.UC_HOOK_MEM_WRITE","""        # Deliberately set previous path fields only after the actual constructor.
        assert initialize
        if retained:f(actor+0x700,*turn2)
        put(actor+0x748,until)
        if tail_zero:half(actor+0x6fe,0)
        m.hook_add(unicorn.UC_HOOK_MEM_WRITE""")
patch("stores=stores,trim=trim,trace=trace","stores=stores,trim=trim,retained=retained,tail_zero=tail_zero,trace=trace")
exec(compile(s,'source.py','exec'))
results=[]
def add(key,**args):
    t=trial(key,**args)
    selectors=hits(t,'selector')[1:]
    print(key,len(hits(t,'nearest')),[r['result'] for r in hits(t,'classified')],
        [(hex(r['request']),r['requested'],r['expiry'])for r in selectors],flush=True)
    results.append(t)
for kind in ('direct','bend'):
    for flag in (0,1):
        for limit in (0.,2048.):
            start='%s-%d-%d'%(kind,flag,int(limit))
            for retained,until in [(False,24949),(True,0),(True,24949),(True,24950)]:
                add(start+'-%d-%d'%(retained,until),graph=kind,flag=flag,threshold=limit,retained=retained,until=until)
    for n,(trim,tail) in enumerate([(True,False),(False,True),(True,True)]):
        add('defect-%s-%d'%(kind,n),graph=kind,trim=trim,tail_zero=tail)
for flag in (0,1):
    for kind in ('empty','blocked'):
        add('unrouted-%s-%d'%(kind,flag),graph=kind,flag=flag)
    for key,kw in [('miss',dict(lookup='none')),('target',dict(lookup='start')),
                   ('late',dict(delay=True)),('held-dead',dict(alive=0)),('held-off',dict(active=0)),
                   ('reverse',dict(goals=(2,1),lookup='none')),('repeat',dict(goals=(1,2,2)))]:
        add(key+'-%d'%flag,flag=flag,**kw)
save(w/'EDGES.json',dict(game=h(raw),input=h(prior('ENTRY.json')),cases=results))
