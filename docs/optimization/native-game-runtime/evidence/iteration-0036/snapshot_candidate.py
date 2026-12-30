"""Source-only temporary-index/reverse proof; never touches shared index or refs."""
from pathlib import Path
import hashlib,json,subprocess,tempfile,os
ROOT=Path(r'C:/Users/Administrator/Documents/Codex/CODPORT-SP-native-game-runtime')
E=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0036'
SCRATCH=Path(__file__).resolve().parent
PARENT='6b1260f143ccb06b11f480124fbde7e5b94a4ed9'
PATHS=['src/game/g_cod1_actor_module_name.h','src/game/gsc_host/g_cod1_actor_bootstrap_host.inc','src/game/gsc_host/g_cod1_actor_aitype_resources.inc','src/game/gsc_host/g_cod1_actor_entity_hooks.inc','src/game/gsc_host/g_cod1_actor_bsp_construction.inc']
def req(c,m):
 if not c:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def git(*a,env=None):return subprocess.check_output(['git',*a],cwd=ROOT,env=env)
def main():
 tracked=git('diff','--name-only',PARENT,'--','src').decode().splitlines();unknown=git('ls-files','--others','--exclude-standard','--','src').decode().splitlines()
 req(set(tracked)|set(unknown)==set(PATHS)and set(unknown).issubset({PATHS[0]}),'Only authorized source paths')
 raw={p:(ROOT/p).read_bytes()for p in PATHS};index=Path(git('rev-parse','--git-path','index').decode().strip());index=index if index.is_absolute()else ROOT/index;before=sha(index.read_bytes());rows=[]
 with tempfile.TemporaryDirectory(prefix='source-index-',dir=SCRATCH)as temp:
  t=Path(temp).resolve();req(t.is_relative_to(SCRATCH.resolve()),'Own temporary index directory')
  env=os.environ.copy();env['GIT_INDEX_FILE']=str(t/'index');git('read-tree',PARENT,env=env);git('add','--',*PATHS,env=env);tree=git('write-tree',env=env).decode().strip();srctree=git('rev-parse',tree+':src',env=env).decode().strip();patch=git('diff','--cached','--binary',PARENT,'--','src',env=env);patchfile=E/'candidate.patch';patchfile.write_bytes(patch)
  for path in PATHS:
   blob=git('rev-parse',tree+':'+path,env=env).decode().strip();content=git('show',tree+':'+path,env=env);req(content==raw[path].replace(b'\r\n',b'\n'),'Exact raw/Git source bridge')
   rows.append({'file':path,'new_file':path==PATHS[0],'raw_bytes':len(raw[path]),'raw_sha256':sha(raw[path]),'Git_blob':blob,'Git_LF_sha256':sha(content),'normalization':'CRLF->LF only, exact Git blob equality'})
  git('apply','--reverse','--cached','--check',str(patchfile),env=env);git('apply','--reverse','--cached',str(patchfile),env=env);reverse=git('write-tree',env=env).decode().strip();parenttree=git('rev-parse',PARENT+'^{tree}',env=env).decode().strip();req(reverse==parenttree,'Patch reverse equals exact parent tree')
 req(sha(index.read_bytes())==before,'Shared index changed concurrently')
 req(all((ROOT/p).read_bytes()==b for p,b in raw.items()),'Source worktree unchanged during proof')
 x={'schema':1,'status':'CANDIDATE_V2_SOURCE_SNAPSHOT_AND_REVERSE_PASS','source_parent':PARENT,'parent_full_tree':parenttree,'parent_src_tree':'5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a','candidate_full_tree_source_only':tree,'candidate_src_tree':srctree,'source_paths':PATHS,'production_changed':True,'native_jobs_invoked':0,'actual_shared_index_modified':False,'actual_shared_index_sha256':before,'worktree_source_unchanged_during_proof':True,'only_declared_tracked_and_untracked_src_paths':True,'files':rows,'patch':{'file':'candidate.patch','bytes':len(patch),'sha256':sha(patch),'includes_untracked_new_header':True},'reverse_index_tree':reverse,'reverse_equals_parent_full_tree':True,'superseded_v1':{'file':'candidate-source-v1.json','sha256':sha((E/'candidate-source-v1.json').read_bytes()),'patch_file':'candidate-v1.patch','patch_sha256':sha((E/'candidate-v1.patch').read_bytes()),'reason':'Source audit found no exact raw-class fence in spawner intake/current; normalization-only candidate rejected before any native job'},'guard_v2':{'history_raw_class_bytes':128,'history_rows':1024,'source_derived_static_growth_bytes':131072,'phase_saved_serials':32,'source_derived_context_growth_bytes':256,'serial_binding':'Per-entity context.hookSerial captured before callbacks, never reread from replacement history','scope':'Exact raw class only after hook-history binding; fresh canonical aliases at admission intentional; no original-BSP-class certificate invented'},'limits':['Source-only temporary-index tree includes parent documentation, not eventual publication tree','Exact source scope/reversibility, not compilation/runtime acceptance','No shared/client/Pathfinder/GSC original resource/interface modifications'],'prepatch_source_pins':{'file':'source-pins.json','sha256':sha((E/'source-pins.json').read_bytes())},'script_sha256':sha(Path(__file__).read_bytes())}
  # Kept outside production and SDK trees; metadata only.
 out=E/'candidate-source.json';out.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps({'status':x['status'],'src_tree':srctree,'source_only_full_tree':tree,'patch_bytes':len(patch),'patch_SHA':sha(patch),'receipt_sha256':sha(out.read_bytes()),'actual_index_unchanged':True}))
if __name__=='__main__':main()
