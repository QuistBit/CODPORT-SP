"""Compose the verified probes. No change to public bindings or scripts."""
import runpy,shutil,json
from pathlib import Path
if not __debug__:raise RuntimeError('Assertions required')
where=Path(__file__).parent.resolve()
v=runpy.run_path(str(where/'isolate.py'),run_name='verify')
w=v['w']
base=v['base']
control=v['control']
root=w/'candidate-src'
before=v['before']
source=v['source']
sub,grab,pin,read,scan,aggregate,diff=[v[k]for k in ('sub','grab','pin','read','scan','aggregate','diff')]
def put(p,b):
    if __name__!='verify' and p.read_bytes()!=b:
        k=p.relative_to(root)
        assert p.read_bytes()==(base/k).read_bytes() and pin(p.read_bytes())==(v['first']['changes'][k.as_posix()] if k.as_posix()==v['key'] else before[k.as_posix()]),p
        p.write_bytes(b)
    assert p.read_bytes()==b,p
def write(p,m):
    b=(json.dumps(m,sort_keys=True,indent=2)+'\n').encode()
    if __name__!='verify' and not p.exists():
        with p.open('xb') as f:f.write(b)
    assert p.read_bytes()==b and grab(where/p.name)==m
runpy.run_path(str(where/'guard.py'),run_name='verify')
checks=runpy.run_path(str(where/'extra.py'))['verify']()
for n,z in checks.items():
    assert pin((w/n).read_bytes())==z['file']
overlay=runpy.run_path(str(where/'x48/overlay.py'))['candidate']
rows=overlay(base/'src/game',v['raw'])
assert {n:pin(b.encode())['sha256']for n,b in rows.items()}==grab(where/'x48/receipt.json')['files']
assert len(rows)==6
assert all(rows[n]==v['raw'][n] for n in ('gsc_host/g_cod1_entity_host.c','gsc_host/g_cod1_actor_map_clock.inc'))
def file(name):
    t=read(where/name).rstrip()+'\n'
    assert t==read(w/name).rstrip()+'\n'
    return t
s=rows['g_main.c']
s=sub(s,' int active,edge,',' int active,observed,edge,')
a='static void M49Think(gentity_t *ent,int terminal) {'
s=sub(s,a,file('bound.inc')+'\n'+a)
s=sub(s,'if(x42.active)x42.taken=role;', 'if(x42.active){x42.taken=role;if(role==1)E0659Visit();}')
s=sub(s,r'projected=%08x,%08x,%08x grant=0\n',
 r'projected=%08x,%08x,%08x grant=0 prev=%d frame=%d ai=%d handle=%d mod=%d epoch=%llu gen=%u stamp=%llu\n')
s=sub(s,'v.nextBody,v.nextPitch,v.nextYaw);','''v.nextBody,v.nextPitch,v.nextYaw,
       held.previous,held.frame,g_cod1AI.integer,m47.aiHandle,m47.aiMod,
       (unsigned long long)held.subject.epoch,(unsigned)held.subject.generation,(unsigned long long)stamp);''')
order=['X42Sample(ent,0','passed=G_Script_ScriptRun(ent);','X42Sample(ent,1','M47Take(ent)','if(role==1)E0659Visit();','thinktime = ent->nextthink;']
assert all(s.count(k)==1 for k in order[:-1])
assert [s.index(k) for k in order]==sorted(s.index(k) for k in order)
assert s.count('X48AfterSample(p,n);')==1 and s.count('E0659Observe(p);')==1
rows['g_main.c']=s
ready='gsc_host/g_cod1_actor_map_ready.inc'
a=' ready=FoleyPrivateQueuedController(&row->lease.entity,now,generation,&serial);'
rows[ready]=sub(read(base/'src/game'/ready),a,a+'\n'+file('refusal.inc').rstrip())
eye='gsc_host/g_cod1_actor_spawn_sight.inc'
s=original=read(base/'src/game'/eye)
a='typedef struct {\n const C1MCPrepared*borrowed;'
s=sub(s,a,'extern int E0659Current(const C141Seal*);\n'+a+'\n const C141Seal*entry;')
a='!G_Cod1MapFirstHeld(r,&cod1GenericMapOwner,0)'
s=sub(s,a,'''(h->entry?
    (!E0659Current(h->entry)||!r||h->entry->identity!=h->prepared.identity||
     h->entry->actor!=l->serial||!ActorRefEqual(&h->entry->ref,&l->entity)):
    !G_Cod1MapFirstHeld(r,&cod1GenericMapOwner,0))''')
s=sub(s,'!ActorScriptedClockSelected(i)||!f->done||f->open||f->count||f->nextNote||\n    f->poisoned||f->frame!=1||',
 '''!ActorScriptedClockSelected(i)||f->open||f->count||f->nextNote||f->poisoned||
    (h->entry?(f->done||f->frame):(!f->done||f->frame!=1))||''')
a='G_Cod1MapFirstHeld(o->first->borrowed,&o->bank,0)'
s=sub(s,a,'(o->first->entry?E0659Current(o->first->entry):'+a+')')
a='if(required){\n  why="ENGINE point sight query refused";'
s=sub(s,a,'''if(required&&first&&first->entry){
  why="entry would require an ENGINE trace";goto done;
 }
 '''+a)
# The actor commit below the first-result branch must be byte-identical.
tail=' /* Commit the cache and the entire row together, after the last callback. */'
assert s[s.index(tail):]==original[original.index(tail):]
assert s.count('C1FirstSightOwner h={0};')==1
assert s.count('if(first){')==1 and s.index('if(first){')<s.index('*out=next;ok=1;goto done;')<s.index(tail)
rows[eye]=s+'\n'+file('observe.inc')
assert len(rows)==8 and all(x not in ''.join(rows.values()) for x in ('C141Dispatch','C141Reserve','X42Grant'))
if __name__!='verify' and not root.exists():shutil.copytree(base,root)
put(root/v['key'],(control/v['key']).read_bytes())
delta={}
for name,t in rows.items():
    k='src/game/'+name
    data=(base/k).read_bytes()
    assert before[k]==pin(data) and b'\r' not in data and '\r' not in t
    delta[k]=diff(data.decode(),t)
    put(root/k,t.encode())
after=scan(root)
changes={k:v for k,v in sorted(after.items())if before.get(k)!=v}
assert set(changes)==set(delta) and set(before)==set(after)
revision_headers=source['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
meta=dict(before=source['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers,
          hooks={k:len(rows)for k,rows in delta.items()},reverse=len(changes))
write(w/'DELTA.json',delta)
write(w/'source.json',meta)
print('E0659 reversible',len(changes),sum(map(len,delta.values())),aggregate(after))
