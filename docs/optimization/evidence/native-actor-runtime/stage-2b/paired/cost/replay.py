"""Run after vcvarsall x64_x86. Supply the local original game's main directory."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import tempfile
import zipfile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[6]

def run(main, source=HERE/'replay.c', compile_flags=()):
    witness=gzip.decompress((HERE/'active-witness.bin.gz').read_bytes())
    magic,tick,slot,generation,kind,models,bone,bones=struct.unpack_from('<8I',witness)
    assert magic==0x31574154 and models in range(1,9) and 0<bone<bones<128
    def string(offset):
        return witness[offset:offset+128].split(b'\0',1)[0].decode('ascii')
    resources={}
    packs=sorted(main.glob('*.pk3'),reverse=True)
    if not packs:raise ValueError('no original PK3 in '+str(main))
    with tempfile.TemporaryDirectory() as tmp:
        out=Path(tmp);(out/'witness.bin').write_bytes(witness)
        clips=len(witness)-60*128
        leaves,=struct.unpack_from('<I',witness,clips-4)
        assert 2<=leaves<=60
        for count,kind_,folder,offset in [(models,'model','xmodel',160),(models,'parts','xmodelparts',160+8*128),(leaves,'xanim','xanim',clips)]:
            for i in range(count):
                name=folder+'/'+string(offset+128*i)
                for pak in packs:
                    with zipfile.ZipFile(pak) as zip_:
                        entry=next((e for e in zip_.namelist() if e.lower()==name.lower()),None)
                        if entry is not None:data=zip_.read(entry);break
                else:raise ValueError('missing '+name)
                resources[name]=dict(archive=pak.name,sha256=hashlib.sha256(data).hexdigest())
                (out/f'{i}.{kind_}').write_bytes(data)
        cmd=['cl','/nologo','/O2','/Ob1','/MT','/fp:precise','/std:c11','/D_CRT_SECURE_NO_WARNINGS',
             *compile_flags,'/I'+str(ROOT/'src'),str(source),'/Fewitness.exe','/link','/STACK:4194304']
        subprocess.run(cmd,cwd=out,check=True)
        summary=subprocess.check_output([str(out/'witness.exe')],cwd=out,text=True).strip()
    return dict(result=summary,resources=resources,witness_sha256=hashlib.sha256(witness).hexdigest())

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('main',type=Path);cli.add_argument('--output',type=Path)
    a=cli.parse_args();report=json.dumps(run(a.main),indent=2)
    if a.output:a.output.write_text(report+'\n')
    print(report)
