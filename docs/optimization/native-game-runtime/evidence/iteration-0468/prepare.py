from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0468')
prev=w.parent/'iteration-0467'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0467/BUILD_INPUTS.json').read_bytes())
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
edit(v+'gsc_damage_command.h',('DD_DEATH, DD_PREVENTED','DD_DEATH, DD_PREVENTED, DD_IGNORED'))
edit(v+'gsc_vm_damage_command.inc',('if(action==DD_PREVENTED){','if(action==DD_PREVENTED||action==DD_IGNORED){'))
edit(h+'g_cod1_script_damage_plan.h',
    ('!point||!out||kind<SD_ACTOR||kind>SD_ENTITY||health<=0||',
     '!point||!out||kind<SD_ACTOR||kind>SD_ENTITY||(health<=0&&kind!=SD_ACTOR)||'),
    ('            p.prevented=1;p.take=health-1;break;',
     '''            /* A nonpositive protected receiver needs signed delivery,
             * outside the admitted positive event transport. */
            if(health<=0)return 0;
            p.prevented=1;p.take=health-1;break;'''),
    ('    p.after=health-p.take;','    if(health<INT32_MIN+p.take)return 0;\n    p.after=health-p.take;'))
edit(h+'g_cod1_actor_damage_owner.h',
    ('int G_Cod1ActorDamageApply(','''/* Only APPLIED supplies a plan. IGNORED is a normal script return
 * with no change to health, pending death, events or handler state. */
enum { C1_DAMAGE_REFUSED=0,C1_DAMAGE_APPLIED=1,C1_DAMAGE_IGNORED=2 };
int G_Cod1ActorDamageApply('''))
edit(h+'g_cod1_actor_damage_owner.inc',
    ('    if(!m->initialized||m->serial!=lease.serial||',
    '''    if(!a->nativeDataInitialized||a->nativeData.entity.nativeKind!=11||
       !m->initialized||m->serial!=lease.serial||'''),
    ('    if(!entity->takedamage)return 0;',
    '''    /* 4C29C and 4C2E4 initialize the native +129/+134 cells.
     * The retained RTCW body can still be marked non-damageable.
     * 18816 reads the registered VM cvar mirror, never a new trap.
     * This is the nonclient Actor branch only. In particular a client
     * can receive velocity before the +134 bit 0 check. */
    if(!runtime)return C1_DAMAGE_REFUSED;
    if(!a->nativeData.entity.takedamage||g_reloading.integer||
       (a->nativeData.entity.nativeEntityFlags&UINT32_C(1)))return C1_DAMAGE_IGNORED;
    if(a->nativeData.entity.cell01bc!=1||a->nativeData.entity.cell01c0!=1)return C1_DAMAGE_REFUSED;'''),
    ('if(!runtime||(p.take&&!ActorDamageAdmitted(a,runtime,&p)))','if(p.take&&!ActorDamageAdmitted(a,runtime,&p))'),
    ('    *out=p;\n    return 1;','    *out=p;\n    return C1_DAMAGE_APPLIED;'))
file=h+'g_cod1_damage_command.inc'
old=read(base/file)
edit(file,
    (old[old.index('/* The provider'):old.index('} C1DamageProvider;')+len('} C1DamageProvider;')],
     '''/* The selecting Session is the only host. Its executing statement
 * is fenced separately from the native Actor allocation in GAME. */'''),
    ('    const C1DamageProvider *provider;\n    C1DamageProvider host;\n',''),
    ('        c->provider->acquire==c->host.acquire&&c->provider->current==c->host.current&&\n',''),
    ('           c->serial&&c->host.current(c->request.owner,c->serial)==1&&C1DamageStable(c)&&',
     '           c->serial&&'),
    ('    int killed;int32_t after;','    int killed,result;int32_t after;'),
    ('    if(!user||!q||','    if(user!=gscTestSession||!q||'),
    ('    c.provider=user;c.host=*c.provider;c.frame=','    c.frame='),
    ('    if(!c.host.acquire||!c.host.current||\n       !G_Cod1DamageSourceCapture','    if(!G_Cod1DamageSourceCapture'),
    ('''       c.host.acquire(c.request.owner,c.serial)!=1)return 0;
    if(!gate(token,q,DD_CHECK,0,C1DamageFinal,&c)||
       !G_Cod1ActorDamageApply(c.request.owner,c.serial,q->runtime,q->amount,q->point,&plan))return 0;''',
    '''       !gate(token,q,DD_CHECK,0,C1DamageFinal,&c))return 0;
    result=G_Cod1ActorDamageApply(c.request.owner,c.serial,q->runtime,q->amount,q->point,&plan);
    if(result==C1_DAMAGE_IGNORED)return gate(token,q,DD_IGNORED,0,C1DamageFinal,&c);
    if(result!=C1_DAMAGE_APPLIED)return 0;'''),
    ('GscTestSelectScriptDamage(GscSession *s,C1DamageProvider *p)','GscTestSelectScriptDamage(GscSession *s)'),
    ('GscDamageHost host={p,GscTestDamageDispatch};','GscDamageHost host={s,GscTestDamageDispatch};'),
    ('return p&&p->acquire&&p->current&&gsc_session_select_damage(s,&host);','return gsc_session_select_damage(s,&host);'))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1936 and len(changes)==6,len(changes)
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==b['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
