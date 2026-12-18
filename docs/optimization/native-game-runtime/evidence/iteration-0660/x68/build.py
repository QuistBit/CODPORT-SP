from pathlib import Path
import sys,subprocess
here=Path(__file__).resolve().parent
src=Path(sys.argv[1]).resolve()
w=Path('build/worker/x68').resolve()
s=(src/'game/gsc_host/g_cod1_actor_generic_host.inc').read_text()
assert s.count('#define C1GA_COUNT 2078u')==1
begin=s.index(' if(!catalog||gsc_animation_catalog_count(catalog)!=C1GA_COUNT-1)')
end=s.index(' if(!C1AGT14_Valid(d,nodes,C1GA_COUNT)',begin)
block=s[begin:end]
assert block in (src.parent/'build/native-game-runtime/head/setanim_ActorGenericBuild.inc').read_text()
(w/'build-rows.inc').write_text(block)
cmd=['cl','/nologo','/MP1','/W2','/O2','/TC','/std:c11','/D_CRT_SECURE_NO_WARNINGS','/I'+str(src),'/I'+str(w),'/sourceDependencies','inputs.json',str(here/'table.c'),'/Fe:compare.exe']
print(cmd,flush=True)
sys.exit(subprocess.run(cmd,cwd=w).returncode)
