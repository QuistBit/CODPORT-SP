"""Extract only scoped observations and exact file pins from a private run."""
import hashlib,json,sys
from pathlib import Path
w=Path('build/native-game-runtime/iteration-0587')
root=Path(sys.argv[1])
r=json.loads((root/'report.json').read_bytes())
def pin(name):
    data=(root/name).read_bytes()
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
build=json.loads((w/'BUILD_INPUTS.json').read_bytes())
assert r['experiment']=='E0589' and r['source_head']==build['parent']
assert r['diagnostic_scope']['candidate_sources']==build['source']['after']['sha256']
assert r['map']=='pathfinder' and r['status']=='executed'
assert r['termination_reason']=='owned supervisor request'
keys=['owned_child_reaped','original_assets_unchanged','original_runtime_unchanged',
      'runtime_unchanged','steam_inputs_unchanged','mesa_inputs_unchanged']
assert all(r[k] is True for k in keys)
modules={v['module']:v['sha256'] for v in r['loaded_modules']['modules']}
inputs={v['name']:{k:v[k] for k in ('bytes','sha256')} for v in r['runtime_inputs']}
assert inputs['qagamex86.dll']==build['artifacts']['qagamex86.dll']
snap=[json.loads(line) for line in (w/'plan.txt').read_text(encoding="utf-8-sig").splitlines()]
assert snap[0]['status']=='launched' and snap[-1]['status']=='executed' and len(snap)>=3 and all(x['status']=='running' for x in snap[1:-1])
assert snap[1]['owner']==snap[0]['owner'] and snap[1]['owner']['image'].lower()==str((root/'runtime/WolfSP.exe').resolve()).lower()
loaded={v['module']:v['sha256'] for v in snap[1]['loaded_modules']['modules']}
assert inputs['qagamex86.dll']['sha256']==loaded['qagamex86.dll']
assert inputs==build['artifacts']
for name,v in inputs.items():assert pin('runtime/'+name)==v
assert snap[1]['owner']['pid']>0
assert inputs['WolfSP.exe']==build['artifacts']['WolfSP.exe']
lines=(root/'profile/main/console.log').read_bytes().decode('latin-1').splitlines()
markers=[{'line':i,'marker':line.strip()} for i,line in enumerate(lines,1) if any(s in line for s in
    ('[OPT NAV]', 'level.script: pathfinder', 'CL_InitCGame:', '[GSC R203] ACTOR_PREFIX_COMPLETE', '[GSC R109]', 'map Actor providers selected with loaded damage table',"trigger_friendlychain doesn't have a spawn function",'native map profile=pathfinder','program compiled before BSP allocation','[Actor catalog]','[612 clip storage]','prefix intake:','runtime preparation failed:','[377 locomotion bank]','[GSC R77]','[GSC R110]','[GSC R104]','[GSC R66]','ClientBegin:','[Campaign] animation length','[GSC] stack VM compilation','[GSC] experimental stack VM','[377 general clock bank]','[377 locomotion resource] ordinal=242 '))]
assert markers[1]['marker'].startswith('[Campaign] map Actor providers selected')
assert markers[2]['marker'].startswith('[Actor catalog] selected')
assert sum(m['marker'].startswith('trigger_friendlychain') for m in markers)==4
assert any('sealed 5995648 bytes' in m['marker'] for m in markers)
assert any('ordinal=242 name=reload_cornerb_crouch_left_rifle frames=71 intervals=70 fps=30 notes=9' in m['marker'] for m in markers)
assert any('[377 general clock bank] root=149 clips=782 authored_notes=889 epoch=1 ready=1' in m['marker'] for m in markers)
assert any('resources=1 peer=1 verified=1 mapProgram=1 legacy=0 clips=782' in m['marker'] for m in markers)
import re
admitted=[int(m[1]) for line in lines if (m:=re.search(r'\[377 locomotion resource\] ordinal=(\d+)',line))]
assert sorted(set(admitted))==admitted and len(admitted)==782 and admitted[178]==242
assert admitted==json.loads(Path('docs/optimization/native-game-runtime/evidence/iteration-0518/ENTRY.json').read_bytes())['resource_ordinals']
def one(prefix):
    matches=[m for m in markers if m['marker'].startswith(prefix)]
    assert len(matches)==1,prefix
    return matches[0]['line']
steps=[one(p)for p in ('[GSC R76] program compiled before BSP allocation',
    '[Actor catalog] prepared=1','[GSC R77] prepared maps/pathfinder.gsc','[GSC R109] retained BSP runtime promoted in place',
    '[GSC R110] native constructors complete','[GSC R104] prepared startup awaits completed ClientBegin; no script executed',
    '[OPT NAV]')]
