"""Compare connected DObj geometry with recorded original ENGINE results."""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct
import subprocess
import tempfile
from zipfile import ZipFile

def bits(value):
    return struct.pack("<f",value)

def f32(value):
    return struct.unpack("<f",bits(value))[0]

def dot(a,b):
    return (a[0]*b[0]+a[2]*b[2])+a[1]*b[1]

def cross(a,b):
    return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])

def endpoints(values):
    normal,u,v=(values[i:i+3] for i in (0,4,8))
    rows=cross(u,v),cross(v,normal),cross(normal,u)
    det=dot(normal,rows[0])
    assert abs(det)>=1e-10
    abc=(values[3],values[7]+1/3,values[11]+1/3)
    center=[sum(a*b[i] for a,b in zip(abc,rows,strict=True))/det for i in range(3)]
    scale=2/math.sqrt(dot(normal,normal))
    return [f32(p+direction*scale*n) for direction in (1,-1) for p,n in zip(center,normal,strict=True)]

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture",type=Path)
    parser.add_argument("admission",type=Path)
    parser.add_argument("pak",type=Path)
    parser.add_argument("evidence",type=Path)
    args=parser.parse_args()
    tool=args.fixture.resolve()
    cases=json.loads(args.admission.read_text(encoding="utf-8-sig"))["cases"]
    for name,row in cases.items():
        cmd=[tool,*map(str,[*row["start"],*row["end"],row["limit"]])]
        actual=int(subprocess.check_output(cmd))
        assert actual==int(row["admitted"]),(name,actual,row)
    old=args.evidence/"iteration-0354"
    source=importlib.util.spec_from_file_location("surface_reference",old/"verify_retail_dobj_surfaces.py")
    module=importlib.util.module_from_spec(source)
    source.loader.exec_module(module)
    rows=json.loads((old/"RETAIL_DOBJ_SURFACES.json").read_text(encoding="utf-8"))["resources"]
    checked=0
    with ZipFile(args.pak) as archive, tempfile.TemporaryDirectory() as work:
        for path,metadata in rows.items():
            raw=archive.read(path)
            assert hashlib.sha256(raw).hexdigest()==metadata["sha256"]
            section,groups=module.extract(raw)
            primitives=[value for group in groups for value in group[0]]
            bones=1+max(group[2] for group in groups)
            rays=metadata["cases"]
            example=Path(work)/"location.bin"
            example.write_bytes(struct.pack("<5I",len(groups),len(primitives),bones,len(section)-4,len(rays))+
                section[4:]+b"".join(struct.pack("<6f",*endpoints(primitives[r["primitive"]])) for r in rays))
            results=subprocess.check_output([tool,"--resource",example],text=True).splitlines()
            for reference,output in zip(rays,results,strict=True):
                bone,fraction,surface=output.split()
                expected=reference["bone"],struct.unpack("<I",bits(reference["fraction"]))[0],reference["surface"]
                observed=int(bone),int(fraction,16),int(surface)
                assert observed==expected,(path,reference,observed)
                checked+=1
    print(f"PASS original admission cases={len(cases)} resource_rays={checked} resources={len(rows)} exact_fraction_bits")

if __name__=="__main__":
    main()
