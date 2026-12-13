from pathlib import Path
import shutil
w=Path('build/native-game-runtime/iteration-0458')
base=w.parent/'iteration-0449/candidate-src'
root=w/'candidate-src'
for name in ['tools','packaging','main']:
    if not (root/name).exists():
        assert __name__=='__main__'
        shutil.copytree(base/name,root/name)
for name in ['build.cmd','makeabi.py','build.py']:
    path=Path('docs/optimization/native-game-runtime/evidence/iteration-0449')/name
    data=path.read_text(encoding="utf-8-sig").replace('iteration-0449','iteration-0458').encode()
    if __name__=='verify':assert (w/name).read_bytes()==data
    else:(w/name).write_bytes(data)
