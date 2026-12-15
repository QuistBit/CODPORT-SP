from pathlib import Path
w=Path('build/native-game-runtime/iteration-0534')
exec((w/'original.py').read_text(encoding="utf-8-sig").split('def signal(')[0])
rows=[]
for condition,linked,health in product((0,1,2),(0,1),(-1,0,1,100)):
    init();put(client+0x7444,int(condition==1),int(condition==2))
    put(client+0xe4,health&0xffffffff);put(player+0x294,linked)
    m.reg_write(SI,client);m.reg_write(BX,player);m.reg_write(SP,stack)
    m.emu_start(0x20012514,0x20012569,count=40)
    actual=get(client+4)
    assert m.reg_read(PC)==0x20012569 and actual==(condition+1 if condition else linked+4*(health<=0))
    rows.append([condition,linked,health,actual,int(actual<4)])
data=(json.dumps(dict(game=sha(game),rows=rows,columns=['alternate_cell','linked','health','pm_type','blocks']),indent=1)+'\n').encode()
(w/'MOVEMENT.json').write_bytes(data);print(len(rows),sha(data))