assert steps==sorted(steps)
assert snap[-1]['process']['owned_child_reaped'] and snap[-1]['process']['terminated']
assert snap[-1]['report']['sha256']==pin('report.json')['sha256']
assert r['process']==snap[-1]['process']
navline=next(x['marker']for x in markers if x['marker'].startswith('[OPT NAV]'))
fields=re.fullmatch(r'\[OPT NAV\] ok=([01]) total_ms=(\d+) place=(\d+)/(\d+) acquire=(\d+)/(\d+) prepared=(\d+)/(\d+) world=(\d+)/(\d+) ready=(\d+)/(\d+) trace=(\d+)/(\d+) backend=(\d+)/(\d+) \(calls/ms inclusive\)',navline)
assert fields,navline
numbers=[int(i)for i in fields.groups()]
nav=dict(ok=numbers[0],total_ms=numbers[1])
for i,name in enumerate(['place','acquire','prepared','world','ready','trace','backend']):
    nav[name]=dict(calls=numbers[2+i*2],inclusive_ms=numbers[3+i*2])
previous=json.loads(Path('docs/optimization/native-game-runtime/evidence/iteration-0544/ENTRY.json').read_bytes())['nav']
assert nav['ok']==1 and all(nav[k]['calls']==previous[k]['calls'] for k in nav if isinstance(nav[k],dict))
steps+=[one(p)for p in ('[GSC R110] pre-player graph published receipt=1 nodes=1057 links=5655 BeginRefs=8; acquisition world consumed',
    'CL_InitCGame:', '[GSC R203] ACTOR_PREFIX_COMPLETE placed=1 returned=1 resources=7 hooks=99; controller/postinit/publication held',
    "[GSC R77] start failed: composed map native owner scan refused")]
assert steps==sorted(steps) and steps[-1]==steps[-2]+5
assert not any('pre-player graph refused' in line or 'runtime preparation failed:' in line for line in lines)
assert modules['cgamex86.dll']==inputs['cgamex86.dll']['sha256']
assert r['command'][-5:]==['+set','g_cod1OptNavProfile','1','+spmap','pathfinder']
assert not any('actor prefix hook collection exceeds' in line for line in lines)

assert not any('field=health slot=0' in line for line in lines)
assert steps[-1:]==[1997] and steps[-2]==1992
assert not any('level.script: pathfinder' in line or '[Campaign] late owners=' in line or
               '[late path] unqualified' in line for line in lines)
assert lines[1990]=='[Campaign] prepared 288 ordinary BSP script fields'
assert lines[1996]=='[GSC R77] start failed: composed map native owner scan refused'
assert build['observed']['comparison_states']==35 and build['observed']['calls']==300
assert build['observed']['invalid_paths']==39 and build['observed']['replaced_rejected']==10
active=[{v['module']:v['sha256'] for v in m['loaded_modules']['modules']} for m in snap[2:-1]]
assert active and all(x['owner']==snap[1]['owner'] for x in snap[1:-1])
for k in ('qagamex86.dll','uix86.dll','cgamex86.dll'):
    assert all(m[k]==inputs[k]['sha256'] for m in active)
    assert modules[k]==inputs[k]['sha256']
source=w/'candidate-src/src/game'
bootstrap=(source/'gsc_host/g_cod1_actor_bootstrap_host.inc').read_bytes()
native=(source/'gsc_host/g_cod1_actor_postcohort.inc').read_bytes()
session=(source/'cod1_gsc/gsc_session.c').read_bytes()
assert b'host.map_certificate.current=Cod1ActorBspCohortCurrent;' in bootstrap
assert b'host.construct=Cod1ActorPrefixAdoptBsp;' in bootstrap
assert b'selected->construct!=Cod1ActorPrefixAdoptBsp' in native and b'selected->map_certificate.current!=Cod1ActorBspCohortCurrent' in native
assert session.index(b'const char *refusal=session_composed_initial_owners(&pin);')<session.index(b'ok=gsc_start_composed_map_after_bootstrap(')
previous=json.loads(Path('docs/optimization/native-game-runtime/evidence/iteration-0584/ENTRY.json').read_bytes())
assert previous['effect']['connectpaths_refused'] and previous['effect']['blocker_inline']==65
def dynamic_inputs():
    from pathlib import Path
    import runpy,sys,hashlib,json,zipfile,struct,collections
    from collections import Counter
    d=Path('docs/optimization/native-game-runtime/evidence')
    source=d/'iteration-0036/campaign_census.py'
    def digest(b):return hashlib.sha256(b).hexdigest()
    prior=json.loads((source.parent/'campaign-module-metadata.json').read_bytes())
    assert prior['generator_sha256']==digest(source.read_bytes().replace(b'\r\n',b'\n'))
    parse=runpy.run_path(str(source))['entities']
    sp=sorted((r for r in prior['BSP_members']if r['map_category']!='mp-path'),key=lambda r:r['fs_key'])
    def entities(j):
        rec=sp[j];l=rec['entity_lump']
        with zipfile.ZipFile(Path(sys.argv[2])/rec['archive']) as z:blob=z.read(rec['member'])
        assert digest(blob)==rec['sha256']
        raw=blob[l['offset']:l['offset']+l['bytes']]
        assert digest(raw)==l['sha256']
        for pairs in parse(raw):
            fields={}
            for k,v in pairs:fields.setdefault(k.lower(),v)
            yield fields
    rec=sp[12]
    assert rec['fs_key'].lower()=='maps/pathfinder.bsp'
    with zipfile.ZipFile(Path(sys.argv[2])/rec['archive']) as z:blob=z.read(rec['member'])
    assert digest(blob)==rec['sha256']
    size,offset=struct.unpack_from('<II',blob,8+27*8)
    assert not size%48 and offset+size<=len(blob)
    result=[]
    for row,e in enumerate(entities(12)):
        if e.get('classname')!='script_brushmodel' or not int(e.get('spawnflags','0'))&1:continue
        model=int(e['model'][1:])
        assert 0<model<size//48 and not e.get('angles') and not e.get('angle')
        ranges=struct.unpack_from('<6I',blob,offset+48*model+24)
        result.append([row,model,ranges[3],ranges[5]])
    return result
