"""Replay wall/frame/server/Windows counters of the ordinary full Training compact geometry candidate."""
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;folder=HERE/'timing'
sys.path.insert(0,str(HERE.parents[2]/'training'))
from verify import sources,full_receipt,frame_stats
receipt,hz,swaps=sources(folder)
for key,value in {"r_smp":0,"r_privateActorCompact":1,"r_privateLodCount":-1,"r_privateLodCapture":0,"r_cod1ActorLod":1}.items():
    evidence=receipt["readback"][key]
    assert evidence and all(f'"{key}" is:"{value}^7"' in row for _,row in evidence)
data=full_receipt(folder)
report={"M1":frame_stats(swaps,*data["to_M1"]["qpc"],hz),
        "victory":frame_stats(swaps,*data["to_victory_ui"]["bounds_qpc"],hz),
        "full_route":data}
path=folder/"result.json"
if sys.argv[1:]==['--write']:path.write_text(json.dumps(report,indent=2)+"\n",encoding='utf8')
else:assert json.loads(path.read_bytes())==report
print("ordinary compact Training timings verified")
