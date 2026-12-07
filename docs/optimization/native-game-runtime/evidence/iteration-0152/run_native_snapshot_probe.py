"""Qualify the pinned original SP visibility/shared-entity source boundary.

Run in an x86 MSVC developer environment. Native original code is not ASan.
Only authored code, addresses and hashes are distributed; original inputs stay local.
"""
from pathlib import Path
import argparse,hashlib,subprocess,json,re
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--engine-image',type=Path,required=True);a.add_argument('--cgame',type=Path,required=True);a.add_argument('--build-dir',type=Path,required=True);x=a.parse_args();b=x.build_dir.resolve();b.mkdir(parents=True,exist_ok=False)
 assert sha(x.engine_image)=='16beb420c4da64f8a9a059d208fb08e766ec49965b5eebfac3fa9ac1def59375'
 assert sha(x.cgame)=='6e51c61f3780654cbaecdef149810ccf3ab665aaeafa5ae75a13f714abc0f29b'
 source=Path(__file__).with_name('native_snapshot_probe.c');exe=b/'native_snapshot_probe.exe'
 command=['cl.exe','/nologo','/MT','/O2','/Ob1','/Oy-','/W3','/TC','/std:c11','/D_CRT_SECURE_NO_WARNINGS',str(source),'/Fe:'+str(exe),'/link','/BASE:0x10000000','/DYNAMICBASE:NO','/FIXED']
 r=subprocess.run(command,cwd=b,capture_output=True,text=True);(b/'compile.stdout.log').write_text(r.stdout,encoding='utf-8');(b/'compile.stderr.log').write_text(r.stderr,encoding='utf-8');assert r.returncode==0,(r.stdout,r.stderr)
 cmd=[str(exe),str(x.engine_image.resolve()),str(x.cgame.resolve())]
 r=subprocess.run(cmd,cwd=b,capture_output=True,text=True,timeout=60);(b/'run.stdout.log').write_text(r.stdout,encoding='utf-8');(b/'run.stderr.log').write_text(r.stderr,encoding='utf-8');print(r.stdout,end='');print(r.stderr,end='')
 m=re.search(r'RESULT groups=(\d+) checks=(\d+) failures=(\d+) digest=([0-9a-f]+)',r.stdout)
 v=dict(exit_code=r.returncode,groups=int(m[1])if m else None,checks=int(m[2])if m else None,failures=int(m[3])if m else None,digest=m[4]if m else None,compile_command=command,run_command=cmd,source_sha256=sha(source),exe_sha256=sha(exe),ENGINE_sha256=sha(x.engine_image),CGAME_sha256=sha(x.cgame),scope='Actual original entity-ID caller/reader with authored bit/header/PS leaves; complete original LocateGameData/CL_GetSnapshot and mapped CG initial entity copy with authored data and F8 pointer observer; actual ENGINE F8 dispatcher is statically qualified, not executed. Not DLL initialization, full engine/GAME/frame/PVS/device or packet byte-codec acceptance.',ASan=False)
 (b/'report.json').write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
 assert not r.returncode and m and v['failures']==0 and v['groups']==35
 assert v['ENGINE_sha256']=='16beb420c4da64f8a9a059d208fb08e766ec49965b5eebfac3fa9ac1def59375'and v['CGAME_sha256']=='6e51c61f3780654cbaecdef149810ccf3ab665aaeafa5ae75a13f714abc0f29b'
if __name__=='__main__':main()
