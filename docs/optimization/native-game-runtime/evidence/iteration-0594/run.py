from pathlib import Path
import argparse,sys,hashlib,subprocess,json,zipfile
ROOT=Path.cwd()
sys.path.insert(0,str(ROOT/"tools/tests"))
from native_game_eye_face_assets import prepare_assets
from native_game_setanim_assets import archive_receipt,PIN
p=argparse.ArgumentParser()
p.add_argument('--main',type=Path,required=True)
p.add_argument('--run',choices=['base','plain','asan'],nargs='+',required=True)
args=p.parse_args()
w=ROOT/'build/native-game-runtime/iteration-0594'
out=w/('resources-'+'-'.join(args.run))
out.mkdir()
report={'resource_inputs':[]}
def run(k,exe,cwd):
    a=subprocess.run([w/k/(exe+'.exe')],cwd=cwd,capture_output=True,timeout=90)
    t=a.stdout+a.stderr
    (w/k/(exe+'.txt')).write_bytes(t)
    print(k,exe,a.returncode,t[:340].decode(errors='replace').strip(),flush=True)
    return a.returncode
errors=[]
with prepare_assets(args.main,out,report) as inputs:
    clips={"xanim/prone_painb_holdhead":280,"xanim/prone_shootfeet_straight45up":282,"xanim/prone_shootfeet_straight45down":284}
    archive_pins={x["name"]:x for x in json.loads(PIN.read_text())["original_pk3"]}
    read={}
    for archive in sorted(args.main.glob("pak*.pk3"),reverse=True):
        if not clips:break
        with zipfile.ZipFile(archive) as z:
            for name in z.namelist():
                key=name.casefold()
                if key not in clips:continue
                blob=z.read(name)
                local=f"prone-{clips.pop(key)}.clip"
                (inputs/local).write_bytes(blob)
                read[local]=dict(path=name,bytes=len(blob),sha256=hashlib.sha256(blob).hexdigest(),
                                 **archive_receipt(archive,archive_pins))
    assert not clips
    report["prone_clips"]=read
    for k in args.run:
        errors.append(run(k,'prone',inputs))
        if k!='base':errors.append(run(k,'course',w/k))
assert not inputs.exists()
(out/'receipt.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
assert not any(errors),errors
