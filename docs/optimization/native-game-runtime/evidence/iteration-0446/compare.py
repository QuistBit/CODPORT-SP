from pathlib import Path
import json
w=Path(__file__).resolve().parent
def read(n):return json.loads((w/n).read_bytes())
d=Path('docs/optimization/native-game-runtime/evidence/iteration-0444')
inputs=read('input.json')
held=read('held.json')
ordinary=read('ordinary.json')
old=json.loads((d/'original.json').read_bytes())
assert old['game']==held['game'] and old['cgame']==held['cgame']==inputs['cgame']
assert inputs['engine']==json.loads((d/'engine.json').read_bytes())['engine']
lines=iter((w/'test-plain.txt').read_text(encoding="utf-8-sig").splitlines())
for action,permanent,temp,bits,jump in inputs['rows']:
    tag,what,*fields=next(lines).split()
    assert tag=='A' and str(action)==what
    assert (bits&512)==temp*512
    assert list(map(int,fields))==[permanent,temp,bits&0xc000,jump],(action,fields,permanent,temp,bits,jump)
for row in ordinary:
    tag,*fields=next(lines).split()
    assert tag=='O' and list(map(int,fields))==row,(fields,row)
for row in held['rows']:
    tag,*fields=next(lines).split()
    assert row[6]&512
    copy=row[:];copy[6]&=0xc000
    assert tag=='B' and list(map(int,fields))==copy,(fields,copy)
for mode in (0,1):
    for hold in (0,1):
        assert next(lines)==f'L {mode} {hold} {2*hold} {1-hold}'
assert next(lines)=='events 156 157 158 lookups 14 writes 8'
assert next(lines,None) is None
counts=[len(inputs['rows']),len(ordinary),sum(r[5] for r in ordinary),len(held['rows']),sum(r[7] for r in held['rows'])]
assert counts==[38,126,54,24,8]
print('PASS',counts)

baseline=(w/'prior.txt').read_text(encoding="utf-8-sig").splitlines()
assert len(baseline)==15
assert baseline[5:8]==['goprone 2 1 0','toggleprone 0 1 0','+prone 0 1 0']
assert baseline[10]=='-movedown 0 0 0' and baseline[12]=='+moveup 0 0 1'
assert baseline[-1]=='goprone 1 1 0'
assert inputs['rows'][7]==['+prone',1,1,16896,0] and inputs['rows'][14]==['+moveup',1,0,32768,0]
