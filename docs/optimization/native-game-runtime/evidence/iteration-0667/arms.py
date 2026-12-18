"""Verify the supply change and physical weapon independently. Keep the M83 evidence requirements."""
from pathlib import Path
import runpy,re,json
base=Path(__file__).parent
def verifier(name,before,after):
    b=(base/name).read_text('utf-8')
    assert b.count(before)==1
    code=compile(b.replace(before,after),name,'exec')
    m=dict(__name__='ordinary_receipt',__file__=str(base/name))
    exec(code,m)
    return m
old="""        check(a['hint'] in [(26,prompt),(27,prompt)] and b['select']==b['cmd']==target,'pickup hint or selection')"""
split="""        check(a['hint'] in [(26,prompt),(27,prompt)],'pickup hint')
        if b['select']!=target or b['cmd']!=target:
            check(k==6 and a['slots']=='36,0' and a['w']==a['cmd']==a['select']==36,'retained M1')
            check(b['cmd']==b['select']==b['predict']==b['w']==36,'early weapon mismatch')
            first=next(i for i in window(k) if frames[i]['button']=='X')
            select=single([q for q,btn in requests.items() if b['q']<q<frames[first]['q'] and btn=='H'],'secondary')
            check(all(f['slots']==slots and (not f['button'] or f['button'] in 'ULRDFBASlrudM') for f in frames[j+1:first]),'unexpected use')
            confirmed=[f for f in frames[j+1:first] if f['q']>select and f['w']==target and f['state']==0 and f['clip']>0 and
                       f['select']==f['cmd']==f['predict']==target]
            check(confirmed,'no physical selected secondary')
            check(confirmed[0]['t']>b['t'],'late selection has no later observation')"""
suffix=verifier('motion-m83/audit.py',old,split)['analyse']
# Original M92 handles only sample. Treat a full coherent release group as a last observation too.
m92=(base/'motion-m92/boundary.py').read_text('utf-8')
start=m92.index("        if line.startswith('[E0335 PLAYER] sample'):")
end=m92.index('            objectives = []',start)
modified=m92[start:end].replace("line.startswith('[E0335 PLAYER] sample')","line.startswith(('[E0335 PLAYER] sample','[E0335 PLAYER] release'))").replace('PLAYER\\] sample seq=','PLAYER\\] (?:sample|release) seq=')
assert '(?:sample|release)' in modified
handover=verifier('motion-m92/boundary.py',m92[start:end],modified)['progress']

# Keep suffix unchanged and report its strict refusal. This distinct observation
# covers two blasts before the ninth snapshot. No inferred third activation.
def observed_two():
    rule="""    check(sorted(h[1] for h in hits)==[184,185,186] and hits[0][0]>shots[9][0][0],'target coverage')"""
    exact="""    check(hits==[[1153,184,1,1],[1212,185,1,0]] and hits[0][0]>shots[9][0][0],'ninth snapshot')
    check(at(9)['q']==1212 and at(9)['w']==14 and at(9)['clip']==1,'grenade snapshot')"""
    p=base/'motion-m83/audit.py'
    s=p.read_text('utf-8')
    assert s.count(old)==s.count(rule)==1
    d=dict(__name__='observation',__file__=str(p))
    exec(compile(s.replace(old,split).replace(rule,exact),p.name,'exec'),d)
    return d['analyse']
