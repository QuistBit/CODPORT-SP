from pathlib import Path
w=Path('build/native-game-runtime/iteration-0449')
b=w.parent/'iteration-0443'
old=(b/'abi_pair.c').read_text(encoding='utf-8-sig')
new=old.replace('== 84','== 85').replace('== 60','== 61').replace('== 1560','== 1568').replace('GAME=84 CGAME=60','GAME=85 CGAME=61').replace('bad_sizes=6','bad_sizes=8')
for line in old.splitlines():
    if ',1544,usercmd' in line:new=new.replace(line,line+'\n'+line.replace('1544','1560'))
assert new.count(',1560,usercmd')==2
for name,data in [('abi_pair.c',new.encode()),('layout.c',(b/'layout.c').read_bytes())]:
    if __name__=='verify':assert data==(w/name).read_bytes()
    else:(w/name).write_bytes(data)
