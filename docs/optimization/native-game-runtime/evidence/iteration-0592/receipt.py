"""Extract only scoped observations and exact file pins from a private run."""
import hashlib,json,sys
from pathlib import Path
w=Path('build/native-game-runtime/iteration-0592')
root=Path(sys.argv[1])
r=json.loads((root/'report.json').read_bytes())
def pin(name):
    data=(root/name).read_bytes()
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
build=json.loads((w/'BUILD_INPUTS.json').read_bytes())
assert r['experiment']=='E0594' and r['source_head']==build['parent']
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
    "[GSC R77] started at game time 1150ms")]
assert steps==sorted(steps) and steps[-1]>steps[-2]+13
assert not any('pre-player graph refused' in line or 'runtime preparation failed:' in line for line in lines)
assert 'cgamex86.dll' not in loaded and modules['cgamex86.dll']==inputs['cgamex86.dll']['sha256']
assert modules['qagamex86.dll']==inputs['qagamex86.dll']['sha256'] and modules['uix86.dll']==inputs['uix86.dll']['sha256']
assert sum(l.startswith('CL_InitCGame:') for l in lines)==1
assert all(m['owner']==snap[1]['owner'] for m in snap[1:-1])
laterModules=[{v['module']:v['sha256'] for v in m['loaded_modules']['modules']} for m in snap[2:-1]]
assert laterModules and all(q.get('cgamex86.dll')==inputs['cgamex86.dll']['sha256'] and
                           q.get('qagamex86.dll')==inputs['qagamex86.dll']['sha256'] for q in laterModules)
loaded=laterModules[-1]
assert r['command'][-5:]==['+set','g_cod1OptNavProfile','1','+spmap','pathfinder']
assert not any('actor prefix hook collection exceeds' in line for line in lines)

assert not any('field=health slot=0' in line for line in lines)
import zipfile
assets=Path(sys.argv[2])
with zipfile.ZipFile(assets/'pak4.pk3') as z:
    gsc={k:z.read(k) for k in ('maps/pathfinder.gsc','maps/_load.gsc')}
pins={k:hashlib.sha256(v).hexdigest()for k,v in gsc.items()}
assert pins=={'maps/pathfinder.gsc':'7d42c29df4d94e5801984a5c0bf31f039bf31c03145d6e120b21a4164a36a984',
              'maps/_load.gsc':'b80902856e2e266fc7eecb9b7f5edcf2a7e3f0ed1ec3d22def8f454157e2daff'}
assert gsc['maps/pathfinder.gsc'].splitlines()[2].strip()==b'maps\\_load::main();'
loader=gsc['maps/_load.gsc'].splitlines()
assert b'star (4 + randomint(4))' in loader[3] and b'level.player.health' in loader[50]
def star(n):
    padding=[' '*9]*3
    return padding+[' '*(n-i-1)+'*'*(2*i+1)for i in list(range(n))+list(range(n-2,-1,-1))]+padding
late=[(i+1,re.fullmatch(r'\[Campaign\] late owners=(\d+) dynamic=(\d+) links=(\d+) traces=(\d+) blocked=(\d+) tick=(\d+)',l)) for i,l in enumerate(lines) if l.startswith('[Campaign] late owners=')]
assert len(late)==1 and late[0][1] and late[0][0]==steps[-2]+1
pos=late[0][0]
late_fields=tuple(map(int,late[0][1].groups()))
sizes=[n for n in range(4,8) if lines[pos:pos+len(star(n))]==star(n)]
assert len(sizes)==1 and pos+len(star(sizes[0]))<steps[-1]
effect=dict(root_effect_observed=True,loader_star_size=sizes[0],first_line=pos+1,last_line=pos+len(star(sizes[0])),root_returned=False,
    map_specific_sequence_after_loader=False,accepted_transition=False,archives=pins)
assert b'level.script: ' in loader[59] and b'maps\\_loadout::give_loadout' in loader[66]
with zipfile.ZipFile(assets/'pak4.pk3') as z:
    body=z.read('maps/_loadout.gsc')
pins['maps/_loadout.gsc']=hashlib.sha256(body).hexdigest()
assert pins['maps/_loadout.gsc']=='240f478ad8f19204fec71b93d90abea1897134c5383225b3212fcbc0e75fc19b'
program=body.splitlines()
assert b'level.script == "pathfinder"' in program[47] and b'thread setup_american' in program[51]
assert b'setViewmodel' in program[647] and b'xmodel/viewmodel_hands_us' in program[647]
marker=one('level.script: pathfinder')
assert effect['last_line']<marker<steps[-1]
effect.update(loader_map_marker=marker,loader_passed_health_assignment=True,loadout_thread_entered=True)
assert b'maps\\_window::main' in loader[72]
with zipfile.ZipFile(assets/'pak4.pk3') as z:
    body=z.read('maps/_window.gsc')
pins['maps/_window.gsc']=hashlib.sha256(body).hexdigest()
assert pins['maps/_window.gsc']=='e2ad800a53af9c68114d9655020372f9b076bf4cedda6b557fd8dbac7418de2b'
window=body.splitlines()
assert b'getentarray("window","targetname")' in window[3] and b'windows[i] thread window(' in window[11]
assert not any('setViewmodel' in line and 'failed' in line for line in lines)
effect.update(window_entry_observed=True,loader_passed_loadout=True)
assert b'thread maps\\_window::main();' in loader[72]
assert b'maps\\_sounds::main();' in loader[74]
assert b'thread maps\\_introscreen::main();' in loader[77]
with zipfile.ZipFile(assets/'pak4.pk3') as z:
    body=z.read('maps/_introscreen.gsc')
pins['maps/_introscreen.gsc']=hashlib.sha256(body).hexdigest()
assert pins['maps/_introscreen.gsc']=='cc7956081280f043ced2a146f3c561df7b6ce76942b813460b786bd46d4e221f'
intro=body.splitlines()
assert b'level.script == "pathfinder"' in intro[15] and b'precacheString(' in intro[17]
assert not any('array COW container capacity' in l or 'array container limit' in l for l in lines[:steps[-1]-1])
effect.update(window_dispatch_returned=True,sounds_call_passed=True,intro_child_entered=True,intro_precache_calls_passed=3,client_intro_display_unverified=True)
fx_failure='CoD1 SCRIPT_FX_R115: definition refused fx/impacts/glass_shatter2.efx: line 61: unsupported script model emitter composition [}]'
fx_observed=[i for i,line in enumerate(lines,1) if line==fx_failure]
assert fx_observed==[2137]
effect.update(client_fx_diagnostic=fx_observed[0])
assert all(b'precacheString(' in intro[k] for k in (17,18,19))
assert b'introscreen(' in intro[20] and b'wait 0.1;' in intro[203]
assert not any("precacheString" in line and "failed:" in line for line in lines)
assert b'getentarray ("script_model","classname")' in loader[104]
assert b'isdefined (models[i].model)' in loader[128]

import runpy
ev=Path('docs/optimization/native-game-runtime/evidence')
source=ev/'iteration-0036/campaign_census.py'
prior=json.loads((source.parent/'campaign-module-metadata.json').read_bytes())
assert hashlib.sha256(source.read_bytes().replace(b'\r\n',b'\n')).hexdigest()==prior['generator_sha256']
parse=runpy.run_path(str(source))['entities']
rec,=[r for r in prior['BSP_members']if r['fs_key']=='maps/pathfinder.bsp']
l=rec['entity_lump']
with zipfile.ZipFile(assets/rec['archive']) as z:blob=z.read(rec['member'])
assert hashlib.sha256(blob).hexdigest()==rec['sha256']
raw=blob[l['offset']:l['offset']+l['bytes']]
assert hashlib.sha256(raw).hexdigest()==l['sha256']
fields=[]
for pairs in parse(raw):
    row={}
    for k,v in pairs:row.setdefault(k.lower(),v)
    fields.append(row)
