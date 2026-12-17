"""Replay both differential suites through the Windows build's compile views."""
from verify import Scene,probe,cases,embedded,maps,pack,w,sha
from pathlib import Path
import json,runpy
d=Path('docs/optimization/native-game-runtime/evidence/iteration-0622')
report=json.loads((w/'SERVER.json').read_bytes())
assert sha((w/'SERVER.json').read_bytes())=='0808691e3fc611c6c32fa17462b3eceb3620efe0e620701f471de646ae20d4b5'
src=runpy.run_path(str(d/'verify.py'))
for k in maps:
    expected=report['server'][k]
    raw=probe('native',k,'geometry')
    assert sha(raw)==expected['geometry']
    scene=Scene(raw)
    trials=cases() if k=='fixture' else embedded(scene)
    data=b''.join(t[1] for t in trials)
    assert sha(data)==expected['input']
    assert sha(probe('native',k,'point',data))==expected['original']
    old=report['world'][k]
    if k=='fixture':inputs,reg=src['fixtures'](),[]
    else:inputs,reg=src['authored'](scene)
    query=b''.join(x+pack('<4ifi',536,0,2047,2047,0,0)for label,x,v in inputs)
    result=probe('native',k,'point',query)
    assert len(result)==72*len(inputs)
    assert all(result[i+4:i+72]==bytes(68) for i in range(0,len(result),72))
    assert sha(b''.join(result[i:i+4] for i in range(0,len(result),72)))==old['results']
    if reg:assert sha(probe('native',k,'regression',b''.join(reg)))==old['regression']['output']
    print('PASS',k,len(trials),len(inputs),len(reg),flush=True)
