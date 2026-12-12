"""Pin the observed startup refusal to the candidate's actual selectors and method routing."""
from pathlib import Path
import json,sys,hashlib,zipfile
w=Path('build/native-game-runtime/iteration-0417')
s=w/'candidate-src'
e=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((w/'BUILD_INPUTS.json').read_bytes())
entry=json.loads((w/'ENTRY.json').read_bytes())
retail=json.loads((e/'iteration-0402/BINDINGS.json').read_bytes())
scheduler=json.loads((w/'scheduler.json').read_bytes())
assert retail['game']==scheduler['game']
assert entry['status']=='RUNTIME_PREPARATION_STOPPED_SCRIPTED_14'
assert entry['candidate_set']==b['source']['source_hash_set']
assert entry['runtime_inputs']['cgamex86.dll']['sha256']=='0762c90a2e5042bd5fe3a65df2cb705a2d0c86462c7969c8fae51cd0da82017d'
assert (w/'ABI_ENTRY.txt').read_text().strip()==(w/'ABI_PAIR.txt').read_text().strip()
sites={x['name'].lower():{'lookup':x['lookup'],'site':x['site']} for x in retail['sites']
       if x['name'].lower() in ('animscripted','startscriptedanim','stopanimscripted')}
assert sites['startscriptedanim']=={'lookup':['0x20069e10','0x20066b80'],'site':['animscripts/scripted',14,6,3]}
assert sites['animscripted']['lookup'][1]=='0x20037050'
assert sites['stopanimscripted']['lookup'][1]=='0x20036f60'
sha=lambda data:hashlib.sha256(data).hexdigest()
with zipfile.ZipFile(Path(sys.argv[1])/'main/pak5.pk3') as z:
    body=z.read('animscripts/scripted.gsc')
assert sha(body)=='f5142905752de4f837297e30142cfdb2f0439477ecf37fd4aa686564fd5b6558'
line=body.splitlines()[13]
assert b'self startscriptedanim(' in line and line.count(b'self.codeScripted[')==6
inputs=json.loads((w/'game-inputs.json').read_bytes())
rows={}
def check(path,*keys):
    path='src/game/'+path
    raw=(s/path).read_bytes()
    assert sha(raw)==inputs[path]['sha256']
    lines=raw.decode('utf-8-sig').splitlines()
    markers={}
    for name,key in keys:
        indices=[i for i,t in enumerate(lines,1) if key in t]
        assert len(indices)==1,(name,indices)
        markers[name]=indices[0]
    rows[path]=dict(markers=markers,sha256=sha(raw))
    return markers
v='cod1_gsc/'
h='gsc_host/'
d=check(v+'gsc_fixture.c',
        ('entity_first','"animscripted"))return GSC_ENTITY_NORMAL_START'),
        ('direct','"startscriptedanim"))return ENTITY_METHOD_SCRIPTED_START'),
        ('actor_later','"animscripted"))return ENTITY_METHOD_SCRIPTED_PREFIX'),
        ('program_exclusion','!g->entity_tree_selected||g->entity_scripted_selected||g->r243_scripted_prefix_selected'),
        ('runtime_exclusion','host->scripted==host->invoke||r->program->r243_scripted_prefix_selected'))
assert d['entity_first']<d['actor_later']
d=check(v+'gsc_session_modules.inc',
        ('entity','!gsc_program_select_entity_scripted('),('prefix','!gsc_program_select_r243_scripted_prefix('),
        ('start','!gsc_program_select_r243_scripted_start('))
assert d['entity']<d['prefix']<d['start']
check(v+'gsc_session_r243_scripted_start.inc',
      ('requires_prefix','!s->r243_scripted_prefix_enabled'),('requires_tracking','!s->r243_script_state_enabled'))
check(v+'gsc_vm_r243_scripted_start.inc',('six','argc!=6'),('normal','strcmp(owned[4].str,"normal")'),
      ('actor_catalog','strcmp(q.animation.tree,"generic_human")'))
check(h+'g_cod1_map_animation_namespace.inc',('map','host={session,GscMapTreeInvoke,GscPlaybackInvoke}'))
selectors=['gsc_session_select_r243_'+x+'(' for x in ('script_state','scripted_init_dependency','scripted_prefix','scripted_start')]
owner='g_cod1_training_turret_host.inc'
for key in selectors:
    assert [p.name for p in (s/'src/game/gsc_host').glob('*') if p.is_file() and key.encode() in p.read_bytes()]==[owner]
check(h+owner,*[(key[:-1],key) for key in selectors])
check(h+'g_cod1_actor_scripted_record.inc',('specialized_factory','q->animation.ordinal==892'),
      ('placed','return FreshBootstrapTarget(l)&&FreshBindings(q);'))
check(h+'g_cod1_actor_scripted_resources.inc',('bank_lookup','static int ActorScriptedIndex('))
result=dict(sites=sites,scripted_sha256=sha(body),candidate=rows,
            limits='Selected call sites and compiled sources only. No Actor command executed in this startup.')
(w/'ROUTES.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
print(len(rows),sites)
