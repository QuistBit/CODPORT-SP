"""Proof-only post-fence Core metadata call; production stays unchanged."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
import run_actor_look_metadata_edges_test as parent
import run_actor_look_metadata_test as metadata
from run_native_game_runtime import measure,windows_api,require_x86,git_output,git_bytes
ROOT=metadata.ROOT
PROPOSAL=ROOT/'tools/tests/actor_look_core_metadata_proposal.inc'
SPY='''static int LCMObservedAcceptLookMetadata(const C1GARecord*r,uint64_t previous){
 unsigned seen=lcmCurrentSeen;int ok=ActorXAnimAcceptLookMetadata(r,previous);CHECK(lcmCurrentSeen==seen);++lcmCalls;lcmForwards+=ok==1;lcmCurrentAtHelper=seen;lcmPending=1;return ok;
}
'''
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def edit(t,a,b):return metadata.base.edit(t,a,b)
def inject_function(t,signature,statement):
    original=metadata.base.state.base.base.function(t,signature)
    closing=original.rfind('}')
    if closing<0 or original[closing+1:].strip():raise ValueError('Function extraction has no terminal closing brace')
    changed=original[:closing]+statement+'\n'+original[closing:]
    return edit(t,original,changed),(original,changed)


def build_command(directory,integrated=False,asan=False):
    d=Path(directory).resolve();command=parent.build_command(d,experimental=False,timing=False,asan=asan)
    edge_source=ROOT/'tools/tests/actor_look_metadata_edges_test.c';t=edge_source.read_text();old='int main(int argc,char**argv){';new='int LCMInheritedEdgesMain(int argc,char**argv){';t=edit(t,old,new)
    t,edge_edit=inject_function(t,'static void LMECase(','LCMLegacyPath(name);')
    (d/'core_metadata_base.inc').write_text(t,encoding='utf-8')
    changes=[]
    p=d/'metadata_edges_base.inc';original=p.read_text();t,change=inject_function(original,'static void LMCase(','LCMLegacyPath(name);')
    prepare=('lmDrain=G_Cod1ActorGenericNotifyDrain','LCMPreparePacket(actor);lmDrain=G_Cod1ActorGenericNotifyDrain')
    validate=('static int LMDeliver(void*ctx,const cod1ActorAnimationNotify_t*packet){','static int LMDeliver(void*ctx,const cod1ActorAnimationNotify_t*packet){LCMValidatePacket(ctx,packet);')
    t=edit(t,*prepare);t=edit(t,*validate);p.write_text(t,encoding='utf-8');changes.append({'file':p.name,'edits':[change,prepare,validate],'before_normalized_sha256':digest(original)})
    p=d/'look_metadata_parent.inc';original=p.read_text();a=' }return 1;';b=' LCMCurrent(actor,lookCallback); }return 1;';t=edit(original,a,b);p.write_text(t,encoding='utf-8');changes.append({'file':p.name,'edits':[(a,b)],'before_normalized_sha256':digest(original)})
    p=d/'look_setanim_fixture.inc';original=p.read_text();a='SAD_LEAVE(SAD_RESIDUAL);return ok;}';b='LCMCoreReturned();SAD_LEAVE(SAD_RESIDUAL);return ok;}';t=edit(original,a,b);p.write_text(t,encoding='utf-8');changes.append({'file':p.name,'edits':[(a,b)],'before_normalized_sha256':digest(original)})
    p=d/'setanim_xanim.inc';original=p.read_text();function=metadata.base.state.base.base.function(original,'static void ActorXAnimAcceptMetadata(')
    addition='\n#include "'+str(PROPOSAL.resolve()).replace('\\','/')+'"\n'+SPY
    t=edit(original,function,function+addition);p.write_text(t,encoding='utf-8');changes.append({'file':p.name,'edits':[(function,function+addition)],'before_normalized_sha256':digest(original)})
    p=d/'setanim_ActorGenericTransactionCore.inc';original=p.read_text();a='++old->revision;ok=1;}else{';future='++old->revision;(void)ActorXAnimAcceptLookMetadata(old,revision);ok=1;}else{';compiled=future.replace('ActorXAnimAcceptLookMetadata','LCMObservedAcceptLookMetadata')
    if integrated:
        t=edit(original,a,compiled);p.write_text(t,encoding='utf-8');changes.append({'file':p.name,'edits':[(a,compiled)],'before_normalized_sha256':digest(original)})
    source=ROOT/'tools/tests/actor_look_core_metadata_test.c';command[command.index(str(edge_source))]=str(source)
    command[command.index('/sourceDependencies')+1]=str(d/'actor-look-core-metadata-includes.json')
    command[command.index('/Fe:'+str(d/'actor-look-metadata-edges.exe'))]='/Fe:'+str(d/'actor-look-core-metadata.exe')
    command.insert(command.index('/link'),'/DLCM_INTEGRATED='+str(int(integrated)))
    mparent=d/'actor-look-metadata-edges-manifest.json';ancestor=json.loads(mparent.read_text())
    identity={'schema':1,'integrated':bool(integrated),'asan':bool(asan),'timing':False,'outside_wrapper':False,'production_changed':False,'performance_claim':False,'source_head':git_output('rev-parse','HEAD'),'source_tree':git_output('rev-parse','HEAD:src'),'production_diff_sha256':hashlib.sha256(git_bytes('diff','--binary','HEAD','--','src')).hexdigest(),'command':command,'compiler':ancestor['compiler'],
      'sources':[{'path':str(p.relative_to(ROOT)),'sha256':sha(p)}for p in (source,Path(__file__),PROPOSAL,edge_source,Path(parent.__file__),ROOT/'tools/tests/actor_look_metadata_test.c',Path(metadata.__file__))],
      'parent_manifest_sha256':sha(mparent),'parent_role':'intermediate E0027 outside-wrapper-disabled generation; final proof compiler inputs below',
      'proposal_helper_sha256':sha(PROPOSAL),'proposal_transform':{'source':a,'proposed':future,'compiled_with_transparent_observer':compiled,'exact_single_call':True},
      'fixture_main':{'source':old,'generated':new,'source_file':str(edge_source.relative_to(ROOT)),'source_normalized_sha256':digest(edge_source.read_text()),'edge_observer':edge_edit},
      'transforms':changes,'fragments':[{'path':p.name,'sha256':sha(p)}for p in sorted(d.glob('*.inc'))if p.name!='core_metadata_build.inc'],
      'scope':'post-fence helper proof only; actual source-derived Core plus declared single-call overlay; no pre-callback descriptor, no outside LMOnce wrapper, no timing/fulltick/campaign claim'}
    build_id=digest(json.dumps(identity,sort_keys=True));(d/'core_metadata_build.inc').write_text(f'#define LCM_BUILD_ID "{build_id}"\n')
    (d/'actor-look-core-metadata-manifest.json').write_text(json.dumps({**identity,'build_id':build_id},indent=2)+'\n');return command


def verify_inputs(directory):
    d=Path(directory).resolve();path=d/'actor-look-core-metadata-manifest.json';m=json.loads(path.read_text())
    if digest(json.dumps({k:v for k,v in m.items()if k!='build_id'},sort_keys=True))!=m['build_id']:raise ValueError('Core proof identity mismatch')
    for r in m['sources']:
        if sha(ROOT/r['path'])!=r['sha256']:raise ValueError('Core proof source changed')
    for r in m['fragments']:
        if sha(d/r['path'])!=r['sha256']:raise ValueError('Final proof input changed')
    for r in m['transforms']:
        t=(d/r['file']).read_text()
        for a,b in reversed(r['edits']):
            if t.count(b)!=1:raise ValueError('Nonunique proof reverse')
            t=t.replace(b,a)
        if digest(t)!=r['before_normalized_sha256']:raise ValueError('Exact Core/fixture reverse mismatch')
    t=(d/'core_metadata_base.inc').read_text();p=m['fixture_main'];a,b=p['edge_observer'];t=t.replace(b,a).replace(p['generated'],p['source'])
    if t!=(ROOT/p['source_file']).read_text():raise ValueError('Frozen edge fixture reverse failed')
    if(d/'core_metadata_build.inc').read_text()!=f'#define LCM_BUILD_ID "{m["build_id"]}"\n':raise ValueError('Compiled proof ID mismatch')
    if sha(d/'actor-look-metadata-edges-manifest.json')!=m['parent_manifest_sha256']:raise ValueError('Intermediate proof ancestor changed')
    data=json.loads((d/'actor-look-core-metadata-includes.json').read_text(encoding='utf-8-sig'))
    if Path(data['Data']['Source']).resolve()!=ROOT/'tools/tests/actor_look_core_metadata_test.c':raise ValueError('Wrong proof compiler source')
    inputs=[Path(data['Data']['Source']),*[Path(p)for p in data['Data']['Includes']]]
    required={PROPOSAL,*[d/p for p in ('core_metadata_build.inc','core_metadata_base.inc','metadata_edges_base.inc','setanim_ActorGenericTransactionCore.inc','setanim_xanim.inc','metadata_notify.inc')]}
    if not required.issubset({p.resolve()for p in inputs}):raise ValueError('Missing actual proposal compiler inputs')
    return {'manifest':m,'manifest_sha256':sha(path),'dependency':data,'compiler_inputs':[{'path':str(p),'sha256':sha(p)}for p in inputs]}


def validate_output(text):
    one=metadata.base.state.one;r=one(text,'LOOK_CORE_METADATA_RESULT ')
    fields={'schema','integrated','build_id','primary_cases','edge_cases','seam_cases','calls','forwarded','callback_free_returns','outside_wrapper','production_changed','performance_claim'}
    if set(r)!=fields or type(r['schema'])is not int or r['schema']!=1 or type(r['integrated'])is not bool or any(r[k]is not False for k in ('outside_wrapper','production_changed','performance_claim'))or type(r['build_id'])is not str or not re.fullmatch('[0-9a-f]{64}',r['build_id'])or any(type(r[k])is not int or r[k]<0 for k in ('primary_cases','edge_cases','seam_cases','calls','forwarded','callback_free_returns'))or(r['primary_cases'],r['edge_cases'],r['seam_cases'])!=(18,4,11)or r['calls']!=r['callback_free_returns']or text.splitlines().count('LOOK_CORE_METADATA_CLEANUP PASS')!=1:raise ValueError('Wrong post-fence proof result')
    primary=[json.loads(l[len('LOOK_METADATA_CASE '):])for l in text.splitlines()if l.startswith('LOOK_METADATA_CASE ')]
    edges=[json.loads(l[len('LOOK_METADATA_EDGE '):])for l in text.splitlines()if l.startswith('LOOK_METADATA_EDGE ')]
    seams=[json.loads(l[len('LOOK_CORE_METADATA_CASE '):])for l in text.splitlines()if l.startswith('LOOK_CORE_METADATA_CASE ')]
    paths=[json.loads(l[len('LOOK_CORE_METADATA_PATH '):])for l in text.splitlines()if l.startswith('LOOK_CORE_METADATA_PATH ')]
    packets=[json.loads(l[len('LOOK_CORE_METADATA_PACKET '):])for l in text.splitlines()if l.startswith('LOOK_CORE_METADATA_PACKET ')]
    if(len(primary),len(edges),len(seams),len(paths))!=(18,4,11,33):raise ValueError('Missing finite post-fence cases')
    if len(packets)!=1:raise ValueError('Missing independent expected notification packet')
    packet=packets[0];packet_ints={'entity_slot','entity_generation','entity_epoch','owner_identity','generation','ordinal','produced_ms','runtime','catalog'}
    if set(packet)!=packet_ints|{'expected_hash','actual_hash'}or any(type(packet[k])is not int or packet[k]<0 for k in packet_ints)or any(type(packet[k])is not str or not re.fullmatch('[0-9a-f]{16}',packet[k])for k in('expected_hash','actual_hash'))or packet['expected_hash']!=packet['actual_hash']or(packet['produced_ms'],packet['runtime'],packet['catalog'])!=(1000,71,73)or not packet['owner_identity']or not packet['generation']:raise ValueError('Expected/actual complete notification packet mismatch')
    names=['warm_ready0','warm_ready1','stale_revision','cold_owner','unchecked_owner','false_closure','false_command','wrong_lease','wrong_identity','callback1_revision','callback2_revision','callback2_reset','callback2_generation','callback2_publish','pending_drain','callback2_retire','all32','tree_revision_max']
    seamnames=['stale_numeric','stale_registration','stale_numeric_callback_acquire','stale_registration_callback_acquire','cold_callback_acquire','callback1_revision_acquire','tree_max_minus1','serial_max','pose_max','both_negative_flags','metadata_node_sequence']
    edgenames=['generic_max_minus1','generic_max_refused','current_false1','current_false2']
    for cases,expected in ((primary,names),(edges,edgenames),(seams,seamnames)):
        for i,(c,name)in enumerate(zip(cases,expected)):
            if type(c.get('case'))is not int or c['case']!=i or c.get('name')!=name or type(c.get('digest'))is not str or not re.fullmatch('[0-9a-f]{16}',c['digest']):raise ValueError('Wrong finite proof ordering/state digest')
            if c.get('capture',False)is not False or c.get('forwarded',False)is not False:raise ValueError('Outside wrapper was enabled')
    primary_fields={'case','name','look','acquired','capture','forwarded','digest','import_attempts','import_rows','completed_imports','active','pending','drain','current','deliver','trace','packet_hash','closure','command'}
    edge_fields={'case','name','look','acquired','capture','forwarded','digest','import_attempts','import_rows','completed_imports','look_callbacks','fault_fired','drain','current','deliver','trace','closure','command'}
    seam_fields={'case','name','look','acquired','digest','active','pending','drain','current','deliver','trace','closure','command'}
    for cases,fields,boolean,integer in ((primary,primary_fields,('look','acquired','capture','forwarded','closure','command'),('case','import_attempts','import_rows','completed_imports','active','pending','drain','current','deliver')),
          (edges,edge_fields,('look','acquired','capture','forwarded','closure','command'),('case','import_attempts','import_rows','completed_imports','look_callbacks','fault_fired','drain','current','deliver')),
          (seams,seam_fields,('look','acquired','closure','command'),('case','active','pending','drain','current','deliver'))):
        for c in cases:
            if set(c)!=fields or type(c['name'])is not str or type(c['trace'])is not str or any(type(c[k])is not bool for k in boolean)or any(type(c[k])is not int or c[k]<0 for k in integer):raise ValueError('Wrong typed Core/consumer receipt')
    for i,c in enumerate(primary):
        attempted=0 if r['integrated']and i in(0,1,2,13,16)or i in(11,12,15)else 32 if i==16 else 1
        expected={'look':i not in(10,11,12,15),'acquired':i not in(11,15,17),'capture':False,'forwarded':False,'import_attempts':attempted,'import_rows':2078*attempted,'completed_imports':0 if i==17 else attempted,
          'active':0 if i in(11,15)else 1,'pending':int(i in(5,14)),'drain':0 if i in(5,12)else 1,'current':0 if i in(11,12,15)else 3 if i==14 else 1,'deliver':int(i==14),'trace':''if i in(11,12,15)else'CCDC'if i==14 else'C',
          'packet_hash':packet['expected_hash']if i==14 else'cbf29ce484222325','closure':i not in(5,11,15),'command':i not in(6,11,15)}
        if type(c['packet_hash'])is not str or not re.fullmatch('[0-9a-f]{16}',c['packet_hash'])or any(c[k]!=v for k,v in expected.items()):raise ValueError('Wrong inherited Core/consumer state: '+c['name'])
    for i,c in enumerate(edges):
        imports=int(i==0 and not r['integrated'])
        expected={'look':i==0,'acquired':True,'capture':False,'forwarded':False,'import_attempts':imports,'import_rows':imports*2078,'completed_imports':imports,'look_callbacks':2 if i in(0,3)else 1,'fault_fired':int(i>=2),'drain':1,'current':1,'deliver':0,'trace':'C','closure':True,'command':True}
        if any(c[k]!=v for k,v in expected.items()):raise ValueError('Wrong supplemental Core refusal: '+c['name'])
    for i,c in enumerate(seams):
        expected={'look':True,'acquired':True,'pending':int(i==9),'drain':int(i!=9),'current':1,'deliver':0,'trace':'C','closure':i!=9,'command':i!=9}
        if i!=10:expected['active']=1
        if c['active']not in(0,1)or any(c[k]!=v for k,v in expected.items()):raise ValueError('Wrong new Core seam state: '+c['name'])
    primary_calls=[1,1,2,1,1,1,1,1,1,1,0,0,0,1,1,0,32,1]
    primary_forward=[1,1,2,0,0,0,0,0,0,0,0,0,0,1,0,0,32,0]
    expected_paths={name:(calls,forward)for name,calls,forward in zip(names,primary_calls,primary_forward)}
    expected_paths.update({name:(int(i==0),int(i==0))for i,name in enumerate(edgenames)})
    expected_paths.update({name:(3 if i==10 else 1,0 if i in (0,1,9)else 3 if i==10 else 1)for i,name in enumerate(seamnames)})
    if len({p.get('name')for p in paths})!=33:raise ValueError('Duplicate proof path')
    for p in paths:
        if set(p)!={'name','calls','forwarded','callback_free_returns'}or p['name']not in expected_paths or any(type(p[k])is not int or p[k]<0 for k in ('calls','forwarded','callback_free_returns')):raise ValueError('Invalid Core path observation')
        calls,forward=expected_paths[p['name']];expected=(calls,forward,calls)if r['integrated']else(0,0,0)
        if(p['calls'],p['forwarded'],p['callback_free_returns'])!=expected:raise ValueError('Wrong post-fence eligibility path: '+p['name'])
    if r['calls']!=sum(p['calls']for p in paths)or r['forwarded']!=sum(p['forwarded']for p in paths):raise ValueError('Core helper observations do not reconcile')
    return {'result':r,'primary':primary,'edges':edges,'seams':seams,'paths':paths,'packets':packets}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--main',type=Path,required=True);p.add_argument('--build-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    if os.name!='nt'or os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86'or not shutil.which('cl'):p.error('Use MSVC x86 environment')
    root=a.build_root.resolve();out=a.output.resolve();a.main=metadata.validate_main(a.main)
    if root==ROOT or root in ROOT.parents or root.is_relative_to(ROOT/'src')or root.is_relative_to(ROOT/'.git')or root.is_relative_to(a.main.parent):p.error('Protected output')
    if root.exists()and any(root.iterdir())or out.exists():p.error('Use new build root/report')
    root.mkdir(parents=True,exist_ok=True);out.parent.mkdir(parents=True,exist_ok=True);report={'status':'running','source_parent':git_output('rev-parse','HEAD'),'production_changed':False,'performance_claim':False,'steps':[],'builds':[],'results':[],'resource_inputs':[]}
    try:
        api=windows_api()
        for config,asan,rounds in (('canonical',False,4),('asan',True,1)):
            for integrated in (False,True):
                side='proposed'if integrated else'control';d=root/config/side;d.mkdir(parents=True);command=build_command(d,integrated,asan);step=measure(command,d,'compile',api);step.update(phase='compile',config=config,side=side);report['steps'].append(step)
                if step['exit_code']:raise RuntimeError('Core proof build failed: '+str(d))
                exe=d/'actor-look-core-metadata.exe';require_x86(exe);inputs=verify_inputs(d);report['builds'].append({'config':config,'side':side,'path':str(exe),'sha256':sha(exe),'inputs':inputs})
                with metadata.prepare_assets(a.main,d,report)as cwd:
                    for repeat in range(rounds):
                        step=measure([str(exe)],d,'functional-'+str(repeat+1),api,cwd=cwd);step.update(phase='functional',config=config,side=side,round=repeat+1);report['steps'].append(step)
                        if step['exit_code']or Path(step['stderr']).read_bytes():raise RuntimeError('Core proof child failed: '+str(d))
                        checked=validate_output(Path(step['stdout']).read_text());m=inputs['manifest']
                        if(checked['result']['integrated'],checked['result']['build_id'])!=(integrated,m['build_id']):raise ValueError('Wrong compiled Core proof identity')
                        report['results'].append({'config':config,'side':side,'round':repeat+1,'validation':checked})
                if sha(exe)!=report['builds'][-1]['sha256']or verify_inputs(d)!=inputs:raise ValueError('Core proof retained inputs changed')
        omit={'capture','forwarded','import_attempts','import_rows','completed_imports'}
        comparable=lambda v:{key:[{k:x for k,x in row.items()if k not in omit}for row in v[key]]for key in('primary','edges','seams')}
        reference=comparable(report['results'][0]['validation'])
        if any(comparable(row['validation'])!=reference for row in report['results']):raise ValueError('Full dense/sparse/consumer differential mismatch')
        if any(row['validation']['packets']!=report['results'][0]['validation']['packets']for row in report['results']):raise ValueError('Complete packet identity/generation differential mismatch')
        for context in report['resource_inputs']:
            if not context['temporary_assets_removed']or Path(context['working_directory']).exists():raise ValueError('Original private resources not removed')
        report.update(status='passed',decision='ACCEPTED_BOUNDED_CORE_COMMIT_PROOF',primary_cases=18,edge_cases=4,seam_cases=11,functional_children=len(report['results']))
    except BaseException as e:report.update(status='failed',error=type(e).__name__+': '+str(e));print(report['error'],file=sys.stderr)
    finally:out.write_text(json.dumps(report,indent=2)+'\n')
    print(report['status'].upper()+' '+str(out));return 0 if report['status']=='passed'else 1


if __name__=='__main__':sys.exit(main())