models=[v for v in fields if v.get('classname')=='script_model']
fx=[v for v in models if 'script_fxid'in v]
assert len(models)==72 and all('model'in v for v in models)
assert len(fx)==48 and not any('script_fxcommand'in v for v in fx)
with zipfile.ZipFile(assets/'pak4.pk3') as z:fxscript=z.read('maps/_fx.gsc')
pins['maps/_fx.gsc']=hashlib.sha256(fxscript).hexdigest()
assert pins['maps/_fx.gsc']=='770bca038f9966d7511c5623aafd7fea24846d91416fbfa9bf327e9e01b6a141'
assert b'self.script_fxcommand' in fxscript.splitlines()[238] and b'return;' in fxscript.splitlines()[245]
effect.update(model_collection_passed=True,bsp_models=dict(map=rec['sha256'],records=72,fx_without_command=48,execution_count_unmeasured=True))
assert b'thread infinite_panzerfaust_think();' in loader[144]
assert b'infinite_panzerfaust_think()' in loader[1316]
assert b'println("no infinite panzerfausts found");' in loader[1321]
child,=[n for n,l in enumerate(lines,1) if l.strip()=='no infinite panzerfausts found']
assert marker<child<steps[-1]
effect.update(model_loop_passed=True,next_child_print=child,old_budget_refusal_absent=True)
assert not any('field=model slot=156' in line for line in lines)
assert b'ai = getaiarray();' in loader[149] and b'spawners = getspawnerarray();' in loader[319]
assert b'triggers = getentarray(spawner.targetname, "target");' in loader[325]
assert b'switch (trigger.classname)' in loader[329] and b'if (spawner.count)' in loader[335]
assert not any("budget exceeded" in line for line in lines)
assert sum(v.get("classname") in ("script_model","script_brushmodel") and "script_exploder" in v for v in fields)==45
prepared,=[n for n,l in enumerate(lines,1) if l.strip()=='[Campaign] prepared 288 ordinary BSP script fields']
assert steps[-3]<prepared<steps[-2]
with zipfile.ZipFile(assets/'pak4.pk3') as z:decl=z.read('radiant/keys.txt')
pins['radiant/keys.txt']=hashlib.sha256(decl).hexdigest()
original=json.loads((ev/'iteration-0555/ORIGINAL.json').read_bytes())
assert pins['radiant/keys.txt']==original['locked_declarations_sha256']
declared={p[1].lower()for row in decl.decode('latin1').splitlines() if (p:=row.split('//')[0].split())}
assert len(declared)==113
declared-=set('target targetname radius count delay groupname export spawnflags script_noteworthy'.split())
from collections import Counter
classes=Counter()
for f in fields:classes[f['classname']]+=len(set(f)&declared)
assert sum(classes.values())==original['pathfinder_raw']==390
main={name:classes[name]for name in ('script_model','script_brushmodel','script_origin','trigger_multiple','misc_mg42')}
assert sorted(main.values())==[3,3,5,16,192] and sum(main.values())==219
effect.update(bsp_fields=dict(prepared=288,line=prepared,ordinary=219,spawn_sources=69,raw=390,corresponding_class_totals=main,per_record_publication_traced=False))
assert b'isdefined (ents[i].script_exploder)' in loader[206] and b'ents[i].model' in loader[208]
assert sum(f.get('classname')=='script_brushmodel' and 'script_exploder' in f for f in fields)==11
assert sum(f.get('classname')=='script_model' and 'script_exploder' in f for f in fields)==34
chat=[v for v in fields if v.get('targetname')=='friendly_chat']
assert len(chat)==2 and {t['model'] for t in chat}=={'*17','*44'}
assert all(v['classname']=='trigger_multiple' and v.get('script_animname') and not v.get('target') for v in chat)
assert b'friendly_chat' in loader[297] and b'trigger.script_animname' in loader[953]
assert b"doesn't have a script_animname" in loader[954]
missing=[n for n,l in enumerate(lines,1) if 'Friendly_chat trigger at origin' in l and "doesn't have a script_animname" in l]
assert not missing
assert b'script_brushmodel' in loader[199] and b'script_model' in loader[200]
exploders=[f for f in fields if f.get('classname')=='script_brushmodel'and 'script_exploder' in f]
assigned=Counter(e.get('targetname','')for e in exploders)
assert assigned=={'exploder':4,'exploderchunk':4,'':3} and not any('spawnflags' in f for f in exploders)
assert sum(1 for f in models if 'script_exploder'in f and f.get('model')=='xmodel/fx' and not f.get('targetname'))==34
assert b'ents[i] hide();'in loader[213]and b'ents[i] notsolid();'in loader[214]
assert b'ents[i].spawnflags' in loader[222] and b'ents[i] connectpaths();' in loader[223]
assert not any("field=model slot=144" in line for line in lines)
previous_chat=json.loads((ev/'iteration-0554/ENTRY.json').read_bytes())['effect']['chat_triggers']
assert len(previous_chat['script_reports_missing'])==2
assert b'thread maps\\_load::friendly_chat(triggers[i]);' in loader[298]
assert b'getentarray (triggertype,"classname")'in loader[241]
assert b'getentarray(spawner.targetname, "target")' in loader[325]
assert b'trigger thread doAutoSpawn(spawner);' in loader[336]
assert b'spawner endon("death")' in loader[1405]
assert b'self waittill("trigger")' in loader[1409]
assert b'if (!spawner.count)' in loader[1410] and b'spawner doSpawn()' in loader[1414]
assert b'maps\\_personality::main();'in loader[345] and b'maps\\_spawner::main();'in loader[346]
prior_fields=json.loads((ev/'iteration-0560/BUILD_INPUTS.json').read_bytes())
assert prior_fields['source']['after']['sha256']=='24478a67a5b33acad8b9c9bb803dc36b76443ab36b0443f1aa05095df3cdccae'
bias_check=json.loads((ev/'iteration-0563/BUILD_INPUTS.json').read_bytes())
assert set(bias_check['source']['changes'])=={'src/game/gsc_host/g_cod1_actor_script_fields.inc','src/game/gsc_host/g_cod1_actor_registry.inc'}
effect.update(field_controls_iteration=560)
original_native=json.loads((w.parent/'iteration-0560/ORIGINAL.json').read_bytes())
assert original_native['pathfinder_pairs']['trigger_multiple']==10
effect.update(passed_model_read_at_line_209=True,
    passed_exploder_and_trigger_loops=True,exact_receiver_sequence_measured=False,
    chat_triggers=dict(authored_animname=2,previous_missing=2,script_reports_missing=missing,actual_session_component_reads=4,per_trigger_calls_measured=False),
    loader_class_switch_reached=True,ai_count_unmeasured=True,bsp_exploder_records=45,declared_trigger_pairs=10)

assert not any("field=classname slot=318" in line for line in lines)
assert prior_fields['observed']['dialogue']==4 and prior_fields['observed']['script_count_writes']==2
assert prior_fields['observed']['composed_count_transactions']==864 and prior_fields['observed']['legacy_rejections']==6
assert not any('[GSC R77] start failed: line 336:' in l for l in lines)
import re
admissions=[(index+1,int(m[1]),int(m[2])) for index,line in enumerate(lines) if (m:=re.search(r'current trigger_multiple thread slot=(\d+) generation=(\d+) stale rejected',line))]
root_triggers=admissions[10:];admissions=admissions[:10]
effect.update(loader_class_switch_passed=True,count_classifier_refused=False,trigger_receipts=admissions,
    trigger_event_delivery_verified=False,spawner_factory_executed_verified=False)

assert b'if (spawner.count)' in loader[335]
assert [s for _,s,_ in admissions]==[318,534,162,162,162,328,328,402,411,411]
assert [g for _,_,g in admissions]==[8]+[1]*9
assert marker<admissions[0][0] and admissions[-1][0]<steps[-1]
with zipfile.ZipFile(assets/'pak4.pk3') as z:spawner=z.read('maps/_spawner.gsc')
pins['maps/_spawner.gsc']=hashlib.sha256(spawner).hexdigest()
assert pins['maps/_spawner.gsc']=='4f7c2fc541e0505b3c904833335bb866fe4145720ac76db2553ffaba4e7480a3'
spawn=spawner.splitlines()
assert b'level thread spawn_think (ai[i]);' in spawn[48]
assert b'if (isdefined (spawned.script_radius))' in spawn[776]
assert b'spawned.goalradius = 512;' in spawn[779]
effect.update(passed_count=True,multiple_receivers=len(set(s for _,s,_ in admissions)),
    personality_entry_passed=True,spawner_spawn_think_action=True,goalradius_write_refused=False)

