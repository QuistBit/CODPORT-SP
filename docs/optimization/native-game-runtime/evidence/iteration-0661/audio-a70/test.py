from pathlib import Path
import runpy
import sys

v = runpy.run_path(str(Path(__file__).with_name('voice.py')))
a,b = v['inputs'](*map(Path,sys.argv[1:]))
rows = [s for s in a if s.startswith(('[voice start]', '[E0331 ', '[sound completion]', 'z:', '[course]', '[E0337 INVENTORY]'))]
check = v['analyze']
assert check(a,b) == check(rows,b)
for k,(prefix,key,old,new) in enumerate([
    ('[E0331 ENGINE_DRAIN]', 'sequence=543 ', '', None),
    ('[E0331 CG_FINISH]', 'sequence=544 ', '', 'dup'),
    ('[E0331 ENGINE_START]', 'sequence=545 ', 'generation=1','generation=2'),
    ('[sound completion]', 'seq=546 ', 'woken=1','woken=0'),
    ('[voice start]', 'seq=553 ', 'carbine06','carbine09'),
    ('[E0337 INVENTORY]', 'seq=464 ', 'reserve=159','reserve=160'),
    ('z:', 'carbine2', '', None),
    ('[E0331 ENGINE_START]', 'sequence=560 ', '', None),
    ('SHOT ', 'seq=482 ', '', None)
],1):
    x,y = rows.copy(), b.copy()
    p = y if prefix=='SHOT ' else x
    i, = [i for i,s in enumerate(p) if s.startswith(prefix) and key in s]
    if new is None:
        p.pop(i)
    elif new=='dup':
        p.insert(i,p[i])
    else:
        p[i]=p[i].replace(old,new)
    try:
        check(x,y)
    except AssertionError:
        continue
    raise RuntimeError(k)
print('rejected',k)
