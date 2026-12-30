"""Synthetic framing tests and a post-capture clock/transport preflight."""
from pathlib import Path
import hashlib
import json
import runpy
import sys
import re
from fractions import Fraction

if not __debug__:
    raise RuntimeError('Assertions required')
HERE=Path(__file__).resolve().parent
load=lambda path:json.loads(path.read_bytes())
A72=runpy.run_path(str(HERE.parent/'audio-a72/volume.py'))
A76=runpy.run_path(str(HERE.parent/'audio-a76/windows.py'))


def digest(words):
    h=2166136261
    for w in words:
        h=((h^w)*16777619)&0xffffffff
    return h


def validate(raw,hz,cg_hz,groups):
    summary=A72['check'](raw)
    assert hz==cg_hz==10000000, 'outside E0660 clock profile'
    elapsed=A76['decode'](raw,hz,1,groups)
    x=[(i,b) for i,b in enumerate(raw.splitlines(True)) if b'[X71' in b]
    assert x and x[0][1].rstrip()==b'[X71] B 0 1' and len(x)==summary['counts']['X71']
    words=[]
    for i,(line,b) in enumerate(x[1:-1]):
        assert line==x[0][0]+1+i and len(b)<484
        prefix=f'[X71] R {1+i//2} {i%2} '.encode()
        assert b.startswith(prefix) and b.endswith(b'\n')
        fields=b[len(prefix):].rstrip().split(b' ')
        assert len(fields)==52 and all(re.fullmatch(rb'[a-f0-9]{1,8}',k) for k in fields)
        words.extend(int(k,16) for k in fields)
    assert x[-1][0]==x[0][0]+len(x)-1
    assert x[-1][1].rstrip()==f'[X71] E 0 1 {len(words)//104} 0 {digest(words)}'.encode()
    return dict(raw_bytes=len(raw),headroom=summary['headroom'],host_ticks=len(elapsed),
                roots=summary['source'],children=summary['extra']['children'],x71_count=len(words)//104)


def actual(arm,console):
    assert console.stat().st_size<=A72['MAX']
    raw=console.read_bytes()
    d,h,c,r=[load(arm/n) for n in ('full46.json','full38.json','COST.json','INTERVAL.json')]
    assert hashlib.sha256(raw).hexdigest()==r['sha256']==c['interval']==d['interval']==h['interval_sha256']
    assert d['A40']['complete_emission'] and d['valid_input'] and h['accepted']
    for k,t in [('game','timing_G'),('cgame','timing_C')]:
        m=h['measurements'][k]
        assert m['hz']==h[t]['hz'] and m['epoch']==d['epoch']==[0,1] and not m['outside']
    hz=d['hz']
    assert hz==h['timing_G']['hz']==c['hz']==d['A43']['hz']==d['A42']['hz']
    return validate(raw,hz,h['timing_C']['hz'],d['records']['game'])


def packet(tag,items,pack,parent):
    lines=[]
    for i in range(0,len(items),pack):
        fields=''.join(f' {x:x}' for row in items[i:i+pack] for x in row)
        lines.append(f'[{tag}] R {i+1}'+fields)
    h=digest(x for row in items for x in row)
    lines.append(f'[{tag}] E 1 10000000 {parent}{len(items)} 0 {h}')
    return lines


def test():
    # Transport stress only. Task semantics and pose fields are deliberately synthetic.
    peak=0xffffffff
    log=packet('A76',[(0x10000000+i,peak) for i in range(25)],24,'')
    log+=packet('A64',[[peak]*18]*12,3,'6 ')
    log+=packet('A54',[[peak]*9]*6,6,'6 ')
    log+=packet('A52',[[peak]*13]*6,4,'1 ')
    row=[0]*35
    row[18]=6
    log+=['[A43] R 1'+''.join(f' {x:x}' for x in row),f'[A43] E 1 10000000 1 0 0 0 {digest(row+[0,0])}']
    log+=['[A42] R 1','[A42] E 1']+['[A40] E']*3
    log+=['['+k+'] B' for k in ('OPT_ANIM','OPT_FRAME','OPT_VM53','A46','A38S','A38C','A30G','A30C','A28C','A28S','A29','A34')]
    log+=['[X71] B 0 1']+[f'[X71] R {i//2+1} {i%2}'+' ffffffff'*52 for i in range(128)]
    log+=[f'[X71] E 0 1 64 0 {digest([peak]*(128*52))}']
    raw=('\n'.join(log)+'\n').encode()
    groups=[dict(calls=25,first=0x10000000,last=0x10000018,ticks=25,
                 max_call_ticks=peak,max_tick_ticks=peak,sum_ticks=25*peak)]
    def check(b,h=10000000):
        return validate(b,10000000,h,groups)
    assert check(raw)['x71_count']==64 and check(raw.replace(b'\n',b'\r\n'))['roots']==6
    cases=[(raw,9999999),(raw[raw.index(b'[A64]'):],),(raw.replace(b'[A64] R 1 ',b'x\n[A64] R 1 '),),
           (raw.replace(b'[A54] E 1 10000000 ',b'[A54] E 1 9000000 '),),
           (raw.replace(b'[A76] R 25 ',b'[A76] R 24 '),),(raw.replace(b'[X71] R 64 0',b'[X71] R 64 1'),),
           (raw.replace(b'[X71] E 0 1 64 0',b'[X71] E 0 1 64 1'),),(raw[:raw.index(b'[X71] E')],)]
    for case in cases:
        try:
            check(*case)
        except AssertionError:
            continue
        raise RuntimeError('corruption accepted')
    assert Fraction(3000,3000000)==Fraction(10000,10000000)
    return dict(negative=len(cases),synthetic='transport only',lf_and_crlf=True)


if __name__=='__main__':
    print(json.dumps(test() if len(sys.argv)==1 else actual(*map(Path,sys.argv[1:]))))
