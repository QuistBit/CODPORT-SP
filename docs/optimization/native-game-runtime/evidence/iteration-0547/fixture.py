from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0547')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
obj=w/'game-fields/obj/game'
skip={'gsc_fixture','gsc_session','g_cod1_entity_host','g_trigger','g_spawn'}
objs=sorted(p for p in obj.glob('*.obj') if p.stem not in skip)
assert len(objs)==55
put('objects.json',(json.dumps({p.name:pin(p.read_bytes()) for p in objs},indent=1)+'\n').encode())
put('objects.rsp',('\n'.join('"game-fields/obj/game/'+p.name+'"' for p in objs)+'\n').encode())
# Reuse both unchanged VM objects. Keep the actual original /sourceDependencies
# paths and compare all repository inputs against this physical candidate.
root=w.resolve()
prev=root.parent/'iteration-0546'
archive=Path('docs/optimization/native-game-runtime/evidence')/prev.name
expected=json.loads((archive/'BUILD_INPUTS.json').read_bytes())['components']
reused={}
for mode in ('plain','asan'):
    dst=root/mode
    if __name__!='verify':(dst/'deps').mkdir(parents=True,exist_ok=True)
    src=prev/mode
    inputs={}
    for unit in ('gsc_fixture','gsc_session'):
        dep='deps/'+unit+'.c.json'
        obj=unit+'.obj'
        names=(dep,obj)
        assert pin((src/obj).read_bytes())==expected[mode]['objects'][obj]
        for name in names:put(mode+'/'+name,(src/name).read_bytes())
        d=json.loads((src/dep).read_bytes())['Data']
        for k in [d['Source']]+d['Includes']:
            f=Path(k).resolve()
            if f.is_relative_to(prev):
                rel=f.relative_to(prev)
                assert rel.parts[0]=='candidate-src'
                inputs[rel.as_posix()]=pin(f.read_bytes())
                assert inputs[rel.as_posix()]==pin((root/rel).read_bytes())
            else:assert 'microsoft visual studio' in k.lower() or 'windows kits' in k.lower()
    put(mode+'/vm.log',(src/'vm.log').read_bytes())
    reused[mode]=dict(objects=[expected[mode]['objects'][k+'.obj']for k in ('gsc_fixture','gsc_session')],
        inputs=len(inputs),digest=pin(json.dumps(inputs,sort_keys=True,separators=(',',':')).encode()))
assert reused['plain']['digest']==reused['asan']['digest']
put('reused.json',(json.dumps(reused,indent=2,sort_keys=True)+'\n').encode())

import struct
doc=json.loads((w/'ORIGINAL.json').read_bytes())
assert pin((w/'ORIGINAL.json').read_bytes())['sha256']=='53b405ebeb3f070d7c402f8adedc6a47b2da5c26cfec6f9fb65e5705b432826f'
cases=['typedef struct {int map,slot,group,model,flags;unsigned wait;} Row;',
       'typedef struct {int map,group,count,windows;} Group;',
       'static const Row rows[]={']
for original in doc['rows']:
    # The GAME experiment packs its synthetic input from 64. The port
    # reserves 128 client slots. Preserve the ordinal and the relative order.
    r=dict(original,slot=128+original['slot']-64)
    cases.append('{%d,%d,%d,%d,%d,%du},'%tuple(r[k]for k in ('map','slot','group','model','flags','wait')))
cases+=['};','static const Group groups[]={']
for g in doc['groups']:
    assert g['matches']==[r['slot']for r in doc['rows']if r['map']==g['map'] and r['group']==g['group']]
    cases.append('{%d,%d,%d,%d},'%(g['map'],g['group'],len(g['matches']),g['windows']))
cases+=['};','#define NROW (sizeof(rows)/sizeof(*rows))','#define NGROUP (sizeof(groups)/sizeof(*groups))']
put('sample.h',('\n'.join(cases)+'\n').encode())