geometry=dynamic_inputs()
assert geometry==[[271,26,0,1],[2044,62,0,1],[2059,65,1,0]]
cm=(source.parent/'qcommon/cm_cod1_path_sight.inc').read_bytes()
assert b'v59_model_brush_range(codWorld,model,&first,&count,&surfaces)||surfaces)return qfalse;' in cm
assert b'CM_Cod1PathBrushSight(' in (source.parent/'server/sv_cod1_path_sight.inc').read_bytes()
assert build['observed']['accepted_pairs']==3 and build['observed']['mixed_pairs']==189
assert build['observed']['identity_drifts']==76 and build['observed']['no_live']==6
import struct
assert [n for n,l in enumerate(lines,1) if l.startswith('[E0589 ')]==[1993,1994,1995,1996]
assert lines[1992].startswith('[E0589 sight] slot=420 generation=2 model=65 type=4 contents=1 status=-2 s=')
assert lines[1993]=='[E0589 edge] after slot=420 from=27 to=930 done=11513 hits=16 result=-1 current=1'
assert lines[1994]=='[E0589 scan] phase=2 status=-4 rows=536 nodes=1057 links=5655 done=11513 hits=16 tick=1150'
assert lines[1995]=='[E0589 graph] phase=3'
line=next(l for l in lines if l.startswith('[E0589 sight]'))
def point_words(name):
 m=re.search(r' '+name+r'=([a-f0-9]{8},[a-f0-9]{8},[a-f0-9]{8})',line)
 assert m
 return struct.pack('<3I',*(int(v,16) for v in m[1].split(',')))
se=point_words('s')+point_words('e')
assert point_words('o')==bytes(12)==point_words('a')
assert hashlib.sha256(se).hexdigest()=='083bd125aa76ba4894e8f12803db053e8a642a266b2d3404bdbb82b3e0d27900'
assert b'COD1_SPATIAL_UNAVAILABLE = -2' in (source/'cod1_spatial.h').read_bytes()
assert b'C1DP_TRACE_FAILED=-4' in (source/'g_cod1_dynamic_path_core.h').read_bytes()
assert build['observed']['ordinary_candidate']==build['source']['before']
before_scan=json.loads(Path('docs/optimization/native-game-runtime/evidence/iteration-0586/ENTRY.json').read_bytes())
assert before_scan['effect']['stage']=='native scan' and before_scan['candidate_set']==build['source']['before']
query=dict(slot=420,generation=2,model=65,contents=1,service_status=-2,source_node=27,target_node=930,
           graph_current=True,query_index=11514,completed=11513,hits_before=16,scan_status=-4,owner_rows=536,
           game_time=1150,position_angles_zero=True,input_sha256=hashlib.sha256(se).hexdigest())
effect=dict(root_effect_observed=False,root_attempted=False,actor_prefix_returned=True,
    prepared_bsp_fields=288,composed_owners_refused=True,late_scan_summary=False,
    inner_site_unmeasured=False,static_bsp_callback_incompatible=False,
    stage='native scan',dynamic_bsp_row_model_surfaces_brushes=geometry,selected_model_unobserved=False,first_refusal=query,observers_excluded=True,
    surface_contract_incompatible=True,connectpaths_reached=False,
    previous_refusal_in_main=previous['effect']['connectpaths_pc'],accepted_transition=False)
result=dict(experiment='E0589',status='EXCLUDED_INITIAL_SCAN_MODEL_65_SIGHT_UNAVAILABLE',source_head=r['source_head'],
    active_src=r['production_src_tree'],candidate_set=build['source']['after'],runtime_inputs=inputs,
    game_module_observed_in_process=True,cgame_module_observed='cgamex86.dll' in modules or 'cgamex86.dll' in loaded,markers=markers,
    resource_ordinals=admitted,
    steps=steps,nav=nav,entity_hooks=99,graph=dict(nodes=1057,links=5655,begin_refs=8),effect=effect,scope="Disposable observation. Target 420.2 model 65 received UNAVAILABLE during the third owner scan. No entry into main or campaign acceptance.",
    unchanged_and_reaped={k:r[k] for k in keys},stop=r['termination_reason'],private_artifact_hashes={
    'console':pin('profile/main/console.log'),'supervisor':pin('report.json'),'inventory_output':pin('../../native-game-runtime/iteration-0587/plan.txt')})
(w/'ENTRY.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
print(markers[-1],result['cgame_module_observed'])
