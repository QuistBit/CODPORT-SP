"""Inspect previously captured draw geometry; no engine startup or new captures."""
import argparse
from hashlib import sha256
from pathlib import Path
import struct
from zipfile import ZipFile
import json

CAPTURE = "5159b45fdfcecaf433722c004a8c716cb7311744424ec98aaf7676705794f303"


def surfaces(data):
    version, count = struct.unpack_from("<HH", data)
    assert version == 14
    pos, rows = 4, []
    for _ in range(count):
        _,vertices,faces,_,bone = struct.unpack_from("<B4H",data,pos)
        pos += 9
        extra = 0
        if bone == 65535:
            extra, singles = struct.unpack_from("<2H",data,pos)
            pos += 4
        done = 0
        while done < faces:
            size = data[pos]
            assert size >= 3
            strip = struct.unpack_from(f"<{size}H",data,pos+1)
            done += sum(a!=b and a!=c and b!=c for a,b,c in zip(strip,strip[1:],strip[2:]))
            pos += 1+2*size
        assert done == faces
        pos += vertices * (32 if bone != 65535 else 36)
        if bone == 65535:
            pos += (vertices - singles)*4 + extra*18
        rows.append((vertices,3*faces))
    assert pos == len(data)
    return rows


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("capture",type=Path)
    ap.add_argument("pak",type=Path)
    ap.add_argument("out",type=Path)
    args=ap.parse_args()
    data=args.capture.read_bytes()
    assert sha256(data).hexdigest()==CAPTURE
    args.out.mkdir(exist_ok=True)
    offset=0; rows=[]; table=bytearray()
    with ZipFile(args.pak) as pak:
        names={n.lower():n for n in pak.namelist()}
        for case,body in enumerate(("USAirborne1","USAirborne1","USAirborneslvup1","USAirborneslvup1","USAirborneslvup1","USAirborne1")):
            offset+=3644+24
            sub=[]
            for mesh in (body,"basehead1","gear_US_helmet1"):
                sub.extend(surfaces(pak.read(names[("xmodelsurfs/"+mesh).lower()])))
            table+=struct.pack("<I",len(sub))
            vtotal=itotal=0
            for n,i in sub:
                assert 0<n<4000 and 0<i<24000
                table+=struct.pack("<2I",n,i)
                for p in range(offset,offset+44*n,44):
                    assert data[p+20:p+28]==bytes(8) and data[p+40:p+44]==b"\xff"*4
                offset+=44*n
                assert max(struct.unpack_from(f"<{i}I",data,offset))<n
                offset+=4*i
                vtotal+=n;itotal+=i
            rows.append(dict(case=case,surfaces=len(sub),verts=vtotal,indexes=itotal,
                compact_bytes=vtotal*32+itotal*2,expanded_bytes=vtotal*44+itotal*4))
    assert offset==len(data) and sum(r["verts"] for r in rows)==13182
    result=dict(input_sha256=CAPTURE,cases=rows,
        compact_bytes=sum(r["compact_bytes"] for r in rows),
        expanded_bytes=sum(r["expanded_bytes"] for r in rows),
        indexes=sum(r["indexes"] for r in rows),surfaces=sum(r["surfaces"] for r in rows))
    (args.out/"surface-counts.bin").write_bytes(table)
    (args.out/"shape.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result))


if __name__=="__main__": main()
