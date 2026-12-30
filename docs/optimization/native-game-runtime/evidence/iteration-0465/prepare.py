from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0465')
prev=w.parent/'iteration-0464'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0464/BUILD_INPUTS.json').read_bytes())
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
assert aggregate(before)==b['source']['after'] and len(before)==1932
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
new(h+'g_cod1_actor_damage_owner.h','api.h')
new(h+'g_cod1_actor_damage_owner.inc','owner.inc')
edit(h+'g_cod1_actor_registry.inc',before_line('    int32_t damageTaken21c,damageYaw220;uint32_t damageDirection224[3];int damageStateUnavailable;',
    '''    /* Actor allocation lifetime. Field 899F4 is signed type0. 4E84B
     * sets the second word even if health is already one. */
    int32_t allowDeathCC,deathPendingD0;'''))
edit(h+'g_cod1_entity_host.c',add('#include "g_cod1_actor_critical.inc"','#include "g_cod1_actor_damage_owner.inc"'))
edit(h+'g_cod1_actor_script_fields.inc',
     add('static void *ActorScriptInt32Cell(const cod1ActorLease_t *lease,const char *name) {',
         '    if(!Q_stricmp(name,"allowdeath"))return &cod1Actors[lease->actorIndex].allowDeathCC;'),
     before_line('    /* Plain maxsight storage also accepts the existing checked current-motion lease.',
     '''    if(!Q_stricmp(name,"allowdeath")){
        int32_t word;
        if(!ActorPoseLease(input,&lease)||!ActorScriptInteger(&copy,&word)){
            EntityError(error,size,"allowdeath requires a current Actor and a numeric int32 value");return 0;
        }
        memcpy(ActorScriptInt32Cell(&lease,name),&word,sizeof(word));return 1;
    }'''))
edit(h+'g_cod1_damage_command.inc',
    ('#include "g_cod1_script_damage_plan.h"','#include "g_cod1_actor_damage_owner.h"'),
    ('''typedef struct {
    uint64_t serial;
    float coefficient;
    int allow;
    cod1ActorCriticalState_t prospective;
} C1DamageInputs;
''',''),
    ('int (*acquire)(GscEntityRef,C1DamageInputs *);','int (*acquire)(GscEntityRef,uint64_t,float *);'),
    ('c->host.current(c->request.owner,c->serial)==1&&C1DamageStable(c);',
     '''c->host.current(c->request.owner,c->serial)==1&&C1DamageStable(c)&&
           G_Cod1ActorDamageIdentity(c->request.owner)==c->serial;'''),
    ('C1DamageInputs borrowed={0},input;','float borrowed=-1,coefficient;'),
    ('int before,killed;','int killed;'),
    ('''       c.host.acquire(c.request.owner,&borrowed)!=1||!borrowed.serial)return 0;
    input=borrowed;c.serial=input.serial;
    if(!gate(token,q,DD_CHECK,0,C1DamageFinal,&c)||!c.entity->takedamage)return 0;
    before=c.entity->health;
    if(!SDPlan(SD_ACTOR,q->amount,c.entity->r.currentOrigin,q->point,before,input.allow,
               input.coefficient,&input.prospective,&plan))return 0;''',
     '''       !(c.serial=G_Cod1ActorDamageIdentity(c.request.owner))||
       c.host.acquire(c.request.owner,c.serial,&borrowed)!=1)return 0;
    coefficient=borrowed;
    if(!gate(token,q,DD_CHECK,0,C1DamageFinal,&c)||
       !G_Cod1ActorDamageApply(c.request.owner,c.serial,q->amount,q->point,coefficient,&plan))return 0;'''),
    ('''    /* There is no callback between the last scope check and the write.
     * A later refusal never rolls back health onto a replacement owner. */
    c.entity->health=plan.after;''','''    /* Never roll back health onto a replacement owner. */'''))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1934 and len(changes)==6,len(changes)
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==b['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
