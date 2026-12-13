from pathlib import Path
w=Path('build/native-game-runtime/iteration-0443')
old=(w.parent/'iteration-0434/check_abi83.c').read_text(encoding='utf-8-sig')
new=old.replace('== 83','== 84').replace('== 59','== 60').replace('== 1544','== 1560').replace('GAME=83 CGAME=59','GAME=84 CGAME=60').replace('bad_sizes=4','bad_sizes=6')
for symbol,func,suffix in [('GAME','gm','0,0,0,0'),('CG','cm','0,0,0,0,0,0,0,0,0')]:
    check=func+'('+symbol+'_COD1_STATE_ABI,player-4,usercmd,'+suffix+') == -1 &&'
    assert new.count(check)==1
    new=new.replace(check,check+'\n                '+check.replace('player-4','1544'))
(w/'abi_pair.c').write_bytes(new.encode())
