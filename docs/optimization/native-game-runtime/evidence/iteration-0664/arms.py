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
