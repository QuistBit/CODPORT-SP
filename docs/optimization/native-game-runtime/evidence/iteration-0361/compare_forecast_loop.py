"""Send the original forecast inputs to the compiled GAME consumer."""
import argparse
import json
import math
from pathlib import Path
import struct
import subprocess
import tempfile

def same(a,b):
    return math.isclose(a,b,abs_tol=3e-6,rel_tol=0)

def run(receipt,probe):
    cases=json.loads(receipt.read_text(encoding="utf-8-sig"))["cases"]
    rays=0
    with tempfile.TemporaryDirectory() as scratch:
        request=Path(scratch)/"forecast.bin"
        for name,value in cases.items():
            duration,flags,speed,rules,*options=value["input"]
            gravity=bool(options and options[0])
            expected=value["output"]
            request.write_bytes(struct.pack("<iifII",duration,flags,speed,len(rules),gravity)+b"".join(
                struct.pack("<4fII",frac,*normal,flags,startsolid)
                for frac,normal,flags,startsolid in rules))
            lines=subprocess.check_output([probe.resolve(),request],text=True).splitlines()
            finish,*history=lines
            returned,sample,x,y,z,count=finish.split()
            assert (int(returned),int(sample),int(count))==(
                expected["return_time"],expected["sample_time"],len(expected["rays"])),(name,finish,expected)
            assert all(same(v,w) for v,w in zip(map(float,(x,y,z)),expected["origin"],strict=True)),(
                name,finish,expected)
            for entry,original in zip(history,expected["rays"],strict=True):
                mask,*points=entry.split()
                coords=original["start"]+original["end"]
                assert int(mask)==original["mask"] and all(same(a,b) for a,b in
                    zip(map(float,points),coords,strict=True)),(name,entry,original)
                rays+=1
    print(f"PASS original GAME/native forecast cases={len(cases)} rays={rays} times exact, coordinates within 3e-6")

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt",type=Path)
    parser.add_argument("probe",type=Path)
    run(**vars(parser.parse_args()))