assert not any("line 780: native field write refused" in l for l in lines)
assert prior_fields['observed']['radius_cases']==758 and prior_fields['observed']['radius_scripts']==6
assert prior_fields['observed']['square_inf']==24

assert b'level thread killfriends_missionfail_think(ai[i]);' in spawn[49]
assert b'!isSentient (ai)' in spawn[1853] and b'!isalive (ai)' in spawn[1853]
assert b'isdefined (ai.script_noteworthy)' in spawn[1856]
effect.update(passed_spawn_think_default=True,live_goal_value_sampled=False,
    killfriends_think_entered=True,sentient_living_branch_reached=True,
    noteworthy_read_refused=False)
assert not any("line 1857: native field read refused" in l for l in lines)
assert prior_fields['observed']['text_read']==16936 and prior_fields['observed']['text_controlled_projection']==4234
stats=json.loads((w.parent/'iteration-0560/TEXT.json').read_bytes())
assert stats['sums']==[[172,40],[1678,413]]

actors=[v for v in fields if v.get('classname','').startswith('actor_')]
placed,=[v for v in actors if not int(v.get('spawnflags')or'0')&1]
assert 'export'in placed and 'script_noteworthy'not in placed
assert len(actors)==93 and sum('script_noteworthy'in v for v in actors)==6
assert b'spawners = getspawnerarray();' in spawn[52] and b'level thread spawn_prethink(spawners[i]);' in spawn[54]
effect.update(placed_actor_noteworthy_absent_bsp=True,spawner_noteworthy_present_bsp=6,individual_values_sampled=False)

assert b'spawn_prethink(spawner)' in spawn[599] and b'spawner waittill ("spawned", spawned)' in spawn[636]
assert any('92 typed spawners' in l for l in lines)
assert sum(len(set(v)&declared) for v in actors)==69
assert sum('script_health' in v for v in actors)==10
effect.update(passed_noteworthy_branch=True,spawner_array_loop_reached=True,
    spawner_task_limit=False,live_task_count_measured=False,
    spawner_declared_bsp_fields=69,spawner_script_health_bsp=10,spawner_field_transfer_verified_in_component=True,spawner_field_values_sampled_in_live_vm=False)
task_check=json.loads((ev/'iteration-0561/BUILD_INPUTS.json').read_bytes())
assert task_check['observed']['totals']['reuse']==600 and task_check['observed']['previous_entry_refused_141']
source_check=json.loads((ev/'iteration-0562/BUILD_INPUTS.json').read_bytes())
assert source_check['source']['before']==task_check['source']['after'] and source_check['source']['after']==bias_check['source']['before']
assert not any("line 55: task limit" in l for l in lines)

assert b'if (isdefined (spawner.script_health))' in spawn[604]
assert b'level._ai_health[spawner.script_health][array_size] = spawner;' in spawn[616]
assert b'randomint (level._ai_health[i].size)' in spawn[61] and b'[rnum].drophealth = true;' in spawn[62]
sources=[v for v in actors if int(v.get('spawnflags')or'0')&1]
key_counts=Counter(k for item in sources for k in set(item)&declared)
health_groups=Counter(int(item['script_health'])for item in sources if 'script_health' in item)
corpus=bias_check['observed']['declaration_source']
assert len(sources)==92 and sum(main.values())+sum(key_counts.values())==288
assert corpus['pathfinder']['keys']==key_counts
assert sorted(health_groups.values())==corpus['pathfinder']['health_group_sizes']==[1,2,2,2,3]
assert len(health_groups)==5 and min(health_groups)>0
assert bias_check['observed']['sparse_control']==2 and bias_check['observed']['sparse_cow_groups']==2
effect.update(spawner_data=dict(declared_keys=dict(sorted(key_counts.items())),group_count=5,group_sizes=sorted(health_groups.values()),
    grouping_code_reached=True,selected_sources_unobserved=True,rng_sequence_unobserved=True))
mission=gsc['maps/pathfinder.gsc'].splitlines()
assert b'maps\\_treadfx::main(' in mission[3] and b'maps\\pathfinder_anim::main();' in mission[4]
assert b'maps\\pathfinder_anim::props();' in mission[5] and b'maps\\pathfinder_fx::main();' in mission[6]
assert b'maps\\_truck::main();' in mission[7] and b'musicplay("datestamp");' in mission[8]
assert b'level.player.threatbias = -150;' in mission[10]

with zipfile.ZipFile(assets/'pak4.pk3') as z:utility=z.read('maps/_utility.gsc')
pins['maps/_utility.gsc']=hashlib.sha256(utility).hexdigest()
assert pins['maps/_utility.gsc']=='ce4816bfbcfe2bf9d34e4994b208971624221e9ce7bd696e8a582e8f3ae37e27'
assert b'println ("Loading Characters: None!");' in utility.splitlines()[1042]
friends,=[i for i,l in enumerate(lines,1) if l.strip()=='Loading Characters: None!']
assert admissions[-1][0]<friends<steps[-1]
effect.update(load_friendlies_no_saved_count=friends)
assert not any("line 11: native field write refused" in l for l in lines)
assert bias_check['observed']['bias_values']==960 and bias_check['observed']['bias_connection_retirement']==2
effect.update(spawner_entry_returned=True,loader_returned=True,
    root_reached_music_call=True,player_threatbias_write_refused=False,live_readback_unmeasured=True)
assert b'precacheItem(' in mission[13] and b'precacheModel(' in mission[25]
assert b'set_ambient("before battle")' in mission[31]
assert b'setCullFog(0, 15000, .1, .1, .13, 0);' in mission[47]
assert b'level.hintPrint["press use"]["string"]' in mission[56]
fog=one('[GSC R77] fog logical=0ms transition=0ms near=0 far=15000 density=1 rgb=0.100000001,0.100000001,0.129999995')
assert friends<fog<steps[-1]
effect.update(root_fog=dict(mission_line=48,log_line=fog,marker=lines[fog-1].strip(),
    accepted_by_game=True,client_rendering_sampled=False),player_assignment_passed=True,
    root_precache_passed=True,ambient_request_passed=True)
refusals=Counter(l.split(': ')[-1].split(' [')[0] for l in lines if l.startswith('CoD1 SCRIPT_FX_R115: definition refused '))
music_errors=[n for n,l in enumerate(lines,1) if l.strip()=='CoD1 music: sound engine refused command']
effect.update(client_fx_refusals=dict(refusals),music_errors=music_errors,audible_music_confirmed=False)

array_check=json.loads((ev/'iteration-0565/BUILD_INPUTS.json').read_bytes())
census=json.loads((ev/'iteration-0564/BUILD_INPUTS.json').read_bytes())
prior_census=json.loads((ev/'iteration-0564/ENTRY.json').read_bytes())
assert census['source']['before']==bias_check['source']['after']
assert census['source']['after']==array_check['source']['before']==array_check['observed']['excluded_diagnostic']
assert bias_check['source']['after']==array_check['observed']['previous_ordinary']
assert prior_census['effect']['failure_counts']['live']==256
assert prior_census['effect']['root_fog']['marker']==effect['root_fog']['marker']
assert not any("R238 array COW container capacity E0566" in l for l in lines)
effect.update(physical_container_count=4352,previous_live_containers=256,previous_diagnostic_removed=True)

