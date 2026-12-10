"""Index named event-to-GetEye call sites using read-only installed GSC archives.

The receipt contains identities and call-site metadata. It does not publish GSC
source or claim that a lexical edge executes under a controller's issued drain.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
from zipfile import ZipFile

FUNCTION = re.compile(r"(?m)^([a-zA-Z_]\w*)[ \t]*\(([^\r\n;]*)\)\s*\{")
COMMENT = re.compile(r'"(?:\\.|[^"\\])*"|//[^\r\n]*|/\*[\s\S]*?\*/')
CALL = re.compile(r'\b(waittill\w*|notify|setflaggedanim[a-z]*)\s*\(\s*"(look now|eyes look now|shootdone)"', re.I)
EYE = re.compile(r"\b([\w.]+)\s+geteye\s*\(", re.I)
OVERRIDE = re.compile(r"\bposOverrideEntity\s*=(?!=)", re.I)
COMBAT = "animscripts/combat.gsc"
TRUCK = "animscripts/scripted/truckride_backoftruck.gsc"
LOOK = "animscripts/look.gsc"
SHARED = "animscripts/shared.gsc"
TRAINING = "maps/training.gsc"
MAP_ANIM = "maps/_anim.gsc"
SCOPED = {COMBAT, TRUCK, LOOK, SHARED, TRAINING, MAP_ANIM}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def modules(main):
    effective = {}
    for archive in sorted(main.glob("*.pk3")):
        with ZipFile(archive) as reader:
            for entry in reader.infolist():
                name = entry.filename.lower()
                if name.endswith(".gsc"):
                    raw = reader.read(entry)
                    effective[name] = (archive.name, raw)
    return effective


def without_comments(raw):
    return COMMENT.sub(lambda m: m[0] if m[0].startswith('"') else
                       "".join(c if c in "\r\n" else " " for c in m[0]),
                       raw.decode("latin-1"))


def line(text, position):
    return text.count("\n", 0, position) + 1


def spans(text):
    functions = list(FUNCTION.finditer(text))
    for index, match in enumerate(functions):
        end = functions[index+1].start() if index+1<len(functions) else len(text)
        yield match, end


def index(main):
    effective = modules(main)
    reads, events, calls, roots, look_eyes, training_links = {}, [], [], {}, [], []
    for name, (archive, raw) in sorted(effective.items()):
        text = without_comments(raw)
        if name in SCOPED:
            reads[name] = dict(archive=archive, bytes=len(raw), sha256=sha(raw))
        functions = [m for m,_ in spans(text)]
        for m in CALL.finditer(text):
            event = m[2].lower()
            if event == "shootdone" and name not in {COMBAT, TRUCK}:
                continue
            parent = next((f[1] for f in reversed(functions) if f.start()<m.start()), None)
            events.append(dict(module=name, function=parent, line=line(text,m.start()),
                               call=m[1].lower(), event=event))
        if name == LOOK:
            for f,end in spans(text):
                if f[1].lower()=="lookattarget":
                    look_eyes.extend(dict(line=line(text,f.end()+m.start()),receiver=m[1])
                                     for m in EYE.finditer(text[f.end():end]))
                if f[1].lower() not in ("lookthread","waitforeyesonlylook"):
                    continue
                call = next(re.finditer(r"\blookAtTarget\s*\(", text[f.end():end], re.I))
                calls.append(dict(module=name, function=f[1], callee="lookAtTarget",
                                  line=line(text,f.end()+call.start())))
        if name in {TRAINING, MAP_ANIM}:
            for f,end in spans(text):
                if f[1].lower() not in ("go_gate","foley","lookat"):
                    continue
                pos=f.end()
                for m in re.finditer(r"\b(?:lookAtEntity|lookAtPosition)\s*\(",text[pos:end],re.I):
                    training_links.append(dict(module=name,function=f[1],line=line(text,pos+m.start())))
        target = {COMBAT:"doautofire",TRUCK:"shootvolley"}.get(name)
        if target:
            for f,end in spans(text):
                if f[1].lower()!=target:
                    continue
                pos=f.end()
                body=text[pos:end]
                eyes=[dict(line=line(text,pos+m.start()), receiver=m[1]) for m in EYE.finditer(body)]
                roots[name]=dict(function=f[1], line=line(text,f.start()), eyes=eyes,
                                 override_formal="posoverrideentity" in {p.strip().lower() for p in f[2].split(",")},
                                 override_assignments=[line(text,pos+m.start()) for m in OVERRIDE.finditer(body)])
            if name==TRUCK:
                roots[name]["local_shootvolley_sites"]=[
                    dict(line=line(text,m.start()), arguments=len([x for x in m[1].split(",") if x.strip()]))
                    for m in re.finditer(r"(?i)(?<!:)\bShootVolley\s*\(([^\r\n)]*)\)",text)
                    if text[text.rfind("\n",0,m.start())+1:m.start()].strip()]
    assert len(effective)==809 and set(reads)==SCOPED
    assert roots[COMBAT]["eyes"]==[dict(line=277,receiver="posOverrideEntity")]
    assert not roots[COMBAT]["override_formal"] and not roots[COMBAT]["override_assignments"]
    assert roots[TRUCK]["eyes"]==[dict(line=115,receiver="posOverrideEntity")]
    assert roots[TRUCK]["override_formal"] and roots[TRUCK]["local_shootvolley_sites"]==[dict(line=44,arguments=1)]
    assert {x["line"] for x in calls}=={38,50}
    assert [x["line"] for x in events if x["event"]!="shootdone" and x["call"]=="notify"]==[106,110,131,135]
    assert {x["line"] for x in training_links if x["module"]==TRAINING}=={304,316,1630,1640,1642}
    assert [x["line"] for x in training_links if x["module"]==MAP_ANIM]==[951]
    return dict(effective_modules=len(effective), source_inputs=reads, events=events,
                look_calls=calls, look_eye_receivers=look_eyes, training_look_links=training_links,
                override_receivers=roots, scope="lexical evidence only")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args=parser.parse_args()
    args.out.write_text(json.dumps(index(args.main),indent=2)+"\n",encoding="utf-8",newline="\n")
