from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0467')
prev=w.parent/'iteration-0466'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0466/BUILD_INPUTS.json').read_bytes())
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
assert aggregate(before)==b['source']['after'] and len(before)==1935
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
v='src/game/cod1_gsc/'
h='src/game/gsc_host/'
def new(name,file):
    put(root/name,(read(w/file).rstrip()+'\n').encode())
def edit(name,*edits):
    t=read(base/name)
    for old,repl in edits:t=sub(t,old,repl)
    put(root/name,t.encode())
def add(marker,after):return marker,marker+'\n'+after
def before_line(marker,pre):return marker,pre+'\n'+marker
new(h+'g_cod1_actor_damage_finish.inc','finish.inc')
edit(h+'g_cod1_entity_host.c',add('#include "g_cod1_turret_host.inc"','#include "g_cod1_actor_damage_finish.inc"'))
edit(h+'g_cod1_actor_registry.inc',add('    int32_t allowDeathCC,deathPendingD0;',
    '''    /* Actor-owned projection of the corresponding entity cells, valid
     * only during this allocation. Zero location means unobserved. */
    uint64_t damageWorldEpoch;
    float damagePoint168[3],damageDirection228[3];
    unsigned damageLocation230;'''))
edit(h+'g_cod1_actor_damage_direction.inc',
    ('int G_Cod1ActorRecordDamageState(const GscEntityRef*input,const float*direction,int32_t taken,int killed){',
     'static int ActorDamageRecordFields(const GscEntityRef*input,const float*direction,int32_t taken,int killed,int script){'),
    add('a->damageStateUnavailable=0;return 1;\n}', '''int G_Cod1ActorRecordDamageState(const GscEntityRef*input,const float*direction,int32_t taken,int killed){
 return ActorDamageRecordFields(input,direction,taken,killed,0);
}'''),
    before_line(' if(!direction){a->damageStateUnavailable=1;return 0;}',
      ''' /* Other producers cannot inherit an old script location or source. */
 if(!script)a->damageWorldEpoch=0;
 a->damageLocation230=0;'''))
edit(h+'g_cod1_actor_script_fields.inc',
     before_line('    if(!Q_stricmp(name,"damagetaken")){if(!ActorDamageTakenRead(cod1Actors+lease.actorIndex,&copy)){EntityError(error,size,"native damageTaken has no current admitted hit");return 0;}*out=copy;return 1;}',
     '''    if(!Q_stricmp(name,"damagelocation")){
        const cod1ActorRecord_t *a=cod1Actors+lease.actorIndex;
        if(a->damageStateUnavailable||!a->damageLocation230||
           a->damageLocation230>C1_DAMAGE_LOCATION_COUNT||!G_Cod1DamageTableCurrent(input->epoch))return 0;
        copy.type=1;strcpy(copy.string,cod1DamageNames[a->damageLocation230-1]);*out=copy;return 1;
    }'''))
edit(h+'g_cod1_actor_damage_owner.h',
    ('int G_Cod1ActorDamageApply(GscEntityRef,uint64_t,float,const float *,C1ScriptDamage *);',
    '''int G_Cod1ActorDamageApply(GscEntityRef,uint64_t,uint64_t,float,const float *,C1ScriptDamage *);
int G_Cod1ActorDamageComplete(GscEntityRef,uint64_t,uint64_t,const float *,const C1ScriptDamage *,int);'''))
edit(h+'g_cod1_actor_damage_owner.inc',
    ('int G_Cod1ActorDamageApply(GscEntityRef ref,uint64_t serial,float amount,',
    '''static int ActorDamageAdmitted(cod1ActorRecord_t *,uint64_t,const C1ScriptDamage *);
int G_Cod1ActorDamageApply(GscEntityRef ref,uint64_t serial,uint64_t runtime,float amount,'''),
    before_line('    if(p.prevented)a->deathPendingD0=1;',
        '    if(!runtime||(p.take&&!ActorDamageAdmitted(a,runtime,&p)))return 0;'))
edit(h+'g_cod1_damage_command.inc',
    ('Actor eligibility and the handler','remaining external eligibility'),
    ('    int (*finish)(GscEntityRef,uint64_t,const C1ScriptDamage *,int);\n',''),
    ('c->provider->finish==c->host.finish&&',''),
    ('||!c.host.finish||','||'),
    ('G_Cod1ActorDamageApply(c.request.owner,c.serial,q->amount','G_Cod1ActorDamageApply(c.request.owner,c.serial,q->runtime,q->amount'),
    ('c.host.finish(c.request.owner,c.serial,&plan,killed)==1','G_Cod1ActorDamageComplete(c.request.owner,c.serial,q->runtime,q->point,&plan,killed)==1'),
    ('p->current&&p->finish&&','p->current&&'))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1936 and len(changes)==8,len(changes)
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==b['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