assert not any("R238 array COW container capacity" in l for l in lines)
with zipfile.ZipFile(assets/'pak5.pk3') as z:initial=z.read('animscripts/init.gsc')
pins['animscripts/init.gsc']=hashlib.sha256(initial).hexdigest()
assert pins['animscripts/init.gsc']=='29b7a46d29f5b052b3f21c194fb3a1beec1569ba376baf757631dd685d1479af'
assert b'self.anim_pose = "stand";' in initial.splitlines()[94]

assert not any("start failed: line 95: native field write refused" in l for l in lines)
effect.update(hint_group_cow_capacity=False,prior_hint_refusal_passed=True,
    init_field='anim_pose',init_value='stand',init_pc=1877,init_line=95,
    native_write_denied=False,init_receiver_slot_unmeasured=True)
pose_check=json.loads((ev/'iteration-0566/BUILD_INPUTS.json').read_bytes())
assert pose_check['source']['before']==array_check['source']['after']
assert pose_check['observed']['pose_comparisons']==1890 and pose_check['observed']['pose_denied']==450
assert rb'thread animscripts\look::lookThread();' in initial.splitlines()[115]
with zipfile.ZipFile(assets/'pak5.pk3') as z:look=z.read('animscripts/look.gsc')
pins['animscripts/look.gsc']=hashlib.sha256(look).hexdigest()
assert pins['animscripts/look.gsc']=='46bc655a0a035d47fd57ade91f27e8ac0f7e910c896ad8c17ea99a89e9e6bead'
assert b'setLookAtAnimNodes(' in look.splitlines()[17]
look_check=json.loads((ev/'iteration-0567/BUILD_INPUTS.json').read_bytes())
look_diag=json.loads((ev/'iteration-0567/ENTRY.json').read_bytes())
assert pose_check['source']['after']==look_check['observed']['ordinary_candidate']==look_check['source']['before']
assert look_diag['effect']['look_failure_stage']=='generic_transaction' and look_diag['effect']['look_counts']['dobj']==1
assert look_diag['effect']['root_fog']['marker']==effect['root_fog']['marker']
assert not any("E0569 g slot=" in l or "E0569 v slot=" in l for l in lines)

assert not any("start failed: line 18: actor look host refused" in l for l in lines)
assert rb'animscripts\weaponList::RefillClip()' in initial.splitlines()[118]
with zipfile.ZipFile(assets/'pak5.pk3') as z:field_script=z.read('animscripts/weaponList.gsc')
pins['animscripts/weaponList.gsc']=hashlib.sha256(field_script).hexdigest()
assert pins['animscripts/weaponList.gsc']=='aff8b276b2eb1205cd4f81fd46fe84c09b25cccc2a663dabf8eb853f123781a2'
assert b'self.model' in field_script.splitlines()[174]
effect.update(init_stand_passed=True,look_thread_entered=True,look_registration_refused=False,
    look_line=18,init_continuation=119,actor_model_script_line=175,visible_gaze_not_measured=True)

look_change=json.loads((ev/'iteration-0568/BUILD_INPUTS.json').read_bytes())
assert look_change['observed']['ordinary_candidate']==pose_check['source']['after']
assert look_change['source']['before']==look_check['source']['after']
assert look_change['observed']['per_build']['look']==64 and look_change['observed']['per_build']['server_rows']==72

model_owner=json.loads((ev/'iteration-0569/BUILD_INPUTS.json').read_bytes())
assert model_owner['source']['before']==look_change['source']['after']
assert model_owner['observed']['actor_model_reads']==1536 and model_owner['observed']['actor_model_original']['count']==768
assert model_owner['observed']['actor_model_script_reads']==4

assert not any("start failed: line 175: native field read refused" in l for l in lines)
effect.update(model_read_refused=False,actor_model_pc=6959,initial_call_pc=1897,
    diagnostic_removed=True,actor_model_read_passed=True)

assert b'stalingradspawn()' in mission[1367]
controller=[n for n,l in enumerate(lines,1) if l.strip()=='[Foley private] init rejected ActorControllerCurrent(o)']
assert sum(refusals.values())==14
effect.update(chess_spawn_line=1368,chess_pc=4215,returned_spawn_init=True)

clock_owner=json.loads((ev/'iteration-0570/BUILD_INPUTS.json').read_bytes())
assert not controller and not any('[Foley private] init rejected ' in l for l in lines)
prior_clock=json.loads((ev/'iteration-0569/ENTRY.json').read_bytes())
assert prior_clock['effect']['controller_begin_refused']
assert prior_clock['effect']['root_fog']['marker']==effect['root_fog']['marker']
assert clock_owner['source']['before']==model_owner['source']['after']
assert clock_owner['observed']['retail']==180 and clock_owner['observed']['per_build']['timers']==40
effect.update(controller_begin_refused=False,controller_entered=True,postinit_entity_stores_reached=True,
    peer_inheritance_returned=True,peer_history_transfers_unmeasured=True,clock_live_bytes_unmeasured=True)

order_owner=json.loads((ev/'iteration-0571/BUILD_INPUTS.json').read_bytes())
prior_scan=json.loads((ev/'iteration-0570/ENTRY.json').read_bytes())
assert prior_scan['effect']['native_perception_entered'] and prior_scan['effect']['peer_inheritance_returned']
assert order_owner['source']['before']==clock_owner['source']['after']
assert order_owner['observed']['original']['ranked']==22452 and order_owner['observed']['players']==688
assert not any("hostile perception6A2B0 remains unsupported" in l for l in lines)
effect.update(native_perception_entered=True,first_opponent_seen_in_scan=True,order_gate_passed=True)

sight_owner=json.loads((ev/'iteration-0572/BUILD_INPUTS.json').read_bytes())
prior_sight=json.loads((ev/'iteration-0571/ENTRY.json').read_bytes())
assert prior_sight['effect']['ordered_observer']==536 and prior_sight['effect']['ordered_player']==0
assert prior_sight['effect']['visibility_not_executed'] and prior_sight['effect']['checked_game_time']==1150
assert sight_owner['source']['before']==order_owner['source']['after']
assert sight_owner['observed']['retail']==2432 and sight_owner['observed']['negatives']==92
assert not any("native6A2B0 eye query required" in l for l in lines)
effect.update(ordered_observer=536,ordered_player=0,ordered_sentient=1,ordered_count=1,checked_game_time=1150)

