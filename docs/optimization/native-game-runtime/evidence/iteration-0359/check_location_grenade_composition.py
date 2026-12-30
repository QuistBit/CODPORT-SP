"""Check which order applies the grenade and DObj queues to the same source."""
import argparse
from pathlib import Path
import difflib
import json
import subprocess

root=Path("build/native-game-runtime/iteration-0359")
evidence=Path("docs/optimization/native-game-runtime/evidence")
parent="d6485798dbb7cb142ad1e275746d026f3246f1c6"
grenade=[
    "0344/noncapsule-world-sight", "0345/noncapsule-entity-sight", "0346/noncapsule-server-sight",
    "0347/paired-grenade-arc", "0348/grenade-map-hints", "0349/prepared-grenade-actor",
    "0351/native-grenade-creation",
]
dobj=[
    "0353/dobj-box-trace", "0355/server-model-collision-owner", "0356/dobj-bulk-pose",
    "0357/server-dobj-frame-work", "0358/paired-dobj-physical-pose",
]

def run(*args,check=True):
    return subprocess.run(["git",*map(str,args)],capture_output=True,check=check)

def paths(group):
    return [evidence/f"iteration-{name}.patch" for name in group]

def touched(patches):
    return {row.split("\t")[2] for patch in patches for row in
            run("apply","--numstat",patch).stdout.decode().splitlines()}

def canonical(path):
    return path.read_bytes().replace(b"\r\n",b"\n")

def seed(staging,files):
    staging.mkdir()
    for path in files:
        spec=f"{parent}:{path}"
        if run("cat-file","-e",spec,check=False).returncode:
            continue
        target=staging/path
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(run("show",spec).stdout)

def apply(staging,patches,authored_zero_context=False):
    stages=[]
    for proposal in patches:
        flags=["--unidiff-zero","--whitespace=nowarn"] if authored_zero_context else ["--whitespace=error-all"]
        result=run("apply","--directory="+staging.as_posix(),*flags,proposal,check=False)
        row={"patch":proposal.name,"applied":result.returncode==0}
        stages.append(row)
        if result.returncode:
            row["errors"]=[line.replace(staging.as_posix()+"/","") for line in result.stderr.decode().splitlines()]
            break
    return stages

def anchored_patch(path,after,files):
    with path.open("wb") as file:
        for name in sorted(files):
            spec=f"{parent}:{name}"
            existing=run("cat-file","-e",spec,check=False).returncode==0
            before=run("show",spec).stdout if existing else b""
            changed=canonical(after/name)
            if before==changed:
                continue
            file.write(f"diff --git a/{name} b/{name}\n".encode())
            if not existing:
                file.write(b"new file mode 100644\n")
            diff=difflib.diff_bytes(difflib.unified_diff,before.splitlines(keepends=True),
                changed.splitlines(keepends=True),(f"a/{name}" if existing else "/dev/null").encode(),f"b/{name}".encode())
            for line in diff:
                file.write(line if line.endswith(b"\n") else line+b"\n\\ No newline at end of file\n")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference",type=Path,help="optional retained E0353 compiler input tree")
    args=parser.parse_args()
    gr=paths(grenade)
    db=paths(dobj)+[root/"physical-dobj-location-trace.patch"]
    ga,da=touched(gr),touched(db)
    all_files=ga|da
    first=root/"order-grenade-dobj"
    second=root/"order-dobj-grenade"
    seed(first,all_files)
    seed(second,all_files)
    g=apply(first,gr,authored_zero_context=True)
    assert len(g)==len(gr) and all(row["applied"] for row in g)
    if args.reference:
        for name in ga:
            assert canonical(first/name)==canonical(args.reference/name),name
    anchor=root/"private-grenade-anchored.patch"
    anchored_patch(anchor,first,ga)
    forward=apply(first,db)
    reverse=apply(second,db)
    assert len(reverse)==len(db) and all(row["applied"] for row in reverse)
    # The normalized historical queue may preserve old whitespace. Its
    # context is now explicit, so this direction does not use unidiff-zero.
    result=run("apply","--directory="+second.as_posix(),"--whitespace=nowarn",anchor,check=False)
    backwards={"patch":"grenade queue with context","applied":result.returncode==0}
    if result.returncode:
        backwards["errors"]=[line.replace(second.as_posix()+"/","") for line in result.stderr.decode().splitlines()]
    receipt={"grenade_then_dobj":g+forward,"dobj_then_grenade":reverse+[backwards],
        "touched_files":len(all_files),"grenade_files_compared_with_E0353":len(ga) if args.reference else 0,
        "shared_changed_paths":sorted(ga&da)}
    if len(forward)==len(db) and all(row["applied"] for row in forward) and backwards["applied"]:
        receipt["identical_final_files"]=all(canonical(first/p)==canonical(second/p) for p in all_files)
    (root/"COMPOSITION.json").write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf-8",newline="\n")
    print(receipt)

if __name__=="__main__":
    main()
