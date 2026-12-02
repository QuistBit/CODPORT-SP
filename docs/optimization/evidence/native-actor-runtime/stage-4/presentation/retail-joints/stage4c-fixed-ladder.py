"""Control isolated ladder clips at the six phases/weights measured by the original CGAME."""
from pathlib import Path
import sys,shutil,runpy,subprocess,json,re,argparse,threading,zipfile,hashlib
BONES=['bip01 l foot','bip01 r foot','bip01 head']
def run(checkout,stock,main,ref,selection,configs,out):
    out.mkdir(exist_ok=False,parents=True)
    harness=checkout/'tools/tests/run_shared_dobj_visual_pairs.py'
    local=Path(__file__).resolve().parent
    g=runpy.run_path(str(harness))
    target=out/'shared_dobj_visual_pairs.inc'
    target.write_text('#define main ArchivedPairMain\n#include "'+(harness.parent/'shared_dobj_visual_pairs.inc').as_posix()+'"\n#undef main\n#include "'+(local/'stage4c-fixed-ladder.inc').as_posix()+'"\n')
    # Reuse the same native flags, historical headers and stock objects.
    g['build'].__globals__['__file__']=str(out/'build.py')
    exe=g['build'](out,stock)
    r=json.loads(ref.read_bytes())[0]['state11_ladder_joint_samples'];matched=json.loads(selection.read_bytes())['cases'];table=json.loads(configs.read_bytes())
    clips={'ladder_climbup':428,'ladder_climboff':429,'ladder_climbon':430,'ladder_climbdown':431}
    rows=[]
    for j,m in zip(r,matched):
        o=m['accepted_candidate'];leaf=j['leaves'][0];assert m['actor']==j['name']
        rows.append(f"{o['actor']} {clips[leaf[1]]} {leaf[2]:.9g} {leaf[6]:.9g} {o['bones']} {table[j['name']]}")
    (out/'fixed-cases.txt').write_text('\n'.join(rows)+'\n')
    archives=[zipfile.ZipFile(p) for p in sorted(main.glob('*.pk3'))]
    files={n.lower():(archive,n) for archive in archives for n in archive.namelist()}
    data=[]
    with subprocess.Popen([str(exe)],cwd=out,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        for line in proc.stdout:
            if line.startswith('asset '):
                name=line[6:].strip()
                assert re.fullmatch(r'(?:xanim|xmodel|xmodelparts)/[a-zA-Z0-9_.-]+',name),name
                if name.lower() in files:
                    archive,actual=files[name.lower()];dst=out/name;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(archive.read(actual))
                proc.stdin.write('\n');proc.stdin.flush()
            elif line.startswith('isolated_case '):
                a=line.split();idx=int(a[1]);assert idx==len(data)
                coords=list(map(float,a[7:]));assert len(coords)==9
                j=r[idx];axis={n:coords[3*i:3*i+3] for i,n in enumerate(BONES)}
                d={n:[v-t for v,t in zip(axis[n],j['bone_local_xyz'][n])] for n in BONES}
                data.append(dict(actor=j['name'],golden_render_ms=j['render_ms'],runtime_model_bones=int(a[2]),actual_expected_bones=int(a[3]),retail_model_bones=j['bone_count'],
                    clip=j['leaves'][0][1],phase=float(a[5]),weight=float(a[6]),xyz=axis,delta_xyz=d,max_component=max(abs(v) for x in d.values() for v in x)))
        if proc.wait():raise RuntimeError('native replay failed')
    for archive in archives:archive.close()
    assert len(data)==6 and all(x['runtime_model_bones']==x['actual_expected_bones'] for x in data),data
    (out/'fixed-result.json').write_text(json.dumps(dict(
        interpretation='Original measured leaf phases and weights, same actual port composition as live run. Only the selected ladder clip is applied to a zeroed accumulator. Upstream branch weights and sibling contributions from the retail tree were not captured. Quoted joint difference cannot be assigned to the sampler.',cases=data),indent=2)+'\n')
    print([(x['actor'],x['weight'],round(x['max_component'],5)) for x in data])
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    for k in ('checkout','stock','main','ref','selection','configs','out'):a.add_argument(k,type=Path)
    x=a.parse_args();run(*(v.resolve() for v in vars(x).values()))