rank_owner=json.loads((ev/'iteration-0573/BUILD_INPUTS.json').read_bytes())
prior_rank=json.loads((ev/'iteration-0572/ENTRY.json').read_bytes())
assert prior_rank['effect']['visibility_scan_returned'] and prior_rank['effect']['ranking_not_executed']
assert rank_owner['source']['before']==sight_owner['source']['after']
assert rank_owner['observed']['retail']['ranked']==4116 and rank_owner['observed']['retail']['selected']==2136
assert not any("hostile ranking6B6B0 remains unsupported" in l for l in lines)
effect.update(visibility_scan_returned=True,threat_scan_entered=True,prior_hostile_ranking_refusal_removed=True,live_row_unmeasured=True,live_rank_unmeasured=True)
def chess_targets():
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
    rows=list(entities(12))
    assert [(i,x['classname']) for i,x in enumerate(rows) if x.get('targetname')=='parachute friend']==[(81,'actor_ally_airborne_carbine_82nd')]
    assert [(i,x['classname']) for i,x in enumerate(rows) if x.get('targetname')==rows[81]['target']]==[(80,'node_scripted')]
    assert [(i,r['classname'],r['targetname']) for i,r in enumerate(rows) if r.get('targetname') in ('radio','radio music')]==[(67,'script_origin','radio music'),(74,'script_origin','radio')]
    assert [(i,r['model']) for i,r in enumerate(rows) if r.get('classname')=='script_brushmodel' and int(r.get('spawnflags','0'))&1]==[(271,'*26'),(2044,'*62'),(2059,'*65')]
    assert [(i,r['classname'],r['model']) for i,r in enumerate(rows) if r.get('targetname')=='blocker adder']==[(2061,'trigger_multiple','*67')]
    assert [(i,r['classname'],r['model'],r['spawnflags']) for i,r in enumerate(rows) if r.get('targetname')==rows[2061]['target']]==[(2059,'script_brushmodel','*65','1')]
    assert [(i,r['classname'])for i,r in enumerate(rows) if r.get('targetname')=='legbag']==[(468,'script_model')]
    assert [(i,r['classname'])for i,r in enumerate(rows) if r.get('targetname')=='start_wave']==[(93,'trigger_multiple')]
    assert [(i,r['classname'])for i,r in enumerate(rows) if r.get('targetname')=='secret mg42']==[(1934,'misc_mg42')]
    # Follow the script model branch in the authored target chain.
    assert [(i,r['classname']) for i,r in enumerate(rows) if r.get('script_noteworthy')=='flare triggers']==[(i,'trigger_use') for i in [84,1268,1269,1270,1271,1412]]
    ordered=[];nextName='flare'
    while nextName:
        receivers=[(i,r) for i,r in enumerate(rows) if r.get('targetname')==nextName and r['classname']!='trigger_use']
        if not receivers:break
        assert len(receivers)==1
        i,r=receivers[0];assert i not in ordered and r['classname']=='script_model'
        ordered.append(i);nextName=r.get('target')
    assert ordered==[85,1264,1411,1265,1266,1267]
    assert [i for i,r in enumerate(rows) if r.get('script_noteworthy')=='beacon']==[1411]
    assert [(i,r['classname']) for i,r in enumerate(rows) if r.get('script_noteworthy')=='press use']==[(1543,'trigger_multiple')]
    assert [(i,r['classname'],r['model']) for i,r in enumerate(rows) if r.get('targetname')=='flare']==[(85,'script_model','xmodel/temp')]
    assert [i for i,r in enumerate(rows) if r.get('script_noteworthy')=='flare']==[85,1264,1265,1266,1267]
    assert [(i,r['classname'],r['model']) for i,r in enumerate(rows) if r.get('targetname')=='hanging clip']==[(6,'script_brushmodel','*2')]
    assert [(i,r['classname'])for i,r in enumerate(rows) if r.get('targetname')=='chess']==[(90,'node_scripted')]
    targets=[(i,r['classname'].split('_')[0])for i,r in enumerate(rows) if r.get('targetname')==rows[90]['target']]
    assert targets==[(87,'trigger'),(88,'actor'),(1258,'actor')]
    return [i for i,f in targets if f=='actor']
assert b'isalive (guy[i])' in mission[1368] and b'break' in mission[1369]
assert b'allowdeath' in mission[1389] and b'.health = 1;' in mission[1390]
assert b'spawn ("script_model"' in mission[1396] and b'spawn ("script_model"' in mission[1401]
assert b'gettagorigin ("TAG_crate")' in mission[1404] and b'gettagangles ("TAG_crate")' in mission[1405]
assert not any("spawn native6BA60 " in l for l in lines)
effect.update(chess_source_members=chess_targets(),chess_spawn_loop_returned=True,threat_scan_returned=True,
    spawn_publication_inferred_from_script=True,spawn_count_stores_not_sampled=True,
    live_enemy_selection_unmeasured=True,placed_script_models_reached=True)
typed=json.loads((ev/'iteration-0576/BUILD_INPUTS.json').read_bytes())
tag_owner=json.loads((ev/'iteration-0574/BUILD_INPUTS.json').read_bytes())
prior_tag=json.loads((ev/'iteration-0573/ENTRY.json').read_bytes())
assert tag_owner['source']['before']==rank_owner['source']['after']
assert prior_tag['effect']['script_tag_origin_refused'] and prior_tag['effect']['first_script_model_tag_pc']==4238
assert tag_owner['observed']['original']['rows']==2048 and tag_owner['observed']['totals']['sessions']==128
observer=json.loads((ev/'iteration-0575/ENTRY.json').read_bytes())
prior_observer=json.loads((ev/'iteration-0575/BUILD_INPUTS.json').read_bytes())
assert observer['effect']['model_validation_on_actor'] and observer['effect']['tag_returns_before_failure']==0
assert prior_observer['observed']['diagnostic_only'] and prior_observer['source']['before']==tag_owner['source']['after']
assert prior_observer['source']['after']==typed['source']['before'] and typed['observed']['ordinary_candidate']==tag_owner['source']['after']
assert typed['observed']['generation_changes']==136 and typed['observed']['stale_rejections']==136
assert not any("E0577 m101" in l or "E0577 i" in l for l in lines)
assert b'chess_node' in mission[1396] and b'chessgame_animnode' in mission[1397]
assert b'chessgame_animrig' in mission[1402] and b'animname' in mission[1403]
assert b'UseAnimTree' in mission[1406] and b'level.scr_animtree' in mission[1406]
assert not any("start failed: line 1405: actor look host" in l or "start failed: line 1406: actor look host" in l for l in lines)
effect.update(script_model_tag_origin_returned=True,script_model_tag_angles_returned=True,
    script_model_tag_assignments_inferred_from_execution=True,script_model_live_coordinates_unmeasured=True)
assert music_errors==[2184]
assert len([l for l in lines if l.startswith('CoD1 SCRIPT_FX_R115: definition refused ')])==14
assert not any("start failed: line 18: actor look host refused" in l for l in lines)
effect.update(look_dispatch_by_method=True,first_look_refusal_absent=True,first_look_receiver_unmeasured=True,
              prior_observer_excluded=True)
with zipfile.ZipFile(assets/'pak4.pk3') as z:anim=z.read('maps/_anim.gsc')
pins['maps/_anim.gsc']=hashlib.sha256(anim).hexdigest()
assert pins['maps/_anim.gsc']=='47ff164b8e5e3f65100129fd904058434bca13ec10eabc2f0216f5de07e879b7'
assert b'animscripted( "looping anim"' in anim.splitlines()[138]
assert b'thread chess (' in mission[68] and b'thread objectives()' in mission[70]
assert b'thread hanging_treeguy()' in mission[1203] and b'thread anim_loop' in mission[1198]
assert b'level thread chess_think(' in mission[1408] and b'guy[0] thread anim_loop' in mission[1477]
assert b'println ("^c 1")' in mission[1478] and b'waittill' in mission[1479]
assert b'anim_single' in mission[982] and b'thread anim_loop' in mission[983]
assert b'maps\\_anim::anim_loop' in mission[2429]
prior_prefix=json.loads((ev/'iteration-0576/ENTRY.json').read_bytes())
assert prior_prefix['effect']['scripted_prefix_denied'] and prior_prefix['effect']['scripted_prefix_pc']==10607
prefix_owner=json.loads((ev/'iteration-0577/BUILD_INPUTS.json').read_bytes())
parts_owner=json.loads((ev/'iteration-0578/BUILD_INPUTS.json').read_bytes())
assert prefix_owner['source']['after']==parts_owner['source']['before']
brush_owner=json.loads((ev/'iteration-0579/BUILD_INPUTS.json').read_bytes())
assert parts_owner['source']['after']==brush_owner['source']['before']
placed_owner=json.loads((ev/'iteration-0582/BUILD_INPUTS.json').read_bytes())
binding_owner=json.loads((ev/'iteration-0581/BUILD_INPUTS.json').read_bytes())
assert binding_owner['source']['after']==placed_owner['source']['before']
assert placed_owner['observed']['birth_success']==4 and placed_owner['observed']['unowned_refused']==4
assert placed_owner['observed']['static_drop_order_checked'] and placed_owner['observed']['resumed_visible']==12
diag_binding=json.loads((ev/'iteration-0580/BUILD_INPUTS.json').read_bytes())
assert brush_owner['source']['after']==diag_binding['source']['before']==binding_owner['observed']['ordinary_candidate']
assert diag_binding['source']['after']==binding_owner['source']['before']
assert binding_owner['observed']['fresh_success']==16 and binding_owner['observed']['fresh_denied']==116
assert not any('[E0582 ' in l for l in lines)
assert diag_binding['observed']['diagnostic_only'] and diag_binding['observed']['binding_denials']==44 and diag_binding['observed']['record_denials']==19
assert typed['source']['after']==prefix_owner['source']['before'] and prefix_owner['observed']['first_commits']==32
assert prefix_owner['observed']['queue_denials']==4 and prefix_owner['observed']['prior_tokens_denied']==71
with zipfile.ZipFile(assets/'pak5.pk3') as z:scripted=z.read('animscripts/scripted.gsc')
pins['animscripts/scripted.gsc']=hashlib.sha256(scripted).hexdigest()
assert pins['animscripts/scripted.gsc']=='f5142905752de4f837297e30142cfdb2f0439477ecf37fd4aa686564fd5b6558'
assert b'init(notifyName' in scripted.splitlines()[37] and b'self.codeScripted' in scripted.splitlines()[56]
after_fog=[(i+1,l.strip()) for i,l in enumerate(lines) if i+1>fog and i+1<steps[-1]]
prefixes=[]
for i,l in after_fog:
    m=re.fullmatch(r'\[Foley private\] original scripted init returned slot=(\d+) gen=(\d+) ordinal=(\d+) admitted=(\d+) argc=(\d+)',l)
    if m:prefixes.append([i]+[int(x) for x in m.groups()])
