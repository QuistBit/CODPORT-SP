"""Build the E0330 route CGAME with voice packet and result observation."""
from pathlib import Path
import sys
import types

ROOT=Path.cwd()
DOCS=ROOT/"docs/optimization/native-game-runtime/evidence"
earlier=DOCS/"iteration-0328/build_route_cgame.py"
source=earlier.read_text(encoding="utf-8").replace(
    'WORK = Path(__file__).resolve().parent',
    'WORK = OLD_WORK')
assert 'OLD_WORK' in source
namespace={"__file__":__file__,"OLD_WORK":Path(__file__).resolve().parent}
exec(compile(source.rsplit('namespace["main"]()',1)[0],str(earlier),"exec"),namespace)
build=namespace["namespace"]
copy_inputs=namespace["copy_inputs"]


def observed_copy(source,destination,**kwargs):
    copied=copy_inputs(source,destination,**kwargs)
    path=copied/"cgame/cg_cod1_voice.inc"
    text=path.read_text(encoding="utf-8")
    mark=' if(!C1V_DecodePacket(C1V_ARGC,a,&packet)||packet.sound.sound.epoch!=epoch||!CGV_Scope()||!CGV_Current(epoch,inc)||packet.sound.sound.sequence<=cgvSequence)return;cgvSequence=packet.sound.sound.sequence;'
    assert text.count(mark)==1
    text=text.replace(mark,''' if(!C1V_DecodePacket(C1V_ARGC,a,&packet)||packet.sound.sound.epoch!=epoch)return;
 {
  const int scope=CGV_Scope();
  CG_Printf("[E0331 CG_RECEIVE] owner=%u generation=%u sequence=%llu time=%d scope=%d\\n",
   packet.sound.sound.entity,packet.sound.generation,
   (unsigned long long)packet.sound.sound.sequence,cg.time,scope);
  if(!scope||!CGV_Current(epoch,inc)||packet.sound.sound.sequence<=cgvSequence)return;
 }
 cgvSequence=packet.sound.sound.sequence;''')
    mark='if(C1V_ControlEncode(text,sizeof(text),&report,command))trap_SendClientCommand(text);'
    assert text.count(mark)==1
    text=text.replace(mark,'''if(C1V_ControlEncode(text,sizeof(text),&report,command)){
 CG_Printf("[E0331 CG_FINISH] owner=%u generation=%u sequence=%llu time=%d duration=%d result=%c\\n",
  (unsigned)report.identity.entity,(unsigned)report.identity.generation,
  (unsigned long long)report.identity.sequence,cg.time,duration,command);
 trap_SendClientCommand(text);
 }''')
    path.write_text(text,encoding="utf-8",newline="\n")
    return copied


old=build["shutil"]
build["shutil"]=types.SimpleNamespace(**vars(old))
build["shutil"].copytree=observed_copy
build["main"]()
