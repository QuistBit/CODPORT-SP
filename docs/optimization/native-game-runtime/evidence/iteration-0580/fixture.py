from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0580')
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
    if k=='admit.inc':
        key=b'(GscEntityFieldHost){NULL,ActorScriptClassify,ActorTrainingRead,ActorScriptFieldWrite}'
        assert data.count(key)==1
        data=data.replace(key,b'*G_Cod1ActorTrainingFieldHost()')
    if k=='filesystem.inc':
        key=b'    }else if(op!=G_PRINT)'
        assert data.count(key)==1
        data=data.replace(key,b"""    }else if(op==G_COD1_DOBJ_SCRIPT_MODEL){
        const cod1ScriptModelRequest_t*q=va_arg(ap,const cod1ScriptModelRequest_t*);
        result=provideModel(q,va_arg(ap,cod1ScriptModelResult_t*));
    }else if(op==G_GET_CONFIGSTRING){
        int index=va_arg(ap,int)-CS_MODELS;char*out=va_arg(ap,char*);
        assert(index>0&&index<=12&&va_arg(ap,int)>=64);
        strcpy(out,names[index]);configRead();
    }else if(op==G_COD1_DOBJ_SCRIPT_TAG){
        const cod1ScriptTagRequest_t*q=va_arg(ap,const cod1ScriptTagRequest_t*);
        result=provideTag(q,va_arg(ap,cod1ScriptTagResult_t*));
    }else if(op==G_COD1_DOBJ_PLAYBACK){
        const cod1PlayRequest_t*q=va_arg(ap,const cod1PlayRequest_t*);
        assert(!va_arg(ap,const cod1PlayLayout_t*));
        cod1PlayResult_t*out=va_arg(ap,cod1PlayResult_t*);
        assert(!va_arg(ap,cod1PlayBatch_t*));
        result=provideSample(q,out);
    }else if(op==G_PRINT&&recordEnabled){
        observeRecord(va_arg(ap,const char*));
    }else if(op==G_CVAR_UPDATE){
        /* The standard g_script.obj uses the separately linked map selector. */
        assert(va_arg(ap,vmCvar_t*)==&g_scriptDebug);debugReads++;
    }else if(op==G_LINKENTITY){
        gentity_t*ent=va_arg(ap,gentity_t*);
        if(ent==g_entities+146)linkService(ent);
        else{assert(ent==g_entities+145);ent->r.linked=qtrue;links++;if(recordEnabled==18)ent->r.currentOrigin[1]++;}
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