chess_print=[i for i,l in after_fog if l=='^c 1']
effect.update(use_anim_tree_return_inferred=True,script_model_live_tree_unmeasured=True,
              chess_first_loop_inferred=True,chess_first_print=chess_print,prefix_receipts=prefixes)
with zipfile.ZipFile(assets/'pak4.pk3') as z:animset=z.read('maps/pathfinder_anim.gsc')
pins['maps/pathfinder_anim.gsc']=hashlib.sha256(animset).hexdigest()
assert pins['maps/pathfinder_anim.gsc']=='758311517645a5d7906b5299d10a84525d9119a067e7aa46b3a8bc516c9c6fd1'
assert b'spawners[0].animname = "sit"' in mission[1356] and b'spawners[1].animname = "stand"' in mission[1357]
def chess_clip_map():
    entries={}
    for role,position,base in [('stand',32,919),('sit',54,928)]:
        for index,name in enumerate(('thinkidle','thinktwitch')):
            clip=f'chess_{role}guy_{name}'
            code=animset.splitlines()[position-1+index]
            assert f'["{role}"]["idle"][{index}]'.encode() in code and b'%'+clip.encode()+b')' in code
            word=base-index
            key=f'[377 locomotion resource] ordinal={word} name={clip} '
            marker,=[i for i,l in enumerate(lines,1) if l.startswith(key)]
            assert marker<fog
            entries[word]=dict(role=role,variant=index,resource_line=marker)
    return entries
chess_clips=chess_clip_map()
assert len(prefixes)>=2 and len(chess_print)==1
assert fog<prefixes[0][0]<prefixes[1][0]<chess_print[0]<steps[-1]
assert [item[1:3] for item in prefixes[:2]]==[[536,50],[537,1]]
assert all(item[4:]==[1,4] for item in prefixes[:2])
assert [chess_clips[row[3]]['role'] for row in prefixes[:2]]==['sit','stand']
assert b'waittillmatch ("looping anim", "end")' in anim.splitlines()[166]
assert not any("line 139: native scripted prefix refused" in l for l in lines)
assert b'spawn ("script_model"' in mission[1176] and b'spawn AssignAnimTree();' in mission[1179]
assert b'self UseAnimTree(' in mission[1169] and rb'spawn character\_utility::new();' in mission[1182]
with zipfile.ZipFile(assets/'pak5.pk3') as z:appearance=z.read('character/_utility.gsc')
pins['character/_utility.gsc']=hashlib.sha256(appearance).hexdigest()
assert pins['character/_utility.gsc']=='1733b3a946462fd8adfca48206873f793d015fb0e9737c39d8d5f1d0a2874a40'
assert b'self detachAll();' in appearance.splitlines()[28]
effect.update(chess_clips=chess_clips,scripted_prefix_returned=2,scripted_main_verified=False,
              live_record_unmeasured=True,live_scripted_playback_unmeasured=True,
              objectives_thread_entered=True,tree_guy_script_model_created=True,tree_guy_tree_call_passed=True)
assert root_triggers and root_triggers[0][1:]==(215,1) and chess_print[0]<root_triggers[0][0]<steps[-1]
effect.update(root_trigger_receipts=root_triggers,root_trigger_event_completion_verified=False)

assert parts_owner['observed']['server_bones']==98 and parts_owner['observed']['original_rows']==2256
assert diag_binding['observed']['brush_rows']==48 and brush_owner['observed']['server_matrix_queries']==28200
assert brush_owner['observed']['server_stale']==2100 and diag_binding['observed']['brush_denials']==33
with zipfile.ZipFile(assets/'pak5.pk3') as z:wardrobe=z.read('character/Airborne_scripted_pathfinder.gsc')
pins['character/Airborne_scripted_pathfinder.gsc']=hashlib.sha256(wardrobe).hexdigest()
assert pins['character/Airborne_scripted_pathfinder.gsc']=='d2a0f20c6438cb7bf932e1f7a2d740098746ba666c5d6bb610b3337bc789bdf3'
assert b'setModelFromArray(' in wardrobe.splitlines()[3] and b'attachFromArray(' in wardrobe.splitlines()[4]
assert b'self attach(self.hatModel)' in wardrobe.splitlines()[6]
assert not any('line 29: native entity method refused:' in l for l in lines)

assert rb'spawn character\Airborne_scripted_pathfinder::main();' in mission[1184]
assert b'parachute = spawn ("script_model"' in mission[1187] and b'parachute setmodel' in mission[1190]
assert b'parachute AssignAnimTree();' in mission[1191] and b'"hanging clip"' in mission[1193]
assert b'clip linkto (spawn,"tag_origin",(0,0,0),(0,0,0))' in mission[1194]
effect.update(tree_guy_detach_all_passed=True,appearance_return_inferred_by_order=True,
    model_choices_and_pose_unmeasured=True,second_model_set_inferred=True,
    clip_link=dict(bsp_row=6,classname='script_brushmodel',inline_index=2,explicit_offsets=True,
                   parent_tag='tag_origin',verified_physical_binding=False))

prior_link=json.loads((ev/'iteration-0578/ENTRY.json').read_bytes())
assert prior_link['effect']['clip_link_refused'] and prior_link['effect']['clip_link_site']==4108
assert not any("line 1195: entity link refused" in l for l in lines)
assert b'guy[0] = spawn;' in mission[1196] and b'guy[1] = parachute;' in mission[1197]
assert b'thread anim_loop ( guy, "idle", undefined, undefined, node);' in mission[1198]
effect.update(clip_link_registered_inferred=True,clip_link_site=4108,clip_link_refused=False,
    brush_live_pose_unmeasured=True,client_appearance_unmeasured=True)
query_owner=json.loads((ev/'iteration-0583/BUILD_INPUTS.json').read_bytes())
prior_query=json.loads((ev/'iteration-0582/ENTRY.json').read_bytes())['effect']
assert prior_query['flare_query_refused'] and prior_query['flare_query_pc']==4077
assert placed_owner['source']['after']==query_owner['source']['before']
assert query_owner['observed']['original_calls']==1696 and query_owner['observed']['ambiguous']==215
assert query_owner['observed']['stability_rejected']==12 and query_owner['observed']['stability_recovered']==12
assert b'getentarray ("flare triggers","script_noteworthy")' in mission[1140]

prior_visibility=json.loads((ev/'iteration-0583/ENTRY.json').read_bytes())['effect']
assert prior_visibility['visibility_refused'] and prior_visibility['visibility_pc']==4667
visibility_build=json.loads((ev/'iteration-0584/BUILD_INPUTS.json').read_bytes())
assert query_owner['source']['after']==visibility_build['source']['before']
assert visibility_build['observed']['visibility_rejections']==27 and visibility_build['observed']['projected']==32

