"""Corroborate bounded original NODES/Look call sites and current source pins.

This verifies inspected bytes/table/operands; it does not decode or execute a
VM, infer a complete call graph, supply a pose, or emulate native state.
"""
from pathlib import Path
import argparse,hashlib,json,struct,subprocess
ROOT=Path(__file__).resolve().parents[5]
EXPECTED_GAME='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
SPANS=[
 ('registry_nodes',0x89590,8,'08dcf191d5f2a33d5a8a5a61dc4a9e2cd5e3c6984e750f27af652ab6d6e29669'),
 ('registered_nodes_wrapper',0x67380,0x84,'05e6dcad82827a4209ac71b10e3152b6293860515d253b76bf7b7b25311e3d4a'),
 ('nodes_command_helper',0x5ea40,0xe6,'0aeda428651bc312b6ebce5bebca9e3ef184385a35ae3d572328df588354a3cc'),
 ('look_step_entry_gates',0x5ed40,0x5b,'1c09591115db44b307488d5502ab1e87e891027d64bfabfab78905b9255a96a6'),
 ('AI_look_call_join',0x4e6ac,0x3c,'a4f26286de2529b01bd75e15e63321525dd099771bbeb37f9d3e40c4bbd49538')]
SOURCES=['src/game/gsc_host/g_cod1_actor_generic_host.inc','src/game/gsc_host/g_cod1_actor_look_host.inc','src/game/bg_cod1_actor_look14.h','src/game/gsc_host/g_cod1_actor_phase_command.inc','src/game/gsc_host/g_cod1_actor_phase_command.h','src/game/gsc_host/g_cod1_training_turret_host.inc','src/game/cod1_gsc/gsc_vm_r232_actor_look.inc']
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--game',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args();assert not a.output.exists()
 b=a.game.read_bytes();assert sha(b)==EXPECTED_GAME;pe=struct.unpack_from('<I',b,60)[0];assert b[pe:pe+4]==b'PE\0\0';n=struct.unpack_from('<H',b,pe+6)[0];opt=pe+24;assert struct.unpack_from('<H',b,opt)[0]==0x10b;assert struct.unpack_from('<I',b,opt+28)[0]==0x20000000
 ss=opt+struct.unpack_from('<H',b,pe+20)[0];sections=[struct.unpack_from('<IIII',b,ss+40*i+8)for i in range(n)]
 def read(r,l):
  for vs,rv,rs,rp in sections:
   if rv<=r and r+l<=rv+rs:return b[rp+r-rv:rp+r-rv+l]
  raise ValueError('Outside raw-backed section')
 def direct(site,target):assert read(site,1)==b'\xe8'and site+5+struct.unpack('<i',read(site+1,4))[0]==target
 def indirect(site,address):assert read(site,6)==b'\xff\x15'+struct.pack('<I',address)
 spans=[]
 for name,r,l,h in SPANS:assert sha(read(r,l))==h;spans.append(dict(name=name,RVA=f'{r:08x}',bytes=l,sha256=h))
 assert struct.unpack('<II',read(0x89590,8))==(0x2008c948,0x20067380);assert read(0x8c948,len(b'setlookatanimnodes\0'))==b'setlookatanimnodes\0';assert read(0x67403,1)==read(0x5eb25,1)==b'\xc3'
 for site,argsite,index in [(0x673d8,0x673d6,0),(0x673e3,0x673df,1),(0x673ee,0x673ea,2)]:indirect(site,0x200e9940);assert read(argsite,2)==bytes([0x6a,index])
 direct(0x673f7,0x5ea40)
 for site in (0x5ea94,0x5eab4,0x5eaf2):indirect(site,0x200a4834)
 for site,kind in [(0x5ea8c,0x61),(0x5eab2,0x61),(0x5eaf0,0x6d)]:assert read(site,2)==bytes([0x6a,kind])
 assert read(0x5eb0c,1)==b'\xa1'and struct.unpack('<I',read(0x5eb0d,4))[0]==0x202db258
 assert read(0x5eb14,6)==b'\x89\x86'+struct.pack('<I',0x210)
 direct(0x4e6e3,0x5ed40);assert read(0x4e6b1,2)==b'\xeb\x30'
 # Only manually qualified aligned call sites are accepted. A file-wide E8
 # candidate search alone does not establish a complete native call graph.
 direct(0x4e6ac,0x66830)
 current=[]
 for relative in SOURCES:
  raw=(ROOT/relative).read_bytes();current.append(dict(path=relative,bytes=len(raw),sha256=sha(raw)))
 generic=(ROOT/SOURCES[0]).read_text();look=(ROOT/SOURCES[1]).read_text();kernel=(ROOT/SOURCES[2]).read_text()
 assert 'ActorLookStateOnlyProposal(mutate,user)'in generic and 'ActorPhaseCommandBegin(old,now,&phaseOwner)'in generic
 assert 'static const char*const names[3]={"look_straight","look_left","look_right"}'in look
 assert 'Q_stricmp(cod1GenericNames[nodes[i]].name,names[i])'in look
 assert 'if(now==cod1ActorLookClocks[index].tick){ok=1;goto done;}'in look
 assert 'if(m.q.method==GSC_ACTOR_LOOK_NODES){cod1ActorLookClocks[c.lease.actorIndex].epoch=c.entity.epoch;cod1ActorLookClocks[c.lease.actorIndex].lease=c.lease.serial;cod1ActorLookClocks[c.lease.actorIndex].tick=m.q.now_ms;}'in look
 assert 'C1AL14_Nodes('in kernel and 'Step is one original AI update'in kernel
 result=dict(schema=1,status='NODES_NATIVE_COMMAND_AND_PORT_PHASE_BOUNDARIES_QUALIFIED_STATIC',original_GAME_sha256=EXPECTED_GAME,spans=spans,closed_original_functions=2,current_sources=current,actual_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),original_native_execution=False,whole_frame_order_accepted=False,pose_provider_supplied=False,full_Look_family_accepted=False,limitations=['Hashes/operands corroborate manual bounded disassembly, not a decoder/emulator/semantic execution.','Two closed functions are wrapper/helper; entry gates and AI join are bounded regions. No full AI/VM call-graph coverage claim.','Original VM/AI same-tick order, actual scripted/current pose provider and named cancellation remain separate requirements.'])
 a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(status=result['status'],spans=len(spans),closed_original_functions=2,original_native_execution=False)))
if __name__=='__main__':main()
