from pathlib import Path
import sys,hashlib,subprocess,json
root=Path(__file__).resolve().parent
game=Path(sys.argv[1]).resolve()/'src/game'
work=Path(sys.argv[2]).resolve()
pins={'g_main.c':'9FD1D6EAF1857366C8A321C123F96648F1E728B46FA20D2C36558C242653089C',
      'gsc_host/g_cod1_gsc_test.c':'1C3E068FB1239EEF806BC83F7256B9CFA5AB9D793942E59A412646FF974E825D',
      'gsc_host/g_cod1_actor_map_clock.inc':'59DC6896244BDC2248902B3F680DAC40F85248E179339C3F754745FF1AE5C312'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def get(n):return (root/n).read_text('utf-8-sig')
def once(s,a,b):
 if s.count(a)!=1:raise ValueError(a)
 return s.replace(a,b)
def overlay():
 for n,h in pins.items():
  if sha(game/n)!=h:raise ValueError(n)
 main,host,actor=[(game/n).read_text('latin1') for n in pins]
 wip='#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP\n'
 sig='void G_RunThink( gentity_t *ent ) {'
 i=main.index(sig)
 j=main.index('\n}',i)+2
 original=main[i:j]
 inner=once(original,sig,'static void C141Think(gentity_t *ent,const C141Seal*p){')
 script='G_Script_ScriptRun( ent );'
 inner=once(inner,script,script+'\n        C141End(p);')
 replacement=wip+get('origin.h')+get('entity.inc')+inner+'\n'+sig+'\n C141Think(ent,NULL);\n}\n#else\n'+original+'\n#endif'
 main=once(main,original,replacement)
 main=once(main,'level.time = levelTime;\n    g_frameSliceStage = G_FRAME_PREPARE;', 'level.time = levelTime;\n'+wip+'    C141Open();\n#endif\n    g_frameSliceStage = G_FRAME_PREPARE;')
 tail='\n#endif\n\tG_RunThink( ent );\n}'
 main=once(main,tail,'\n    { C141Seal ticket; if(C141Reserve(ent,&ticket)){C141Think(ent,&ticket);return;} }'+tail)
 anchor='#include "g_cod1_map_controller_frame.inc"'
 start='    GscTestCheckCompleted(); GscTestLeave();\n    Cod1LoadProfileMark( &startupProfile, "startup_finalize" );'
 decl='static void GscTestStartPrepared(int levelTime){'
 host=once(host,decl,get('stamp.inc')+decl)
 host=once(host,start,start.replace('GscTestLeave();','C141Started(levelTime); GscTestLeave();'))
 host=once(host,anchor,anchor+'\n'+get('origin.h')+get('host.inc'))
 # Generate an independent read-only projection of the E0654 owner predicate.
 # Never forge C1MCRequest or grant access to ActorMapClockCurrent.
 a=actor.index('static int ActorMapClockOwner(')
 b=actor.index('static int ActorMapClockCurrent(',a)
 body=actor[actor.index('    const cod1ActorLease_t*l=',a):b]
 i=body.index('q->now!=')
 j=body.index('cod1NativeAnimEnabled',i)
 body=body[:i]+body[j:]
 body=body.replace('q->binding','(*k)').replace('o->owner.','row->')
 if 'q->' in body or 'o->' in body:raise ValueError('unknown owner dependency')
 actor=actor[:b]+get('origin.h')+'static int C141Owner(const C1MCBinding*k,const C1MCPrepared*row){\n'+body+get('actor.inc')+actor[b:]
 names=dict(zip(pins,(main,host,actor)))
 entity='gsc_host/g_cod1_entity_host.c'
 assert sha(game/entity)=='ECBA36CC1443FB3209C3AA0B63BA5AECF9C822827EB69179D0CE7757140CF262'
 names[entity]=(game/entity).read_text('latin1')
 return names,inner
def run():
 files,inner=overlay()
 mode=sys.argv[3]
 out=work/sys.argv[4]
 if out.parent.resolve()!=work or work!=Path('build/worker/x41').resolve():raise ValueError('private output only')
 data={n:s.encode('latin1') for n,s in files.items()}
 data['gate.c']=(get('fixture.inc')+get('origin.h')+get('entity.inc')+get('stamp.inc')+get('host.inc')+inner+get('cases.inc')).encode('ascii')
 if mode=='verify':
  for n,b in data.items():assert (out/n).read_bytes()==b,n
  assert (out/'build.rc').read_text()=='0'
  assert (out/'test.rc').read_text()=='0'
  assert 'PASS' in (out/'test.log').read_text()
  assert json.loads((root/'receipt.json').read_text('utf-8-sig'))==receipt(out,data)
  print('verified',out.name)
  return
 assert mode=='probe'
 out.mkdir()
 for n,b in data.items():
  (out/n).parent.mkdir(exist_ok=True)
  (out/n).write_bytes(b)
 setup=r'call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvars32.bat" >nul || exit /b 1'
 cl='cl /nologo /std:c11 /MP1 /Od /MT /D_CRT_SECURE_NO_WARNINGS /DCOD1_GSC_TEST_WIP=1 '
 incl=' '.join('/I"'+str(p)+'"' for p in (game,game/'gsc_host',game.parent/'botlib',game.parent/'qcommon',game.parent))
 commands=['@echo off',setup,cl+'/W3 gate.c /Fe:gate.exe || exit /b 1']
 for n in files:
  if n.endswith('.c'):commands.append(cl+'/Zs /DGAMEDLL /DCOD1_GSC_R216_GAMEPLAY_WIP=1 /DCOD1_DIRECT_FOG_WIP=1 '+incl+' '+n+' || exit /b 1')
 (out/'one.cmd').write_text('\n'.join(commands)+'\n')
 for label,cmd in [('build',['cmd.exe','/d','/c','one.cmd']),('test',['gate.exe'])]:
  r=subprocess.run(cmd if label=='build' else [str(out/'gate.exe')],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,cwd=out)
  (out/(label+'.rc')).write_text(str(r.returncode))
  (out/(label+'.log')).write_bytes(r.stdout)
  print(r.stdout[:1200].decode(errors='replace'))
  if r.returncode:raise SystemExit(r.returncode)
 (root/'receipt.json').write_text(json.dumps(receipt(out,data),indent=2)+'\n')
def receipt(out,data):
 return dict(inputs=pins,outputs={n:sha(out/n) for n in list(data)+['build.log','test.log','test.rc','build.rc']})
if __name__=='__main__':run()
