from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0602')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
obj=w/'game-fields/obj/game'
skip={'g_spawn','gsc_fixture','gsc_session','g_cod1_entity_host'}
objs=sorted(p for p in obj.glob('*.obj') if p.stem not in skip)
assert len(objs)==56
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
    if k=='filesystem.inc':
        key=b'    }else if(op!=G_PRINT)'
        assert data.count(key)==1
        data=b'extern int variant; static int cleanup;\n'+data.replace(key,b"""    }else if(op==G_COD1_DOBJ_FREE){
        const cod1DObjFree_t*q=va_arg(ap,const cod1DObjFree_t*);
        assert(variant==29&&!cleanup&&q&&q->version==COD1_DOBJ_VERSION&&q->bytes==sizeof(*q));
        assert(q->key.slot==144&&q->key.epoch==77&&q->key.lease==45&&q->key.generation==3);
        cleanup=1;result=COD1_DOBJ_OK;
    }else if(op==G_COD1_SPATIAL_ACTOR_UNLINK){
        const cod1SpatialActorUnlink_t*q=va_arg(ap,const cod1SpatialActorUnlink_t*);
        assert(variant==29&&cleanup==1&&q&&q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q));
        assert(q->key.slot==144&&q->key.epoch==77&&q->key.lease==45&&q->key.generation==3);
        g_entities[144].r.linked=qfalse;cleanup=2;result=COD1_SPATIAL_OK;
"""+key)
    put(k,data)
assert all(pin((w.parent/'iteration-0418'/n).read_bytes())['bytes'] for n in ('human.atr','other.atr','scripted.txt'))
source=w/'candidate-src/src/game/gsc_host'
def part(name,start,end):
    return ''.join((source/name).read_text('utf-8-sig').splitlines(True)[start-1:end])
def block(first,last):
    return part('g_cod1_gsc_test.c',first,last)
bridge='\n'.join([part('g_cod1_early_program_handoff.inc',106,109),block(2621,2647),block(1475,1499),block(1506,1515)])
assert 'G_Cod1GscPreparedActorLeaves(' in bridge and 'G_Cod1MapReceiverView(' in bridge
put('bridge.inc',bridge.encode())
prior=d/'iteration-0570'
manifest=json.loads((prior/'MANIFEST.json').read_bytes())['files']
def old(k):
    body=(prior/k).read_bytes().replace(b'\r\n',b'\n')
    assert pin(body)==manifest[k],k
    return body
assert pin(bridge.encode())==json.loads(old('BUILD_INPUTS.json'))['generated']['bridge.inc']
assert pin(old('ROW4.json'))['sha256']=='38a7794b8566007508ec3d675445a5e5b281882b0e6e7b25e694125e2624d82f'
