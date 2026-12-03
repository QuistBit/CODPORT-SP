"""Metadata-only E0038 later-boundary qualification; no native execution."""
from pathlib import Path
import hashlib,json,re,zipfile
ROOT=Path(r'C:/Users/Administrator/Documents/Codex/CODPORT-SP-native-game-runtime')
E=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0036'
BASE=ROOT/'build/native-game-runtime/iteration-0036/engine-burnville'
def req(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def load(p):return json.loads(Path(p).read_bytes())
def pin(p):
 p=Path(p).resolve();b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':sha(b)}
def body(raw,name):
 pattern=rb'^(?:static )?(?:const [^\r\n]+?\*|void|int)\s*'+name.encode()+rb'\s*\('
 matches=list(re.finditer(pattern,raw,re.M));req(len(matches)==1,'Unique actual definition '+name)
 start=matches[0].start();opened=raw.index(b'{',start);depth=0;state='code';i=opened
 while i<len(raw):
  c=raw[i];n=raw[i+1]if i+1<len(raw)else 0
  if state=='code':
   if c==47 and n==47:state='line';i+=1
   elif c==47 and n==42:state='comment';i+=1
   elif c==34:state='string'
   elif c==39:state='char'
   elif c==123:depth+=1
   elif c==125:
    depth-=1
    if depth==0:return start,i+1
  elif state=='line':
   if c==10:state='code'
  elif state=='comment':
   if c==42 and n==47:state='code';i+=1
  elif c==92:i+=1
  elif(state=='string'and c==34)or(state=='char'and c==39):state='code'
  i+=1
 raise ValueError('Unclosed '+name)
spec={
 'src/game/g_spawn.c':['G_SpawnEntitiesFromString'],
 'src/game/gsc_host/g_cod1_actor_bootstrap_host.inc':['Cod1ActorPrefixBegin','Cod1ActorPrefixPrepass','Cod1ActorProgramCurrent','G_Cod1ActorProgramPlan'],
 'src/game/gsc_host/g_cod1_early_program_handoff.inc':['GscTestEarlySelected','GscTestEarlyOwner','GscTestEarlyCurrent'],
 'src/game/gsc_host/g_cod1_gsc_test.c':['G_Cod1GscTestPrepareBeforeBsp','GscTestInitPhase']}
sources=[];bodies={}
for rel,names in spec.items():
 raw=(ROOT/rel).read_bytes();rows=[]
 for name in names:
  start,end=body(raw,name);part=raw[start:end];bodies[name]=part
  rows.append({'function':name,'raw_offset':start,'raw_bytes':len(part),'raw_sha256':sha(part),'start_line':raw[:start].count(b'\n')+1,'end_line':raw[:end].count(b'\n')+1})
 sources.append({'file':rel,**pin(ROOT/rel),'bodies':rows})
def ordered(name,*needles):
 b=bodies[name];positions=[]
 for needle in needles:req(b.count(needle)==1,'Unique source condition '+repr(needle));positions.append(b.index(needle))
 req(positions==sorted(positions),'Actual source order '+name)
 return {'function':name,'offset_kind':'raw body-relative bytes','ordered_offsets':[{'condition':n.decode(),'offset':p}for n,p in zip(needles,positions)]}
order=[ordered('G_SpawnEntitiesFromString',b'Cod1ActorPrefixBegin();',b'Cod1ActorPrefixPrepass();',b'G_Cod1GscTestPrepareBeforeBsp(level.time)',b'SP_worldspawn();'),
 ordered('Cod1ActorPrefixPrepass',b'if(!Cod1ActorPrefixPrepassClassname(name))',b'if(!trap_Cod1EntityParseRewind())',b'cod1ActorPrefix.prepassReady=1'),
 ordered('G_Cod1GscTestPrepareBeforeBsp',b'if(!GscTestEarlySelected())return 1;',b'plan=G_Cod1ActorProgramPlan();if(!plan||!plan->current)return 0;',b'GscTestInitPhase(levelTime,1);'),
 ordered('GscTestInitPhase',b'const GscSessionActorProgramPlan *decl=G_Cod1ActorProgramPlan();',b'[GSC R203] original actor constructor prefix selected',b'if (!gsc_session_prepare_program(',b'[GSC R77] load/preflight failed: %s')]
current=bodies['Cod1ActorProgramCurrent']
for needle in(b'cod1ActorPrefix.enabled',b'cod1ActorPrefix.declarationsReady',b'cod1ActorPrefix.prepassReady',b'!cod1ActorPrefix.closed',b'!cod1ActorPrefix.invalid'):req(needle in current,'Plan current guards')
req(b'!Cod1ActorProgramCurrent('in bodies['G_Cod1ActorProgramPlan']and b'!cod1ActorPrefix.prepassModuleCount'in bodies['G_Cod1ActorProgramPlan'],'Nonempty current actual declaration plan')
report=load(BASE/'report.json');settings=load(ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0033/settings.json')
req(settings['g_cod1GscTest']=='1'and settings['g_cod1GscEntityTest']=='43'and settings['g_cod1GscActorPrefix']=='1','Actual early selection profile')
req(report['general_settings']['values']==settings and report['production_src_tree']=='5bb7b8dfe6028421ce9cb716b87eb7c968baf131'and report['post_input_verification']is True,'Exact selected/source bound runtime')
req(report['status']=='EXECUTED'and report['process']['exit_code']==0 and report['process']['reaped']is True,'Completed raw engine execution only')
console=BASE/'profile/main/rtcwconsole.log';text=console.read_bytes();lines=text.splitlines()
selected=b'[GSC R203] original actor constructor prefix selected; full AI controller remains unavailable'
later=b'[GSC R77] load/preflight failed: line 563: unresolved/unsupported call magicbullet'
refusal=b'ERROR: CoD1 early program preparation refused'
req(text.count(selected)==text.count(later)==text.count(refusal)==1 and text.index(selected)<text.index(later)<text.index(refusal),'Ordered positive later path/actual refusal')
review=load(BASE/'raw-log-review.json');req(review['status']=='reviewed','Root full console review')
for row in review['logs']:
 req(pin(row['path'])=={k:row[k]for k in('path','bytes','sha256')}and row['approved_for_lossless_retention']is True and row['contains_original_script_or_asset_payload']is False,'Exact reviewed metadata log')
census=load(E/'campaign-module-metadata.json');matches=[r for r in census['GSC_members']if r['archive']=='pak4.pk3'and r['member']=='maps/burnville.gsc'];req(len(matches)==1,'Unique selected original member metadata');member=matches[0]
archive=Path(census['main'])/'pak4.pk3'
with zipfile.ZipFile(archive)as z:
 info=z.infolist()[member['zip_ordinal']];req(info.filename==member['member'],'Exact original ZIP member ordinal');payload=z.read(info)
req(len(payload)==member['bytes']and sha(payload)==member['sha256']and re.search(rb'\bmagicbullet\s*\(',payload.splitlines()[562],re.I),'Selected root static source line concordance')
out={'schema':1,'status':'ADVANCED_PAST_ACTOR_DECLARATION_PREPASS','proof_kind':'Source-qualified actual later diagnostic; not direct private-flag snapshot','source_parent':'6b1260f143ccb06b11f480124fbde7e5b94a4ed9','production_src_tree':report['production_src_tree'],'production_changed':True,'native_jobs_invoked':0,'raw_ENGINE_report':pin(BASE/'report.json'),'raw_console':{**pin(console),'lines':len(lines)},'root_raw_log_review':pin(BASE/'raw-log-review.json'),'observed_diagnostics':[x.decode()for x in(selected,later,refusal)],'sources':sources,'source_order':order,'selection':{'exact_general_settings':pin(ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0033/settings.json'),'enable':1,'entity_mode':43,'actor_prefix':1,'early_selected_by_actual_predicate':True},'inferred_conditions':{'prepass_complete_before_program_prepare':True,'declarationsReady':True,'prepassReady':True,'nonempty_current_Actor_program_plan':True,'private_flags_directly_observed':False,'reason':'The actual later R203/R77 branch requires a current plan; Cod1ActorProgramCurrent requires enabled, declarationsReady, prepassReady and nonclosed/noninvalid map owner. The raw before/after command markers and absence of the old error alone are not this proof.'},'next_barrier':{'diagnostic':'line 563: unresolved/unsupported call magicbullet','selected_root_source_member':member,'member_line_concordance':True,'runtime_diagnostic_reports_module_identity':False,'module_attribution':'Inference from the selected root plus static original source concordance; the runtime error has a line and callable but no VM module ID','original_text_published':False},'claims':{'startup_complete':False,'BSP_actor_construction_complete':False,'stock_GSC_execution':False,'warm_Actor_or_DObj_or_Generic':False,'full_campaign':False,'graph_complete':False,'full_tick':False,'performance':False},'script_source':pin(__file__)}
(E/'engine-boundary.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps({'status':out['status'],'output':pin(E/'engine-boundary.json'),'source_files':len(sources),'source_bodies':sum(len(s['bodies'])for s in sources),'console_lines':len(lines)}))
