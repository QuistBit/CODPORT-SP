"""A72 transport preflight. Requires A68 and X72 semantic readers afterwards."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import runpy

if not __debug__:
    raise RuntimeError('Assertions required')
HERE = Path(__file__).resolve().parent
PINS = json.loads((HERE/'pins.json').read_bytes())
VM = runpy.run_path(str(HERE.parent/'audio-a64/read.py'))
# cap, packed records, words, max digits per index
SHAPE = {'A64': (32768,3,18,5), 'A54': (16384,6,9,5), 'A52': (16384,4,13,5)}
MAX = 16*1024*1024


def budget(roots=16384, children=16384, blend=64):
    size = lines = 0
    for tag,n in [('A64',roots+children),('A54',children),('A52',roots)]:
        cap,k,width,digits = SHAPE[tag]
        assert 0<=n<=cap
        blocks = (n+k-1)//k
        # prefix [Axx] R , decimal index, LF, plus ceiling for one E line
        size += 9*n*width+(9+digits)*blocks+128
        lines += blocks+1
    assert 0<=blend<=64
    size += 2*blend*(52*9+13)+256
    return dict(lines=lines+2*blend+2,bytes_upper_lf=size)


def status(settings):
    for k,v in PINS['settings'].items():
        assert settings[k]==v, k
    off = ('g_cod1QueueShadow','g_cod1QueueDirty','g_cod1QueueVerified',
           'g_cod1VmSource','g_cod1VmBreakdown','g_cod1SharedDObj','cg_cod1SharedDObjRender',
           'cg_cod1SharedDObjCompare')
    for k in off:
        assert settings.get(k,'0')=='0', k
    return [k for k in off if k not in settings]


def check(raw,historical=False):
    assert 0<len(raw)<=MAX and raw.endswith(b'\n'), 'size or cut final line'
    totals,counts,peak = Counter(),Counter(),Counter()
    source = rows = last = 0
    h = 2166136261
    sealed = False
    order = []
    for i,line in enumerate(raw.splitlines(True),1):
        m = re.search(rb'\[(A64|A54|A52|A43|A42|A40|X71|OPT_[A-Z0-9]+)\]',line)
        if not m:
            continue
        tag = m[1].decode()
        totals[tag]+=len(line)
        counts[tag]+=1
        peak[tag]=max(peak[tag],len(line))
        assert tag not in ('OPT_QUEUE54','OPT_DIRTY54','OPT_SOURCE55','OPT_BREAK55'), tag
        if tag not in (*SHAPE,'A43','A42'):
            continue
        assert m.start()==0 and line.endswith(b'\n') and len(line)<1024, (i,tag,'prefix or length')
        assert not last or i==last+1, (i,tag,'gap')
        last=i
        if not order or order[-1]!=tag:
            order.append(tag)
        if tag in SHAPE:
            _,k,w,d=SHAPE[tag]
            assert len(line)<=max(128,8+d+9*k*w+2), (i,tag,'impossible width')
        if tag=='A43':
            assert not sealed
            f=line.split()
            if f[1]==b'E':
                assert len(f)==9
                for x in map(int,f[6:8]):
                    h=((h^x)*16777619)&0xffffffff
                assert list(map(int,f[2:6]))==[1,10000000,rows,0] and int(f[8])==h
                sealed=True
            else:
                rows+=1
                assert f[1]==b'R' and int(f[2])==rows<=8192 and len(f)==38
                for x in f[3:]:
                    h=((h^int(x,16))*16777619)&0xffffffff
                source+=int(f[21],16)
    assert order==([] if historical else list(SHAPE))+['A43','A42'], order
    assert sealed and 0<source<=16384 and counts['A40']==3
    assert all(counts[k] for k in ('OPT_FRAME','OPT_ANIM','OPT_VM53'))
    assert raw.count(b'[A42] E ')==1
    for tag in ('A46','A38S','A38C','A30G','A30C','A28C','A28S','A29','A34'):
        assert ('['+tag+']').encode() in raw, tag
    extra=None
    if historical:
        assert not counts['X71']
    else:
        for tag,(cap,k,w,d) in SHAPE.items():
            trailers=re.findall(rb'^\['+tag.encode()+rb'\] E ([0-9 ]+)\r?\n',raw,re.M)
            assert len(trailers)==1, (tag,'lost or duplicate trailer')
            fields=trailers[0].split()
            assert len(fields)==6 and fields[4]==b'0', (tag,'bad state or overflow',fields)
            assert int(fields[3])<=cap, (tag,'cap')
        roots=VM['M']['prior']['decode'](raw,1,dict(hz=10000000,rows=range(rows)))
        assert len(roots)==source, 'missing early SOURCE'
        children=VM['M']['decode'](raw,1,10000000,source)
        marks=VM['decode'](raw,1,10000000,source)
        assert len(marks)==source+len(children), 'preorder length'
        assert raw.count(b'[X71] B ')==raw.count(b'[X71] E ')==1
        assert 4<=counts['X71']<=130 and counts['X71']%2==0
        extra=dict(children=len(children),preorder=len(marks))
    return dict(bytes=len(raw),lines=sum(1 for _ in raw.splitlines()),source=source,
                generations=rows,extra=extra,tag_bytes=totals,counts=counts,peak=peak,
                full_additional_lf=budget(),headroom=MAX-len(raw)-(budget()['bytes_upper_lf'] if historical else 0))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('log',type=Path)
    p.add_argument('report',type=Path)
    p.add_argument('sha256')
    a=p.parse_args()
    assert a.log.stat().st_size<=MAX
    raw=a.log.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==a.sha256
    print(json.dumps(dict(preflight=check(raw),unreported=status(json.loads(a.report.read_bytes())['settings']))))
