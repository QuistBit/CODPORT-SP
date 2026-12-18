"""Read two retained consoles using the pinned A73 audio checks. No process access."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import runpy
import sys

if not __debug__:
    raise RuntimeError('Assertions required')
HERE=Path(__file__).resolve().parent
pins=json.loads((HERE/'pins.json').read_bytes())


def load(path,key):
    b=path.read_bytes()
    assert hashlib.sha256(b).hexdigest()==pins[key], key
    return b


def check(raw,historical):
    d=previous['audit'](raw,sound,historical)
    lines=raw.decode('latin1').splitlines()
    def positions(prefix):
        return [i for i,line in enumerate(lines,1) if line.startswith(prefix)]
    def one(prefix):
        seq=positions(prefix)
        assert len(seq)==1, prefix
        return seq[0]
    def fields(i):
        return previous['fields'](lines[i-1])
    ack=d['acks']
    fail=one('[E0659 refused]')
    init=positions('[Foley private] original scripted init returned slot=178 ')
    assert [fields(i)['ordinal'] for i in init]==['914','913','912']
    assert all(fields(i)['gen']==fields(i)['admitted']=='1' for i in init)
    assert init[0]<positions('[E0606 SAMPLE]')[0]<ack[0]['line']
    stop=one('[E0607 STOP]')
    retire=one('[E0607 RETIRE]')
    assert ack[2]['line']<init[1]<stop<retire<ack[3]['line']<init[2]<fail
    assert fields(stop)['time']==fields(retire)['time']==str(ack[3]['cg'])
    assert fields(retire)['state']=='1'
    counts=Counter()
    for i in positions('[A06 CG] REFRESH '):
        f=fields(i)
        counts[f['s']]+=1
        assert f['j']==f['total']=='1'
    for a,b in zip(ack,ack[1:]):
        assert counts[str(a['sequence'])]==b['frame']-a['frame']-1
    assert sum(counts.values())==d['refresh']
    last=positions('[E0595 SCENE]')[-1]
    assert init[-1]<last<fail
    assert int(fields(last)['snap'])<int(d['refusal']['t'])
    assert not positions('[A06 G]') and not positions('[GSC R77] frame failed:')
    shutdown=one('----- Server Shutdown -----')
    assert all(i<shutdown for i in positions('[A06 CG]'))
    if not historical:
        cut0,cut1=d['cuts']
        events=positions('[M67] i=')
        assert 0<len(events)<=128 and events==list(range(cut0-len(events),cut0))
        assert [int(fields(i)['i']) for i in events]==list(range(1,len(events)+1))
        assert {(fields(i)['t'],fields(i)['f']) for i in events}=={('1100','18')}
        assert one('[M66] ')<one('[M65] ')<events[0]<cut0<cut1<one('[E0337 UI] stock pregame click ')
        assert all(fields(i)['player']=='2' and fields(i)['epoch']=='1' for i in d['cuts'])
        d['events']=len(events)
    pcm=positions('[E0331 PCM] played=')
    return dict(**d, by_sequence=counts, init_lines=init, refusal_line=fail,
                last_snapshot=int(fields(last)['snap']), stop_line=stop, retire_line=retire,
                pcm_pre=sum(i<shutdown for i in pcm), pcm_post=sum(i>shutdown for i in pcm))


def corruptions(raw):
    a=raw.splitlines(True)
    def first(prefix):
        return next(i for i,s in enumerate(a) if s.startswith(prefix))
    def edit(prefix,old,new):
        i=first(prefix)
        assert a[i].count(old)==1
        return b''.join(a[:i]+[a[i].replace(old,new)]+a[i+1:])
    yield edit(b'[A06 CG] ACK ',b' c=1',b' c=0')
    yield edit(b'[A06 CG] REFRESH ',b' lost=0',b' lost=1')
    yield edit(b'[A06 CG] REFRESH ',b' g=1',b' g=2')
    yield edit(b'[E0607 RETIRE] ',b' active=0',b' active=1')
    yield edit(b'[A06 CG] STOP ',b' y=7',b' y=6')
    yield edit(b'[M67] end=1 ',b' h=1200',b' h=1250')
    yield edit(b'[M67] i=2 ',b' t=1100',b' t=1150')
    yield edit(b'[E0659 refused] ',b' due=1150',b' due=1200')
    i=first(b'[A06 CG] REFRESH ')
    yield b''.join(a[:i]+a[i+1:])
    yield b''.join(a[:i]+[a[i]]+a[i:])
    i=first(b'[Foley private] original scripted init returned slot=178 gen=1 ordinal=912 ')
    j=first(b'[E0607 STOP]')
    yield b''.join(a[:j]+[a[i]]+a[j:i]+a[i+1:])
    yield b''.join(a[:first(b'[E0659 refused]')])


if __name__=='__main__':
    build=Path(sys.argv[1])
    reader=HERE.parent/'audio-a73/path.py'
    old=build/'native-game-runtime/iteration-0657/sound.py'
    load(reader,'reader')
    load(old,'sound')
    previous=runpy.run_path(str(reader))
    sound=runpy.run_path(str(old))['verify']
    logs=build/'native-campaign-runtime'
    baseline=check(load(logs/'e0659-init-binding/profile/main/console.log','previous'),True)
    raw=load(logs/'e0664-first-contact/profile/main/console.log','new')
    observed=check(raw,False)
    assert observed['refusal']==baseline['refusal']
    for n,b in enumerate(corruptions(raw),1):
        try:
            check(b,False)
        except AssertionError:
            continue
        raise RuntimeError(n)
    print(json.dumps(dict(baseline=baseline,observed=observed,rejected=n)))