sound_owner=json.loads((ev/'iteration-0589/BUILD_INPUTS.json').read_bytes())
pause_movement=json.loads((ev/'iteration-0591/BUILD_INPUTS.json').read_bytes())
assert pause_movement['experiment']=='E0593'
assert sound_owner['source']['after']==pause_movement['observed']['ordinary']
assert pause_movement['source']['after']==build['source']['before']
surface_build=json.loads((ev/'iteration-0588/BUILD_INPUTS.json').read_bytes())
prior_sound=json.loads((ev/'iteration-0588/ENTRY.json').read_bytes())['effect']
assert prior_sound['loop_prepare_refused'] and prior_sound['loop_pc']==3550
assert surface_build['source']['after']==sound_owner['source']['before']
assert sound_owner['observed']['received']==8 and sound_owner['observed']['callback_drift']==60
assert sound_owner['observed']['old_rejections']==2 and sound_owner['observed']['v4_voice_channel']==3
bsp_owner=json.loads((ev/'iteration-0586/BUILD_INPUTS.json').read_bytes())
prior_scan=json.loads((ev/'iteration-0587/ENTRY.json').read_bytes())
assert bsp_owner['source']['after']==surface_build['observed']['ordinary_candidate']
assert prior_scan['candidate_set']==surface_build['source']['before']
assert prior_scan['effect']['first_refusal']['input_sha256']==surface_build['observed']['saved']['query']
assert surface_build['observed']['saved']['old_status']==-2 and surface_build['observed']['saved']['result']==0
assert surface_build['observed']['calls']==793 and surface_build['observed']['hits']==378
assert not any('E0589' in l for l in lines)
initial_owner=json.loads((ev/'iteration-0585/BUILD_INPUTS.json').read_bytes())
initial_denied=json.loads((ev/'iteration-0585/ENTRY.json').read_bytes())['effect']
assert visibility_build['source']['after']==initial_owner['source']['before']
assert initial_owner['source']['after']==bsp_owner['source']['before']
assert initial_denied['composed_owners_refused'] and initial_denied['static_bsp_callback_incompatible']
assert bsp_owner['observed']['accepted_pairs']==3 and bsp_owner['observed']['mixed_pairs']==189
assert bsp_owner['observed']['identity_drifts']==76 and bsp_owner['observed']['no_live']==6
assert bsp_owner['observed']['comparison_states']==35 and bsp_owner['observed']['calls']==300
assert bsp_owner['observed']['invalid_paths']==39 and bsp_owner['observed']['replaced_rejected']==10
prior_blocker=json.loads((ev/'iteration-0584/ENTRY.json').read_bytes())['effect']
assert prior_blocker['connectpaths_refused'] and prior_blocker['connectpaths_pc']==3502
assert late_fields==(536,3,5655,16965,20,1150)
assert late_fields[1]*late_fields[2]==late_fields[3]
effect.update(late_scan=dict(line=pos,rows=late_fields[0],dynamic=late_fields[1],
              links=late_fields[2],queries=late_fields[3],blocked=late_fields[4],time=late_fields[5]),
              scan_committed=True,prior_query_index=11514,previous_failure_reached_only_in_diagnostic=True)
assert len(prefixes)>=2 and len(root_triggers)>=1
assert b'thread hanging_treeguy();' in mission[1203] and b'thread beacon_think(' in mission[1204]
assert b'beacon hide();' in mission[1115] and b'trigger maps\\_utility::triggerOff();' in mission[1117]
assert b'getKeyBinding("+activate")' in mission[1118] and b'trigger setHintString(' in mission[1119]
prior_beacon=json.loads((ev/'iteration-0580/ENTRY.json').read_bytes())
assert prior_beacon['effect']['binding_refused'] and prior_beacon['effect']['beacon_pc']==4061
record_errors=[i for i,l in enumerate(lines,1) if l.strip()=='ERROR: CoD script record lost its current owner']
shutdowns=[i for i,l in enumerate(lines,1) if l.startswith('----- Server Shutdown')]

assert b'flag_wait("legbag");' in mission[1121]
assert b'getent ("flare","targetname") thread flare_think();' in mission[1205]
assert not any("line 1119: getkeybinding query host refused:" in l for l in lines)

prior_flare=json.loads((ev/'iteration-0581/ENTRY.json').read_bytes())
assert prior_flare['effect']['flare_thread_refused'] and prior_flare['effect']['flare_thread_slot']==174
assert b'flare = self;' in mission[1138] and b'flare hide();' in mission[1158]
assert b'flare hide();' in mission[1163] and b'self hide();' in mission[1110]
assert b'array_thread (getentarray ("flare","script_noteworthy")' in mission[1208]
assert b'array_thread (getentarray ("beacon","script_noteworthy")' in mission[1209]
assert b'objective_add(0, "active",' in mission[1211] and b'objective_current(0);' in mission[1212]
assert not any("line 1206: R243 thread target authority refused:" in l for l in lines)
effect.update(hanging_thread_dispatched=True,beacon_think_entered=True,beacon_pc=4061,binding_query='+activate',
    binding_refused=False,binding_result_unmeasured=True,beacon_hint_inferred_by_order=True,
    beacon_hint_visible_unverified=True,flare_target_row=85,flare_target_script_model=True,
    flare_thread_refused=False,flare_thread_admitted_inferred=True,live_visibility_unobserved=True,
    subsequent_record_visit_errors=record_errors)
assert b'thread objectives();' in mission[70] and b'thread enemy_waves();' in mission[71]
assert b'getent ("press use", "script_noteworthy")' in mission[1214]
assert b'trigger waittill ("trigger")' in mission[1215]
effect.update(flare_chain_bsp=[85,1264,1411,1265,1266,1267],first_objective_inferred=True,
              first_objective_current_inferred=True,first_objective_visibility_unobserved=True,
              initial_objectives_wait_inferred=True,initial_press_trigger_row=1543)
assert not any("line 1141: getentarray collection host:" in l for l in lines)
assert b'enemy_waves ()' in mission[2193] and b'getent ("secret mg42","targetname")' in mission[2196]
assert b'hide();' in mission[2197] and b'trigger waittill ("trigger")' in mission[2199]
assert b'getent ("start_wave", "targetname")' in mission[2198]
effect.update(flare_triggers_bsp=[84,1268,1269,1270,1271,1412],flare_think_entered=True,
    flare_query_refused=False,flare_query_field='script_noteworthy',flare_group_live_size_unobserved=True,
    objective_source_row=468,enemy_waves_entered=True,visibility_slot_unmeasured=True,visibility_target_bsp=1934,
    visibility_effect_on_client_unobserved=True)

assert not any("line 2198: visibility native dispatch:" in l for l in lines)
assert b'thread airplanes_setup();' in mission[72] and b'thread plane_intro();' in mission[73]
assert b'airplanes = getentarray ("airplane","targetname")' in mission[452]
assert b'airplanes[i] hide();' in mission[454] and b'wait (0.05)' in mission[2313]
effect.update(visibility_refused=False,visibility_call_inferred=True,initial_waves_wait_inferred=True,
              waves_wait_target_bsp=93,visibility_of_target_unmeasured=True)
assert b'thread blocker_adder( getent ("blocker adder","targetname")' in mission[80]
assert b'blocker = getent (trigger.target,"targetname");' in mission[114]
assert b'blocker connectpaths();' in mission[115] and b'blocker hide();' in mission[116]
assert b'blocker notsolid();' in mission[117] and b'trigger waittill ("trigger");' in mission[118]
assert b'blocker solid();' in mission[119] and b'blocker disconnectpaths();' in mission[120]
effect.update(blocker_adder_entered=True,blocker_trigger_bsp=2061,blocker_bsp=2059,blocker_inline=65,
              blocker_live_slot_unobserved=True,plane_initial_wait_inferred=True)

