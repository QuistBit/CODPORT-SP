from pathlib import Path
import struct,json
w=Path('build/native-game-runtime/iteration-0451')
def f(x):return struct.unpack('<f',struct.pack('<f',float(x)))[0]
rows=json.loads((w/'original.json').read_bytes())
lines=iter((w/'plain.txt').read_text().splitlines())
for client in range(2):
    live=dead=corrections=0
    for index,row in enumerate(rows):
        opts=row['inputs']
        prior=1050+max(0,opts.get('span',50)-(50 if opts.get('flags',0)&0x10000 else 1000))
        probes=0
        for item in row['slices']:
            line=next(lines)
            while line.startswith('P '):
                assert int(line.split()[-1])==0x810011
                probes+=1
                line=next(lines)
            assert line.startswith('R ')
            values=line.split()[1:]
            expected=[index,item['time'],item['time']-prior,item['seconds'],item['flags'],item['timer'],*item['axes'],item['buttons'],*item['eye'],item['top'],item['events'],item['event'],item['lean'],*item['view']]
            assert len(values)==len(expected)
            for k,(v,x) in enumerate(zip(values,expected)):
                assert (f(v) if type(x)==float else int(v))==x,(client,row['name'],prior,k,v,x)
            assert item['ground']==2047
            prior=item['time']
            if opts.get('mode',1)==1:live+=1
            else:dead+=1
        assert probes==row['probes']
        final=next(lines).split()
        assert final==list(map(str,['F',index,len(row['slices']),probes,row['final']['time']])),final
        if row['slices']:corrections+=row['slices'][-1]['events']
    assert next(lines)==f'PASS {client}'
    assert (live,dead,corrections)==(62,26,2)
    print('client',client,'live',live,'dead',dead,'corrections',corrections)
ev=Path('docs/optimization/native-game-runtime/evidence')
replays=json.loads((ev/'iteration-0448/coupled.json').read_bytes())['rows']
def exact(tag,expected):
    t,*values=next(lines).split()
    assert t==tag and list(map(f,values))==expected,(t,values,tag,expected)
angles=steps=samples=0
for row in replays:
    pos=0
    pre=2 if row['fixed'] else 0
    entries=[entry for entry in row['entries'] if entry[0] in ('0x30006710','0x300079b9')]
    outcomes=entries[1:pre+1]+entries[pre+1::2]
    assert len(outcomes)==len(row['intervals'])
    for k,(time,out) in enumerate(zip(row['intervals'],outcomes)):
        while pos<out[-1]:
            a,b=row['samples'][pos]
            exact('P',a+b+[0x810011])
            pos+=1
        exact('A' if k<pre else 'M',[time,out[2],out[3],pos])
    assert pos==len(row['samples'])
    result=row['result']
    exact('Q',[result['steps'],result['time'],*result['before_view'],result['lean']])
    angles+=pre;steps+=result['steps'];samples+=pos
print('prediction',len(replays),'pre',angles,'steps',steps,'support',samples)
assert next(lines,None)==None
