from pathlib import Path
w=Path('build/native-game-runtime/iteration-0407')
e=Path('docs/optimization/native-game-runtime/evidence/iteration-0405')
src=(e/'fixture.c').read_text(encoding="utf-8")
(w/'history.c').write_bytes((src.rstrip()+'\nsvCod1DObjFrameWork_t SV_Cod1DObjFrameWorkCurrent(void){svCod1DObjFrameWork_t f={0};return f;}\n').encode())
for p in (w.parent/'iteration-0405/vfs').rglob('*'):
    if p.is_file():
        dest=w/'vfs'/p.relative_to(w.parent/'iteration-0405/vfs')
        dest.parent.mkdir(parents=True,exist_ok=True)
        if dest.exists():assert p.read_bytes()==dest.read_bytes()
        else:dest.write_bytes(p.read_bytes())
