"""Targeted four-source value flow and ten resource identities, no payload files."""
import json,zipfile,hashlib,struct,subprocess,sys,importlib.util,re
from pathlib import Path
R=Path(r'C:/Users/Administrator/Documents/Codex/CODPORT-SP-native-game-runtime');S=Path(__file__).resolve().parent
D=R/'docs/optimization/native-game-runtime';E=D/'evidence/iteration-0071';C=D/'evidence/iteration-0040/delta-census.json'
PARENT='6714b602ade341e1019ba37585be563a8ce63f4f';TREE='1f24b412b4365fd91b48bc26db9966e15ab1f69e'
sys.path.insert(0,str(R/'tools/tests'));import run_gsc_move_delta_resource_test as runner
pin=runner.pin;save=runner.save
assert runner.w.git_output('rev-parse','HEAD')==PARENT and runner.w.actual_src_tree()==TREE
c=json.loads(C.read_text());old=Path(c['generator']['path']);assert pin(old)==c['generator']
spec=importlib.util.spec_from_file_location('e73_source_lexer',old);lex=importlib.util.module_from_spec(spec);spec.loader.exec_module(lex)
runner.select_profile('remaining');assert runner.TREE==TREE
E.mkdir(exist_ok=False)
sites=[('animscripts/setposemovement.gsc','CrouchRunToProne','diveanim',1085,[(1070,'crouchrun2prone_straight'),(1074,'crouchrun2prone_left'),(1078,'crouchrun2prone_right'),(1082,'crouch2prone_gunsupport')]),
 ('animscripts/traverse/ladder_down.gsc','main','climbAnim',27,[(24,'ladder_climbdown')]),
 ('animscripts/traverse/stairs_down.gsc','main','climbAnim',27,[(21,'climbstairs_down'),(23,'climbstairs_down_armed')]),
 ('animscripts/traverse/stairs_up.gsc','main','climbAnim',25,[(16,'climbstairs_up'),(18,'climbstairs_up_armed')])]
sources=[];containers={}
for key,fn,local,call_line,expected in sites:
 meta=next(x for x in c['consumers']if x['key']==key);ap=next(Path(x['path'])for x in c['archives_before']if Path(x['path']).name==meta['archive'])
 before=pin(ap);assert before==next(x for x in c['archives_before']if Path(x['path'])==ap)
 with zipfile.ZipFile(ap)as z:raw=z.read(meta['member'])
 assert len(raw)==meta['member_bytes']and hashlib.sha256(raw).hexdigest()==meta['member_sha256']
 calls,trees,_=lex.script_records(raw);assert calls==meta['calls']and trees==meta['using_animtrees']
 call=next(x for x in calls if x['line']==call_line);assert call['function_lexical_owner']==fn and call['argc_lexical']==3 and call['nearest_preceding_using_animtree']['tree']=='generic_human'
 ts=lex.tokens(raw);pairs=lex.pairs(ts);start=next(i for i,t in enumerate(ts)if t[0]=='id'and t[1]==fn and ts[i+1][1]=='('and ts[pairs[i+1]+1][1]=='{');end=pairs[pairs[start+1]+1]
 body=[t for t in ts[start:end+1]if t[3]<call_line];assign=[]
 for i,t in enumerate(body[:-3]):
  if t[:2]==('id',local)and body[i+1][1]=='=':
   assert body[i+2][1]=='%'and body[i+3][0]=='id';assign.append((t[3],body[i+3][1]))
 assert assign==expected
 line=raw.decode('ascii').splitlines()[call_line-1]
 assert re.search(r'GetMoveDelta\s*\(\s*'+local+r'\s*,\s*0\s*,\s*1\s*\)',line)
 if fn=='CrouchRunToProne':
  assert [(body[i+1][1])for i,t in enumerate(body[:-1])if t[:2]==('id','case')]==['front','left','right']
  assert sum(t[:2]==('id','default')for t in body)==1 and sum(t[:2]==('id','break')for t in body)==3
  shape='Complete switch front/left/right plus default; unknown quadrant value does not create another leaf. Invalid evaluation or cancellation can prevent the query.'
 elif 'stairs_'in key:
  assert sum(t[:2]==('id','else')for t in body)==1
  shape='Exhaustive if/else after weaponAnims comparisons with none/pistol; two calls may observe different state, but both outcomes assign one of the two literal locals.'
 else:shape='Single dominating local literal definition; ladder_climbon is a preceding played animation, not this GetMoveDelta argument.'
 after=pin(ap);assert after==before;containers[ap.name]=before
 sources.append({'module':key,'original_winner':{k:meta[k]for k in ['archive','member','member_bytes','CRC32','member_sha256']},'function':fn,'call':call,'local':local,
  'reaching_definitions':[{'line':ln,'tree':'generic_human','leaf':leaf}for ln,leaf in expected],
  'source_level_domain':[leaf for _,leaf in expected],'phases':[0,1],'branch_coverage':shape,
  'intervening_local_write':False,'external_cached_index':False,'local_rebinding_through_native_animation_consumer_proven':False,
  'scope':'Source-level local binding on paths reaching the query; not original bytecode execution/native mutation/global invocation/Actor readiness.',
  'targeted_member_and_container_hashes_unchanged':True})
