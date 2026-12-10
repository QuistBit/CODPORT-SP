"""Pin the actual bootstrap consumers; emit metadata, no original resources."""
from pathlib import Path
import argparse,hashlib,json,re,subprocess
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();R=a.root.resolve()
def sha(b):return hashlib.sha256(b).hexdigest()
def function(path,name,required):
 raw=(R/path).read_bytes();text=raw.decode('utf-8-sig');m=re.search(r'(?m)^.*\b'+re.escape(name)+r'\([^;{}]*\)\s*\{',text);assert m,(path,name)
 start=m.start();opening=text.index('{',m.start());depth=0;state='code';i=opening
 while i<len(text):
  c=text[i];n=text[i:i+2]
  if state=='line':
   if c=='\n':state='code'
  elif state=='comment':
   if n=='*/':state='code';i+=1
  elif state in ('"',"'"):
   if c=='\\':i+=1
   elif c==state:state='code'
  elif n=='//':state='line';i+=1
  elif n=='/*':state='comment';i+=1
  elif c in ('"',"'"):state=c
  elif c=='{':depth+=1
  elif c=='}':
   depth-=1
   if not depth:break
  i+=1
 assert not depth;body=text[start:i+1]
 for token in required:assert token in body,(name,token)
 return dict(path=path,function=name,file_sha256=sha(raw),first_line=text.count('\n',0,start)+1,last_line=text.count('\n',0,i)+1,normalized_span_sha256=sha(body.encode()),required_tokens=required)
host='src/game/gsc_host/g_cod1_actor_bootstrap_host.inc';session='src/game/cod1_gsc/gsc_session_actor_bootstrap.inc'
rows=[
 (host,'G_Cod1ActorBootstrapHost',['host.run=Cod1ActorPrefixRun;host.construct=Cod1ActorPrefixConstruct','host.placed_cohort=']),
 (host,'G_Cod1ActorBspBootstrapHost',['host.run=Cod1ActorPrefixRun;host.construct=Cod1ActorPrefixAdoptBsp','host.placed_cohort=']),
 (host,'Cod1ActorPrefixConstruct',['G_Cod1ActorConstructPlacedAitype','COD1_ACTOR_ENTRY_LINKED','constructionComplete=1']),
 (host,'Cod1ActorPrefixRun',['G_Cod1ActorRunEntityHookPhaseViaServices','G_Cod1ActorEnterConstructedAitype','G_Cod1ActorPostinitPosition','G_Cod1ActorPlacedInitInitial','if(!api.placed_cohort)','++cod1ActorPrefix.returnedRows','api.postcohort_node_owners']),
 ('src/game/gsc_host/g_cod1_actor_aitype_resources.inc','G_Cod1ActorEnterConstructedAitype',['ActorConstructedOriginalCurrent','certificate.current=ActorInheritedCertificate','s->enter_constructed_entity']),
 (session,'session_actor_enter_constructed',['l->constructed_entries[l->prepared]','l->prepared++','gsc_execute_constructed_entity','gsc_execute_placed_cohort_aitype']),
 (session,'gsc_session_construct_actors',['s->view.state!=GSC_SESSION_PREPARED','s->actor_bootstrap.construct','gsc_active_threads','actor_construct_complete=1']),
 ('src/game/cod1_gsc/gsc_session_actor_placed_init.inc','session_actor_placed_init',['gsc_execute_placed_cohort_init','gsc_active_threads','placed_init_attempted']),
 ('src/game/cod1_gsc/gsc_stack_wait_archive.inc','stack_event_queue_suspend_child',['prepared_entry_script_scope_current','r->placed_cohort','r->placed_return']),
 ('src/game/cod1_gsc/gsc_vm_r243_thread_start.inc','prepared_entry_script_scope_current',['r->entity_entry_depth==1','parent->host_entry_pins==1','parent->certificate']),
 ('src/game/gsc_host/g_cod1_entity_delete_runtime_actor.inc','RuntimeActorDeletePrefix',['!p.runComplete','r->retired','r->startupConsumed','memcmp(&r->lease,lease']),
 ('src/game/gsc_host/g_cod1_training_carbine_host.inc','GscTestCarbineActorHost',['gscTestCarbineActors=*actors','fields.read=']),
 ('src/game/gsc_host/g_cod1_training_turret_host.inc','GscTestTurretActorHost',['GscTestCarbineActorHost','module_roots'])]
result=dict(schema=1,source_src_tree=subprocess.check_output(['git','rev-parse','HEAD:src'],cwd=R,text=True).strip(),functions=[function(*x)for x in rows],actual_native_GAME_executed=False,findings=[
 'Both actual GAME host getters always select split construction, unlike the authored E0282 unsplit producer. Existing capability wrappers preserve that construction/run protocol.',
 'Actual constructed aitype entry supplies an existing row lease and fresh ActorInheritedCertificate through enter_constructed_entity; replaying prepared field import/reservation is incorrect.',
 'Per-row aitype -> position/optional target -> INIT/current-state -> row advance and late postcohort ownership are separate operations; one prepared count cannot authenticate all births.',
 'The existing event-release scope authenticates only the actual first-level prepared root. A constructed-entry bridge needs its own typed actual owner, not a forged prepared scope.',
 'Actual native Actor deletion additionally requires the completed real prefix/row lease and retirement protocol. An authored allocation provider validates VM generation semantics only.'])
a.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps(dict(functions=len(rows),source=result['source_src_tree'],status='PASS')))
