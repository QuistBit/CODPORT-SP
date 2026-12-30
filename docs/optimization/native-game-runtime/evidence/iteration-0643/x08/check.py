"""X08. Read one immutable baseline or compare normalized observations."""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys


def baseline(candidate, log):
    pins=json.loads(Path(__file__).with_name('inputs.json').read_bytes())
    raw={}
    for key,pin in pins.items():
        data=(log.read_bytes() if key=='console.log' else
              subprocess.check_output(['git','show',key]) if ':' in key else
              (candidate/'src/game'/key).read_bytes())
        assert hashlib.sha256(data).hexdigest()==pin,key
        raw[key.split('/')[-1]]=data
    trace=raw['console.log'].splitlines()
    def row(line,**expected):
        text=trace[line-1].decode('ascii')
        assert '[E0644 CTRL]' in text
        d=dict(re.findall(r'(\w+)=(-?\d+)',text))
        for k,v in dict(slot=178,birth=1,serial=1,source=4,selection=3,force=0,**expected).items():
            assert int(d[k])==v,(line,k)
    row(2469,clock=471,after=1,main=1,task=706,receipt=35,changed=0,record=1,clip=0)
    row(2471,clock=472,after=1,main=1,task=706,receipt=35,changed=0,record=0,current=4,resumed=1)
    row(2475,clock=473,after=0,ready=-1,record=0,current=4,resumed=1)
    contract=json.loads(raw['NATIVE_POSTINIT_CONTRACT.json'])
    assert contract['original_execution'] is False
    edges={e['instruction']:e for e in contract['edges']}
    assert edges['0x2005718d']['target']=='0x20057080'
    assert [edges[k]['index'] for k in ('0x2005708c','0x200570ad','0x200570bd','0x200571d9')]==[39,88,83,43]
    assert raw['plain.txt']==raw['asan.txt']
    total=0
    for part in raw['plain.txt'].decode().split('repeat input ')[1:]:
        repl=re.search(r'^replace clip=.* changed=1 selection=2 task=(\d+) receipt=2 .* now=(\d+) ',part,re.M)
        if not repl:
            continue
        prev=re.search(r'^next clip=.* changed=0 selection=1 task=(\d+) receipt=1 ',part,re.M)
        assert prev and prev[1]!=repl[1]
        assert re.search(fr'^next clip=.* start=0 step=0 .* changed=0 selection=2 task={repl[1]} receipt=2 .* now={int(repl[2])+50} ',part,re.M)
        total+=1
    assert total==64,total
    print('PASS baseline:',len(pins),'inputs, E0644 boundary 472/473, static call edges,',total,'scripted replacements')


def signature(case):
    """Common projection for active VM, retained scripted source, zero record."""
    key=case['owner']
    old=case['old']
    assert len(key)==5 and all(type(n)==int and n>=0 for n in key)
    assert len(old)==3 and all(type(n)==int and n>0 for n in old)
    assert case['old_source']==4 and case['record']==0 and case['force'] in (0,1)
    assert case['request'] in (1,2,4) and case['status'] in ('wait_kill','dead','dead_endon')
    changed=case['request']!=4 or case['force']==1
    rows=case['events']
    assert all(r['owner']==key for r in rows)
    names=[r['op'] for r in rows]
    if not changed:
        assert names==['keep'] and rows[0]['main']==old
        return ('keep',)
    assert names==['notify','unref','clear','enter','store','step','publish'],names
    notify,release,clear,enter,store,step,publish=rows
    assert notify['main']==release['main']==clear['main']==old
    assert notify['event']=='killanimscript' and notify['argc']==0
    assert release['before']==1 and release['after']==0
    assert enter['source']==case['request'] and publish['source']==case['request']
    new=store['main']
    assert len(new)==3 and all(type(n)==int and n>0 for n in new)
    assert old[0]!=new[0] and old[1]!=new[1] and new[2]==old[2]+1
    assert step['main']==publish['main']==new
    assert notify['old_after']==('ready' if case['status']=='wait_kill' else 'dead')
    return tuple(names)+(notify['old_after'],)


def compare(a,b):
    # Serial numbers differ across processes. Pair only separately sealed contexts.
    for k in ('pair','old_source','status','request','force','record'):
        assert a[k]==b[k],k
    assert a['pair'] and a['side']=='reference' and b['side']=='candidate'
    assert signature(a)==signature(b)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    if sys.argv[1]=='compare':
        refs,port=(json.loads(Path(p).read_bytes()) for p in sys.argv[2:])
        compare(refs,port)
        print('MATCH',signature(port))
    else:
        baseline(*map(Path,sys.argv[1:]))