assert not any("line 116: connectpaths refused" in l for l in lines)
assert b'level thread newFriends (getent ("new friend trigger","targetname"));' in mission[87]
assert b'level thread germanRadio (getent ("radio","targetname"));' in mission[89]
assert b'getent ("radio music","targetname") playloopsound (' in mission[90]
assert b'radio endon ("stop radio sound");' in mission[209]
assert b'radio playloopsound ("german_radio_pathfinder", "sounddone");' in mission[212]
assert b'radio waittill ("sounddone");' in mission[213]
assert b'println ("^3 setting up trigger..");' in mission[390]
friends_trigger,=[i for i,l in enumerate(lines,1) if l.strip()=='^3 setting up trigger..']
assert root_triggers[0][0]<friends_trigger<steps[-1]
effect.update(connectpaths_refused=False,connectpaths_return_inferred=True,hide_and_notsolid_inferred=True,
              link_delta_unmeasured=True,new_friends_trigger_line=friends_trigger,radio_bsp=74,music_bsp=67)
assert not any("line 213: loop sound transaction refused" in l or "line 91: loop sound transaction refused" in l for l in lines)
assert b'level thread ambush (' in mission[93] and b'level thread stopFlames (' in mission[94]
assert b'parachute_player();' in mission[95]
assert b'level.player allowProne (false);' in mission[831] and b'level.player allowCrouch (false);' in mission[832]
assert b'getent ("parachute friend","targetname")' in mission[833]
assert b'getnode (spawner.target,"targetname");' in mission[834]
assert b'parachute = spawn_parachute();' in mission[835]
assert b'getStartOrigin (node.origin, node.angles, parachute.player_anim)' in mission[837]
assert b'getStartAngles (node.origin, node.angles, parachute.player_anim)' in mission[838]
assert b'level.player linkto (parachute,"TAG_player",' in mission[839]
assert b'level waittill ("finished final intro screen fadein");' in mission[841]
assert b'parachute setmodel ("xmodel/parachute_animrig")' in mission[1100]
assert b'parachute.player_anim = %player_landing_roll' in mission[1103]
assert b'parachute useAnimTree (parachute.animtree)' in mission[1104]
effect.update(loop_prepare_refused=False,radio_calls_inferred_by_order=True,radio_client_playback_unmeasured=True)
assert b'wait 1.2;' in intro[241] and b'level notify ("finished final intro screen fadein");' in intro[246]
assert not any("start failed:" in l for l in lines)
assert lines[steps[-1]-1]=="[GSC R77] started at game time 1150ms"
effect.update(session_start_returned=True,started_line=steps[-1],started_game_time=1150,
              parachute_receiver_bsp=81,parachute_node_bsp=80,link_request_inferred=True,
              level_wait_inferred_by_order=True,root_finished_unmeasured=True,flight_unmeasured=True)
prior_tail=json.loads((ev/'iteration-0590/ENTRY.json').read_bytes())
assert prior_tail['effect']['eye_target']==0 and prior_tail['effect']['failed_before_parent_query']
assert prior_tail['candidate_set']==pause_movement['source']['before']
assert pause_movement['observed']['repaired']==8 and pause_movement['observed']['owner_guards']==37
assert not any("E0592 " in l or "CoD player link lost frame or entity ownership" in l for l in lines)
effect.update(player_link_endframe_refused=False,player_live_coordinates_unmeasured=True,player_live_eye_unmeasured=True)
assert b'plane = spawnVehicle(' in mission[2314]
assert b'getvehiclenode ("player plane","targetname")' in mission[2315]
assert b'plane attachPath(' in mission[2316]
assert [(i,f['classname']) for i,f in enumerate(fields) if f.get('targetname','').lower()=='player plane']==[(1606,'info_vehicle_node')]
effect.update(plane_wait_resumed_unmeasured=True,spawn_vehicle_return_unmeasured=True,initial_tail_pass_inferred=True,
              node_query_bsp=1606,node_query_unique_in_bsp=True,active_frame_tick_not_instrumented=True)
assert [(i,l.strip()) for i,l in enumerate(lines,1) if l.startswith('CoD1 vehicle node catalog:')]==[(1080,'CoD1 vehicle node catalog: 199 class3 nodes; ready')]
effect.update(vehicle_nodes_ready=199)
gsct=(w/'candidate-src/src/game/gsc_host/g_cod1_gsc_test.c').read_text('utf-8')
ff=gsct.split('int G_Cod1GscTestRunFrameSlice(int levelTime,int (*deadline)(void)){')[1]
assert ff.index('G_Printf("[GSC R77] frame failed:')<ff.index('GscTestDrop();',ff.index('G_Printf("[GSC R77] frame failed:'))<ff.index('if(!advanced)return GscTestFinishFrame();')
class3_prior=json.loads((ev/'iteration-0591/ENTRY.json').read_bytes())
assert class3_prior['effect']['vehicle_node_refused'] and class3_prior['candidate_set']==build['source']['before']
assert build['observed']['repaired']==2 and build['observed']['isolated_refusal']==108
assert build['catalog']['row']==1606 and build['catalog']['count']==199
assert b'plane playsound ("c47_fly_by");' in mission[2317]
assert b'plane startPath();' in mission[2318]
assert b'plane waittill ("reached_end_node");' in mission[2319]
assert b'plane delete();' in mission[2320]
assert steps[-1]==2034 and not record_errors and not shutdowns
assert len(lines)==2203 and lines[2034].startswith('CoD1 PATCH47: ')
assert len(snap)==5 and snap[-2]['elapsed_seconds']>snap[2]['elapsed_seconds']+400
assert not any(l.startswith(('ERROR:','[GSC R77] frame failed:','[E0337 UI]')) for l in lines)
assert not any('node query refused:' in l or 'lost its current owner' in l for l in lines)
assert r['process']['terminated'] and r['process']['owned_child_reaped']
assert r['settings']['ui_e0337ClickPregame']=='1'
src=w/'candidate-src/src'
ui=(src/'ui/ui_main.c').read_text('utf-8-sig')
assert 'UI_E0337ClickPregame' not in ui and 'ui_e0337ClickPregame' not in ui
assert 'case UIMENU_PREGAME:' in ui and 'Menus_ActivateByName( "pregame" )' in ui
assert 'trap_UI_Popup( "pregame" )' in (src/'cgame/cg_servercmds.c').read_text('utf-8-sig')
assert 'if ( SV_CheckPaused() )' in (src/'server/sv_main.c').read_text('utf-8-sig')
assert 'rockandroll' in (src/'game/g_save.c').read_text('utf-8-sig')
assert 'CG_Cod1MusicCommand(COD1_MUSIC_PLAY)' in (src/'cgame/cg_servercmds.c').read_text('utf-8-sig')
effect.update(no_script_frame_failure_in_window=True,record_owner_error_observed=False,
    server_shutdown_observed=False,verified_running_samples=len(snap)-2,
    subsequent_game_tick_unconfirmed=True,vehicle_lookup_live_unconfirmed=True,
    pregame_input_observer_linked=False,menu_state_measured=False,start_click_confirmed=False,
    player_view_unverified=True,script_music_transport_reached=True)
result=dict(experiment='E0594',status='SESSION_STARTED_CLIENT_FX_AND_MUSIC_REACHED_POST_START_TICK_UNMEASURED',source_head=r['source_head'],
    active_src=r['production_src_tree'],candidate_set=build['source']['after'],runtime_inputs=inputs,
    game_module_observed_in_process=True,cgame_module_observed='cgamex86.dll' in modules or 'cgamex86.dll' in loaded,markers=markers,
    resource_ordinals=admitted,
    steps=steps,nav=nav,entity_hooks=99,graph=dict(nodes=1057,links=5655,begin_refs=8),effect=effect,scope="Direct startup at 1150 ms followed by client resource processing. No recorded frame failure before owned stop. No confirmation of a post-menu tick, vehicle route, visible presentation or natural entry.",
    unchanged_and_reaped={k:r[k] for k in keys},stop=r['termination_reason'],private_artifact_hashes={
    'console':pin('profile/main/console.log'),'supervisor':pin('report.json'),'inventory_output':pin('../../native-game-runtime/iteration-0592/plan.txt')})
(w/'ENTRY.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
print(markers[-1],result['cgame_module_observed'])
