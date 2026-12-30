"""Produce two isolated A38 replacements. Input files are never written."""
from pathlib import Path
import argparse
import hashlib

if not __debug__:
    raise RuntimeError("run without -O")

FACE = "cg_cod1_face_unmounted_actor.inc"
RESET = "cg_cod1_turret_actor.inc"
PINS = {
    FACE: "9ab4e8bfe0f111a94fbaf41599c77f1b58c21ff3db3b3c2a63077c73f11a3ef7",
    RESET: "31507b312301c031786b9dd52b7aebb2ae5bae9127b46eb13e3fd215fd7b4f63",
    "cg_cod1_shared_client_frame.inc": "fcb86a586c01f3c6b6c2207616739076574a8bda6adc8b7136e28f83cae5495a",
    "cg_ents.c": "02bba6a5f6644604f8161ee795b4ab56d0a03a18beb8e5ee567244115fe74d20",
}


def patch(src):
    observer = Path(__file__).with_name("observer.inc").read_text("utf-8-sig")
    out = {}
    for name, pin in PINS.items():
        raw = (src/name).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == pin, name
        if name not in (FACE, RESET):
            continue
        edits = [
            ("static void A28Flush(void){", "static void X71Flush(void);"),
            (" A38Flush();", " X71Flush();"),
        ] if name == RESET else [
            ("static void A28Accepted(", observer),
            (" if(!cent||!cg.snap||!cgs.cod1MapEntities||cgfa4Busy)return 1;",
             " X71Row x71row;int x71pending=0;"),
            ("        profilePart=CGAP32_Start();CG_BlendActorPose(",
             "        x71pending=X71Take(&x71row,cent,r,s,&state,&second->pose);"),
            (" A30CG(s,12,1);\n profilePart=CGAP32_Start();ok=trap_R_AddCod1TurretActorToScene(&state)", """ if(!a28blend)x71pending=X71Take(&x71row,cent,r,s,&state,NULL);
 if(x71pending&&!X71Copy(x71row.x,x71row.x+76,&state,s)){x71.bad=1;x71pending=0;}"""),
            (" if(ok&&shared){", """ if(x71pending){
    if(!ok||x71.count>=X71_CAP)x71.bad=1;
    else x71.rows[x71.count++]=x71row;
 }"""),
        ]
        data = raw
        for anchor, text in edits:
            key = anchor.encode()
            assert data.count(key) == 1, anchor
            data = data.replace(key, (text+"\n").encode()+key)
        restored = data
        for anchor, text in reversed(edits):
            restored = restored.replace((text+"\n"+anchor).encode(), anchor.encode(), 1)
        assert restored == raw
        out[name] = data
        print(name, len(data)-len(raw), hashlib.sha256(data).hexdigest())
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cgame", type=Path)
    p.add_argument("--out", type=Path)
    args = p.parse_args()
    outputs = patch(args.cgame)
    if args.out:
        args.out.mkdir(parents=True, exist_ok=False)
        for name, data in outputs.items():
            (args.out/name).write_bytes(data)
