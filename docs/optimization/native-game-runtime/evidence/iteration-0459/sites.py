from pathlib import Path
import zipfile,struct,re,hashlib,json
a=Path(r'C:/Program Files (x86)/Steam/steamapps/common/Call of Duty/main/pak4.pk3')
with zipfile.ZipFile(a) as z:
 b=z.read("maps/pathfinder.bsp")
 data=z.read("maps/pathfinder.gsc")
src=data.decode('latin1').splitlines()
lumps=list(struct.iter_unpack('<II',b[8:272]))
w=Path('build/native-game-runtime/iteration-0459')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
assert b[:8]==b'IBSP;\0\0\0'
u,v=lumps[29]
e=b[v:v+u]
assert e[-1:]==b'\0' and e.count(b'{')==e.count(b'}')==4480
entities=[dict(re.findall(r'"([^"]+)"\s*"([^"]*)"',t)) for t in re.findall(r'\{([^{}]+)\}',e.decode('latin1'))]
assert len(entities)==4480 and entities[0]['classname']=='worldspawn'
def named(name):
    [(ordinal,d)]=[(i,row) for i,row in enumerate(entities) if row.get('targetname')==name]
    return ordinal,d
log=(w.parent.parent/'native-campaign-runtime/e0461-thread-entities/profile/main/console.log').read_bytes()
assert pin(log)==json.loads((w/'ENTRY.json').read_bytes())['private_artifact_hashes']['console']
assert [i for i,line in enumerate(src,1) if 'sethintstring' in line.lower()]==[1120,1223]
assert all(token in src[i-1] for i,token in [(840,'TAG_player'),(846,'animscripted'),(850,'detach player'),(857,'unlink'),
    (1117,'beacon.target'),(1120,'PATHFINDER_BEACON'),(1222,'legbag_trigger'),(1223,'PATHFINDER_LEGBAG')])
ordinal,beacon=named('beacon')
assert ordinal==1559 and beacon['classname']=='script_model'
sites=[]
for source,name,number,inline in [(1120,beacon['target'],1560,45),(1223,'legbag_trigger',467,27)]:
    ordinal,row=named(name)
    assert ordinal==number and row['classname']=='trigger_use' and int(row.get('spawnflags','0'))==0 and row['model']=='*'+str(inline)
    pattern=rf'CoD1 R87 USE admitted: entity=(\d+) class=trigger_use targetname={name} inline={inline} flags=0'
    [(line,slot)]=[(i,int(m[1])) for i,s in enumerate(log.decode('latin1').splitlines(),1) if (m:=re.search(pattern,s))]
    sites.append(dict(source=source,bsp_ordinal=number,inline=inline,live_slot=slot,console=line))
assert [s['live_slot'] for s in sites]==[287,185]
r=dict(bsp=pin(b),entities=pin(e),script=pin(data),trigger_use=sum(x.get('classname')=='trigger_use' for x in entities),
       sites=sites,scope='Authored targets and live spawn admissions. No method invocation or user interaction.')
(w/'SITES.json').write_bytes((json.dumps(r,indent=2)+'\n').encode())
print(sites)
