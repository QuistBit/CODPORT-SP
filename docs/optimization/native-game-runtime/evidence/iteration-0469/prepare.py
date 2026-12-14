from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0469')
prev=w.parent/'iteration-0468'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0468/BUILD_INPUTS.json').read_bytes())
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():pin(p.read_bytes()) for p in (folder/'src').rglob('*') if p.is_file()}
def read(p):return p.read_text(encoding="utf-8-sig")
def put(p,data):
    if __name__=='verify':assert p.read_bytes()==data,p
    elif not p.exists() or p.read_bytes()!=data:p.write_bytes(data)
def sub(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
before=scan(base)
assert aggregate(before)==b['source']['after'] and len(before)==1936
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
v='src/game/cod1_gsc/'
h='src/game/gsc_host/'
def edit(name,*edits):
    t=read(base/name)
    for old,repl in edits:t=sub(t,old,repl)
    put(root/name,t.encode())
edit(h+'g_cod1_actor_registry.inc',
    ('int damageStateUnavailable;', '''int damageStateUnavailable;
    /* +21C and +230 can be valid even when +220/+224 have no portable
     * source. A valid zero vector at allocation is a separate state. */
    int damageDirectionUnavailable;'''))
edit(h+'g_cod1_actor_damage_direction.inc',
    ('if(!a||!out||a->damageStateUnavailable)return 0;\n memcpy(direction,',
     'if(!a||!out||a->damageStateUnavailable||a->damageDirectionUnavailable)return 0;\n memcpy(direction,'),
    ('GscStringCastValue v;if(!a||!out||a->damageStateUnavailable)return 0;\n memset(&v,0,sizeof(v));v.type=5;v.integer=a->damageYaw220;',
     'GscStringCastValue v;if(!a||!out||a->damageStateUnavailable||a->damageDirectionUnavailable)return 0;\n memset(&v,0,sizeof(v));v.type=5;v.integer=a->damageYaw220;'),
    (' if(!direction){a->damageStateUnavailable=1;return 0;}',
     ''' if(!direction){
  /* The legacy producer still requires a direction. The script path
   * explicitly knows that the normalizer supplied none. In the original
   * Actor handler those two outputs depend on unrelated stack history.
   * Invalidate both, without reusing the previous hit or publishing zero. */
  if(!script){a->damageStateUnavailable=1;return 0;}
  a->damageTaken21c=taken;
  a->damageDirectionUnavailable=1;a->damageStateUnavailable=0;
  return 1;
 }'''),
    ('memcpy(a->damageDirection224,bits,12);a->damageStateUnavailable=0;return 1;',
     'memcpy(a->damageDirection224,bits,12);\n a->damageDirectionUnavailable=0;a->damageStateUnavailable=0;return 1;'))
edit(h+'g_cod1_actor_damage_finish.inc',
    ('/* Directed script call','/* Script call'),
    ('    return p->hasDirection&&ActorDamageProjection(',
     '    return (p->hasDirection==0||p->hasDirection==1)&&ActorDamageProjection('),
    ('!point||!p||!p->hasDirection||p->take<=0','!point||!p||(p->hasDirection!=0&&p->hasDirection!=1)||p->take<=0'),
    ('''    }else{
        memcpy(a->damagePoint168,point,sizeof(a->damagePoint168));
        memcpy(a->damageDirection228,p->direction,sizeof(a->damageDirection228));
    }
    if(!ActorDamageRecordFields(&ref,p->direction,p->take,killed,1))return 0;''',
     '''    }else if(p->hasDirection){
        memcpy(a->damagePoint168,point,sizeof(a->damagePoint168));
        memcpy(a->damageDirection228,p->direction,sizeof(a->damageDirection228));
    }else{
        /* 18C7E clears both entity vectors. The separate Actor direction
         * cannot be recovered from these fields. Death skips both writes. */
        memset(a->damagePoint168,0,sizeof(a->damagePoint168));
        memset(a->damageDirection228,0,sizeof(a->damageDirection228));
    }
    if(!ActorDamageRecordFields(&ref,p->hasDirection?p->direction:NULL,p->take,killed,1))return 0;'''))
edit(h+'g_cod1_actor_damage_owner.inc',
    ('static cod1ActorRecord_t *ActorDamageRecord(GscEntityRef ref,uint64_t serial){',
     'static cod1ActorRecord_t *ActorDamageCapture(GscEntityRef ref,uint64_t serial,cod1ActorLease_t *out){'),
    ('    return a;\n}', '''    if(out)*out=lease;
    return a;
}
static cod1ActorRecord_t *ActorDamageRecord(GscEntityRef ref,uint64_t serial){
    return ActorDamageCapture(ref,serial,NULL);
}'''))
edit(h+'g_cod1_actor_script_fields.inc',
     ('static int ActorScriptFieldReadSelected(',
      '''/* A script hit can outlive movement eligibility. Only its four
 * readonly fields may use this route. Never issue a pose or write permit
 * from a pending death. Recheck the same Actor and Sentient allocation. */
static int ActorDamageFieldOwner(const GscEntityRef *ref,const char *name,cod1ActorLease_t *lease){
    const cod1ActorRecord_t *a;
    if(Q_stricmp(name,"damagetaken")&&Q_stricmp(name,"damagelocation")&&
       Q_stricmp(name,"damagedir")&&Q_stricmp(name,"damageyaw"))return 0;
    if(!ref||!G_Cod1DamageTableCurrent(ref->epoch)||!(a=ActorDamageCapture(*ref,0,lease))||
       a->damageWorldEpoch!=ref->epoch||a->damageStateUnavailable||!a->damageLocation230||
       a->damageLocation230>C1_DAMAGE_LOCATION_COUNT)return 0;
    if(a->alive)return ActorPoseLease(ref,lease);
    return !a->defaults.lifeWords[(0x2a4-0x26c)/4]&&!a->critical.top&&a->critical.stack[0]==6&&
        !a->spatial.busy&&!a->dobj.busy&&!a->modelBusy&&!a->modelMethodBusy&&!a->motion.busy&&
        cod1ActorEngineSceneBusyEpoch!=ref->epoch;
}
static int ActorScriptFieldReadSelected('''),
    ('if(!(runtime?ActorPoseLease(input,&lease):ActorScriptLease(input,&lease))){EntityError',
     '''if(!(runtime?ActorPoseLease(input,&lease):ActorScriptLease(input,&lease))&&
       !ActorDamageFieldOwner(input,name,&lease)){EntityError'''))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1936 and len(changes)==5,len(changes)
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==b['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
