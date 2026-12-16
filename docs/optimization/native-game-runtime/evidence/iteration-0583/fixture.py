from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0583')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
obj=w/'game-fields/obj/game'
skip={'gsc_fixture','gsc_session','g_cod1_entity_host'}
objs=sorted(p for p in obj.glob('*.obj') if p.stem not in skip)
assert len(objs)==57
put('objects.json',(json.dumps({p.name:pin(p.read_bytes()) for p in objs},indent=1)+'\n').encode())
put('objects.rsp',('\n'.join('"game-fields/obj/game/'+p.name+'"' for p in objs)+'\n').encode())

d=Path("docs/optimization/native-game-runtime/evidence")
parent=d/'iteration-0512'
payload=(parent/'BUILD_INPUTS.json').read_bytes().replace(b'\r\n',b'\n')
assert pin(payload)==json.loads((parent/'MANIFEST.json').read_bytes())['files']['BUILD_INPUTS.json']
old=json.loads(payload)['generated']
def previous(k):
    body=(w.parent/'iteration-0512'/k).read_bytes()
    assert pin(body)==old[k],k
    return body
for k in ('admit.inc','support.inc','select.inc','filesystem.inc'):
    data=previous(k)
    if k=='support.inc':
        assert data.count(b'"actor"')==2
        data=data.replace(b'"actor"',b'"prop"')
        key=b' controls.setorigin=record;'
        assert data.count(key)==1
        data=data.replace(key,b' extern const GscEntityHost *G_Cod1EntityHost(void); extern const GscEntityCollectionHost *G_Cod1EntityCollectionHost(void); extern const GscEntityControlHost *G_Cod1EntityControlHost(void); controls=*G_Cod1EntityControlHost();entities=*G_Cod1EntityHost();')
        key=b'    NULL,NULL,NULL,NULL,NULL,NULL,&console'
        assert data.count(key)==1
        data=data.replace(key,b'    G_Cod1EntityCollectionHost(),NULL,NULL,NULL,NULL,NULL,&console')
    if k=='admit.inc':
        key=b'(GscEntityFieldHost){NULL,ActorScriptClassify,ActorTrainingRead,ActorScriptFieldWrite}'
        assert data.count(key)==1
        data=data.replace(key,b'*G_Cod1ActorTrainingFieldHost()')
    if k=='filesystem.inc':
        key=b'assert(f==C1CP47_F_RIGS);'
        assert data.count(key)==1
        data=data.replace(key,b'if(f==C1CP47_F_MODE)return queryMode();if(f==C1CP47_F_ENABLE)return 1;assert(f==C1CP47_F_RIGS);')
        key=b'    }else if(op!=G_PRINT)'
        assert data.count(key)==1
        data=data.replace(key,b"""    }else if(op==G_CVAR_VARIABLE_INTEGER_VALUE){
        assert(!strcmp(va_arg(ap,const char*),"savegame_loading"));result=queryCallback();
"""+key)
    put(k,data)
assert all(pin((w.parent/'iteration-0418'/n).read_bytes())['bytes'] for n in ('human.atr','other.atr','scripted.txt'))
source=w/'candidate-src/src/game/gsc_host'
def part(name,start,end):
    return ''.join((source/name).read_text('utf-8-sig').splitlines(True)[start-1:end])
def block(first,last):
    return part('g_cod1_gsc_test.c',first,last)
bridge='\n'.join([part('g_cod1_early_program_handoff.inc',106,109),block(2621,2647),block(1475,1499),block(1506,1536)])
assert 'G_Cod1GscPreparedActorLeaves(' in bridge and 'G_Cod1MapReceiverView(' in bridge
assert 'G_Cod1MapTagView(' in bridge and 'R232MapTagOwner' not in bridge
assert 'G_Cod1MapPrefixView(' in bridge
put('bridge.inc',bridge.encode())

# Recreate only the synthetic cells and result counts of the original witness.
from random import Random
pattern=(w/'original.py').read_text('utf-8-sig')
from collections import Counter
scope={'Random':Random,'Counter':Counter}
exec(pattern[pattern.index('rng=Random('):pattern.index('tokens={')],scope)
cases=scope['patterns']
assert len(cases)==42
tokens=['','A','a','B']
lines=['static const struct { unsigned count; unsigned char live[20],name[20]; } witness[]={']
for pairs in cases:
    lines.append('    {%d,{%s},{%s}},'%(len(pairs),','.join(str(p[0]) for p in pairs) or '0',','.join(str(tokens.index(p[1])) for p in pairs) or '0'))
lines.append('};')
put('witness.inc',('\n'.join(lines)+'\n').encode())
