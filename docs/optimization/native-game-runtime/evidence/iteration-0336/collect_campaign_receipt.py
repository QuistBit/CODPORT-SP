"""Summarize one ordinary campaign attempt from the owned runtime receipt and key output."""
import argparse
import hashlib
import json
from pathlib import Path
import re

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("out",type=Path)
parser.add_argument("--trials",nargs="+",default=("e0330-full-safe","e0330-full-continuous"))
args=parser.parse_args()
root=Path("build/native-campaign-runtime")
tool=Path("build/native-game-runtime/iteration-0335")
key=re.compile(
    rb"Server: (?:training|us_intro|pathfinder)\b|\[R229\]|\[Campaign\]|"
    rb"\[GSC R77\] (?:prepared|started|.*failed)|\[E0337 UI\].*start=1|"
    rb"gotsniper\b|\bsniper[12]\b|got[12]carbine\b|\bcarbine[12]\b|"
    rb"\[R226\] GRENADE_TARGET|us_introbrief_foley(?:[1-9]|1\d|2[0-2])\b|PATHFINDER_OBJ"
)
voice = re.compile(rb"voice start.*owner=0 tick=(\d+) seq=(\d+) alias=us_introbrief_foley(\d+)\b")
sounddone = re.compile(rb"sound completion.*owner=0 tick=(\d+) seq=(\d+) event=sounddone woken=(\d+)")
changes={"original_assets_unchanged","original_runtime_unchanged","runtime_unchanged","steam_inputs_unchanged","mesa_inputs_unchanged"}


def pin(path):
    raw=path.read_bytes()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def parse(trial):
    folder=root/trial
    status=folder/"report.json"
    supervisor=json.loads(status.read_bytes())
    console=folder/"profile/main/console.log"
    milestones=[]
    for number,line in enumerate(console.open("rb"),1):
        if line.startswith(b"[E0331 PCM]"):
            continue
        if key.search(line):
            milestones.append(dict(line=number,text=line.decode("cp1252","replace").strip()[:1000]))
    parts={}
    for p in sorted(tool.glob(f"{trial}-*.log")):
        selected=[]
        for line in p.read_text(encoding="utf-8",errors="replace").splitlines():
            if any(marker in line for marker in ("RIFLE RANGE PASSED","CARBINE RANGE PASSED","SMG","THOMPSON AND SWITCHED",
                    "STOCK GRENADE THROWN","PLANT INPUT","FIRST RETREAT","PLANT AND BACKWARD RETREAT",
                    "ADDITIONAL RETREAT","CHARGE OBJECTIVE PASSED","FINAL TRAINING TRIGGER APPROACH")):
                selected.append(line)
        parts[p.name.removeprefix(trial+"-")]=dict(raw=pin(p),receipts=selected)
    data=console.read_bytes()
    parts_by_map=re.split(rb"^Server: (\w+)\r?$",data,flags=re.M)
    intro=next((section for name,section in zip(parts_by_map[1::2],parts_by_map[2::2]) if name.lower()==b"us_intro"),b"")
    done={int(seq):(int(tick),int(tasks)) for tick,seq,tasks in sounddone.findall(intro)}
    authored_sounds=[dict(alias=int(alias),sequence=int(seq),started=int(tick),completed=done.get(int(seq)))
                     for tick,seq,alias in voice.findall(intro)]
    return dict(
        authored_sounds=authored_sounds,
        experiment=supervisor["experiment"], head=supervisor["source_head"], src=supervisor["production_src_tree"],
        status=supervisor["status"], cleanup=dict(owned_child_reaped=supervisor.get("process",{}).get("owned_child_reaped"),
            **{name:supervisor.get(name) for name in sorted(changes)}),
        modules={p["name"]:dict(bytes=p["bytes"],sha256=p["sha256"]) for p in supervisor["runtime_inputs"]},
        maps=re.findall(r"^Server: (\w+)",console.read_text(encoding="cp1252",errors="replace"),re.M),
        logs={"supervisor":pin(status),"console":pin(console)}, driver=parts,milestones=milestones
    )


evidence={trial:parse(trial) for trial in args.trials}
args.out.write_text(json.dumps(evidence,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
for trial,info in evidence.items():
    print(trial,info["status"],info["maps"],len(info["milestones"]))