flow={'schema':1,'experiment':'E0073','iteration':71,'source_parent':PARENT,'production_src_tree':TREE,
 'status':'BOUNDED_SOURCE_VALUE_FLOW','saved_census':pin(C),'reused_lexer':pin(old),'sources':sources,
 'leaves':list(runner.LEAVES),'new_all_archive_GSC_census':False,'original_GSC_members_read':4,
 'original_source_bytes_written':False,'original_source_snippets_published':False,
 'qualification':'Four saved sites, all literal0->1 phases. Source-local alternatives only; native consumers are not treated as local-variable writers. No VM/provider/Actor/traversal or original numeric grant.'}
save(E/'remaining-value-flow.json',flow)
# Same saved archive order/resource winners; inspect only known ten payload keys.
paths=[Path(x['path'])for x in c['archives_before']];prior=json.loads((D/'evidence/iteration-0067/ladder-up-resource-identities.json').read_text());atr=next(x for x in prior['resources']if x['key']=='animtrees/generic_human.atr')['winner']
rows=[]
for key in ['animtrees/generic_human.atr',*['xanim/'+x for x in runner.LEAVES]]:
 matches=[]
 for order,p in enumerate(paths):
  with zipfile.ZipFile(p)as z:
   found=[x for x in z.infolist()if lex.norm(x.filename)==key];assert len(found)<=1
   if found:entry=found[0];matches.append({'archive':str(p),'archive_order':order,'member':entry.filename,'bytes':entry.file_size,'CRC32':f'{entry.CRC:08x}'})
 assert matches;winner=matches[-1];ap=Path(winner['archive']);before=pin(ap);assert before==next(x for x in c['archives_before']if Path(x['path'])==ap)
 with zipfile.ZipFile(ap)as z:raw=z.read(winner['member'])
 winner={**winner,'sha256':hashlib.sha256(raw).hexdigest()};assert pin(ap)==before;containers[ap.name]=before
 row={'key':key,'archive_layer_matches':matches,'winner':winner,'container_stable_before_after':True}
 if key.startswith('xanim/'):
  name=key.split('/')[1];saved=next(x for x in c['provider21']if x['name']==name);expected=saved['winning_xanim']
  assert winner=={'archive':str(next(p for p in paths if p.name==expected['archive'])),'archive_order':expected['archive_order'],'member':expected['member'],'bytes':expected['member_bytes'],'CRC32':expected['CRC32'],'sha256':expected['member_sha256']}
  version,frames,bones,flags,fps=struct.unpack_from('<HHHBH',raw);assert version==14 and flags in (2,3)and 1<=frames<=4095 and 1<=fps<=120
  row.update(name=name,header_metadata=dict(version=version,frames=frames,bones=bones,flags=flags,fps=fps,root_flag2=True,loop_flag1=bool(flags&1)),saved_declaration_metadata=saved['generic_human_declaration'],catalog_leaf_exists_in_saved_matching_ATR=True,current_winner_matches_saved_E42=True,production_decoder_executed=False)
 else:assert winner==atr;row['current_ATR_identity_matches_saved']=True
 rows.append(row)
identities={'schema':1,'experiment':'E0073','source_parent':PARENT,'production_src_tree':TREE,'archive_count':16,
 'scope':'Only known winning generic_human and nine source-bound clips, no new catalog/source census or native execution.',
 'selected_containers_pinned_before_after':list(containers.values()),'resources':rows,
 'original_payloads_written':False,'original_payloads_embedded':False,'actual_production_decode_acceptance':False,'GAME_or_Actor_authority':False}
save(E/'remaining-resource-identities.json',identities)
plan={'schema':1,'experiment':'E0073','iteration':'0071','status':'BOUNDED_RESOURCE_COMPONENT_PLAN','source_parent':PARENT,'production_src_tree':TREE,
 'leaves':list(runner.LEAVES),'groups':list(runner.GROUPS),'groups_per_configuration':len(runner.LEAVES)*len(runner.GROUPS),
 'source_value_flow':pin(E/'remaining-value-flow.json'),'resource_identities':pin(E/'remaining-resource-identities.json'),
 'actual_sites':[{'module':x['module'],'line':x['call']['line'],'owner':x['function'],'arg0_domain':x['source_level_domain'],'phase_start_class':'literal_zero','phase_end_class':'literal_one','argc':3}for x in sources],
 'scope':'Existing unchanged catalog/owned root decoder/DATA C main, plain+ASan. No VM/Session/provider/Actor, global/init/traversal, original numeric or speed grant.'}
save(E/'resource-case-plan.json',plan)
save(S/'prepare-result.json',{'source_flow':pin(E/'remaining-value-flow.json'),'resources':pin(E/'remaining-resource-identities.json'),'plan':pin(E/'resource-case-plan.json')})
print(json.dumps({'status':'prepared','sites':4,'leaves':9,'groups_per_configuration':108,'production_src_tree':TREE,'commercial_payloads_written':False}))
