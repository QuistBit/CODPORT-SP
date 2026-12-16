from pathlib import Path
import json,sys,subprocess
w=Path('build/native-game-runtime/iteration-0597').resolve()
for label,folder in [('from589',w.parent/'iteration-0589/game-fields'),('from597',w/'full')]:
    target=w/label
    assert target.resolve()==target and not target.exists()
    src=folder/'obj/wolf/link.rsp'
    record=src.read_text('utf-16')
    name='/OUT:'+str(folder/'bin/WolfSP.exe')
    assert record.endswith(name) and record.count('/OUT:')==1
    assert [a for a in record.split() if a.startswith('/')][:-1]==['/nologo','/MACHINE:X86','/SUBSYSTEM:WINDOWS','/STACK:8388608','/DYNAMICBASE:NO']
    assert not any(a.startswith('@')for a in record.split())
    local=[Path(a) for a in record.split() if Path(a).is_absolute()]
    assert all(p.is_relative_to(folder/'obj') and p.is_file() and p.suffix.lower() in ('.lib','.obj') for p in local)
    assert len(local)==65
    target.mkdir()
    with (target/'map.rsp').open('x',encoding='utf-16')as f:
        f.write(record[:-len(name)]+'/MAP:WolfSP.map /OUT:WolfSP.exe')
    with (target/'verify.log').open('xb') as f:
        subprocess.run(['link.exe','@map.rsp'],cwd=target,stdout=f,stderr=subprocess.STDOUT,check=True)
    print(label,(target/'WolfSP.exe').stat().st_size,(target/'WolfSP.map').stat().st_size)
