from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0547')
prev=w.parent/'iteration-0546'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0546/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0548' and b['source']['after']['sha256']=='d668e03e41d79032f3f1a09a600c96a65df493f0dae9cd4f78d859523cd06f22'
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
assert aggregate(before)==b['source']['after'] and len(before)==1939
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
v='src/game/cod1_gsc/'
h='src/game/gsc_host/'
def edit(name,*edits):
    t=read(base/name)
    for old,repl in edits:t=sub(t,old,repl)
    if b'\r\n' in (base/name).read_bytes():t=t.replace('\n','\r\n')
    put(root/name,t.encode())
source=Path(__file__).parent
def prior(n,f):
    p=d/f'iteration-{n:04d}'/f
    raw=p.read_bytes().replace(b'\r\n',b'\n')
    assert pin(raw)==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]
    return raw.decode()
def inc(name):return read(source/name).strip()+'\n'
def before_line(anchor,data):
    return anchor,data+anchor

def block(name,a,b):
    s=read(base/name);start=s.index(a)
    return s[start:s.index(b,start)]
edit('src/game/g_cod1_trigger_damage.inc',
 ("int threshold, accumulate;",
  "int threshold, accumulate, threadModel;"),
 ('''/* A waiter\'s receiver is the brush allocation recorded by SP_trigger_damage.
 * Keep validating that same receiver through suspension and its timed return. */
int G_Cod1GrenadeTargetThreadCurrent(const GscEntityRef *ref, uint64_t birth) {
    const gentity_t *target;
    if (!ref || !birth || birth != ref->generation || level.spawning || level.restarted ||
        !G_Cod1MapEntities() || !Cod1DamageTriggerSame(ref)) return 0;
    target = &g_entities[ref->slot];
    return target->spawnflags == 3 && target->s.modelindex > 0 &&
           target->targetname && !strcmp(target->targetname, "grenade_target");
}''',
  '''/* A method thread borrows the completed trigger allocation, independent
 * of the lookup key and its current listeners. No additional event rights
 * are conferred. Keep the inline model recorded at bind through every wait. */
int G_Cod1DamageTriggerThreadCurrent(const GscEntityRef *ref, uint64_t birth) {
    const gentity_t *trigger;
    const cod1NativeDamageTrigger_t *state;
    if (!ref || !birth || birth != ref->generation || level.restarted ||
        ref->slot < MAX_CLIENTS || ref->slot >= ENTITYNUM_WORLD ||
        !G_Cod1EntityCollectionReady(ref->epoch, level.num_entities) ||
        !Cod1DamageTriggerSame(ref)) return 0;
    trigger = &g_entities[ref->slot];
    state = &nativeDamageTriggers[ref->slot];
    return !trigger->client && state->threadModel > 0 &&
           trigger->s.modelindex == state->threadModel;
}'''),
 ('''    trap_LinkEntity(e);
    if(!G_Cod1EntitySameAllocation(&ref)||!e->r.bmodel''',
  '''    if(e->r.bmodel)native.threadModel=e->s.modelindex;
    trap_LinkEntity(e);
    if(!G_Cod1EntitySameAllocation(&ref)||!e->r.bmodel'''))
host_name=h+'g_cod1_script_thread_authority.inc'
assert read(base/host_name).count('G_Cod1GrenadeTargetThreadCurrent')==3
put(root/host_name,(base/host_name).read_bytes().replace(b'G_Cod1GrenadeTargetThreadCurrent',b'G_Cod1DamageTriggerThreadCurrent'))
revision_headers=json.loads(prior(520,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1939 and len(changes)==2,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
