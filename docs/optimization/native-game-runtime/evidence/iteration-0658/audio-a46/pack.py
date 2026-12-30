from pathlib import Path
import hashlib
import sys
import zipfile

src, dest = map(Path, sys.argv[1:])
if hashlib.sha256(src.read_bytes()).hexdigest() != "e6a01c6dd88e709e2b3bb14c9aa137621a5d3f06e5f469757bb14048a5ad6579":
    raise ValueError("A43 archive")
with zipfile.ZipFile(src) as z:
    files = {k: z.read(k) for k in z.namelist()}
needle = b"    result['A43']=details\n"
if files["__main__.py"].count(needle) != 1:
    raise ValueError("A43 entry")
files["__main__.py"] = files["__main__.py"].replace(needle, needle + b"""    import verify46
    with Path(sys.argv[1]).open('rb') as f:
        result['A46']=verify46.accepted(f,d)
""")
files["verify46.py"] = Path(__file__).with_name("verify46.py").read_bytes().replace(b"\r\n", b"\n")
with zipfile.ZipFile(dest, "x") as z:
    for name in sorted(files):
        info = zipfile.ZipInfo(name)
        info.create_system = 0
        z.writestr(info, files[name])
print(hashlib.sha256(dest.read_bytes()).hexdigest())
