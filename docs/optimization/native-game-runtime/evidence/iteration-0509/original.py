"""Vary only Actor mask through original pushPlayer before native dispatch."""
from pathlib import Path
import json,sys,hashlib
ev=Path('docs/optimization/native-game-runtime/evidence')
work509=Path('build/native-game-runtime/iteration-0509')
def prior509(n,f):
    p=ev/f'iteration-{n:04d}'/f
    d=p.read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(d).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]['sha256']
    return d
def change(t,x,y):
    assert t.count(x)==1,x
    return t.replace(x,y)
source509=prior509(473,'original.py').decode().split("trial('walk'")[0]
source509=change(source509,"        calls=[]",'''        calls=[]
        api=Path(sys.argv[1]).with_name("script-api.bin").read_bytes()
        assert sha(api)==json.loads(prior509(508,"REFERENCE.json"))["api"] and int.from_bytes(api[:4],"little")==0x469a70
        old=(get(0xa6cef8),get(0xa6cf90),get(0x200e9938))
        previous=get(a+0x2d0)
        bit=int(label!="narrow" and (t!=50 or label!="toggle"))
        put(0x200e9938,0x469a70)
        put(0xa6cef8,1);put(0xa6cf90,heap+0x01400100)
        put(heap+0x01400100,bit,5);run(0x20069db0,144)
        put(0xa6cef8,old[0]);put(0xa6cf90,old[1]);put(0x200e9938,old[2])
        selected=previous&~0x02000000 if bit else previous|0x02000000
        assert get(a+0x2d0)==selected and get(ent+0x13c)==mask
''')
source509=change(source509,'        results.append(row)','''        row.update(operand=bit,prior_actor_mask=previous,selected=selected,after_mask=get(a+0x2d0),entity_mask=get(ent+0x13c))
        assert row['entity_mask']==mask
        results.append(row)''')
source509=change(source509,"            put(tr,*ans)",'''            if label=="narrow" and phase=="physics" and not row[phase]:
                assert arg(8)==0x02820011
                ans=[0,*vec(arg(3),3),0,0,bits(1.),0,0x02000000,0,145,0x01000000]
            put(tr,*ans)''')
exec(source509)
file=work509/'REFERENCE.json'
if '--append' in sys.argv:
 data=json.loads(file.read_bytes())
 assert len(data['cases'])==10 and data['game']==sha(game) and data['fixed_engine']==sha(image)
 results.extend(data['cases'])
else:
 trial('toggle',times=(0,50,100))
 trial('fall',plane=None)
 trial('direct',request=5)
 trial('slide',request=6)
 trial('low',plane=7.875,team=1)
 trial('steady',(0,0,0),times=(0,50),team=3)
 trial('force_class',request=2)
trial('narrow')
for r in results:
 assert r['prior_actor_mask'] in (0x2820011,0x820011)
 assert r['life'][25]==r['input'][25]==r['output'][25]==r['selected']==r['after_mask']
 visible=[t['mask'] for t in r['physics']]
 if r['label']=='narrow':
    assert visible[0]==0x2820011 and len(visible)>1 and set(visible[1:])=={0x820011}
 else:assert all(v==r['selected'] for v in visible)
 print(r['label'],r['time'],hex(r['selected']),len(visible))
file.write_bytes((json.dumps(dict(game=sha(game),fixed_engine=sha(image),prior_engine=sha(prior),cases=results),separators=(',',':'))+'\n').encode())
