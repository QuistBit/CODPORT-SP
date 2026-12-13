"""Use the E0443 prediction driver with the two stubs removed. Exercise linked modes only."""
from pathlib import Path
w442=Path('build/native-game-runtime/iteration-0442')
driver442=Path('docs/optimization/native-game-runtime/evidence/iteration-0441/original.py')
script442=driver442.read_text(encoding="utf-8-sig").split("draw('start'")[0]
before=script442.index('            put(PS,word(CMD))')
end=script442.index('    else:\n        visits.append(ip)',before)
script442=script442[:before]+'''        if ip==0x30006710:angle_times.append(word(0x300d0528))
        visits.append(ip)
'''+script442[end:]
script442=script442.replace('0x3001f0a1,0x300259f0','0x30007680,0x300079b9,0x3001f0a1,0x300259f0')
script442=script442.replace('    floats(GAME+0x364,*angles)','    put(GAME+0xc8,60)\n    floats(GAME+0x364,*angles)')
script442=script442.replace('    sentinel=[71.', '''    measured.append(dict(before_view=before,ground=word(PS+0x54),time=word(PS),
        lean=vec(PS+0x40)[0],steps=visits.count(0x30007680),bound=visits.count(0x300079b9),
        angles=visits.count(0x30006710)))
    sentinel=[71.''')
measured=[]
exec(script442.replace('motion[0]==[mode,1020,acc]','motion[0]==[mode,1024 if fixed else 1020,acc]'))
put(MEM+0x30000,MEM+0x31000)
for k in (1,2):
    addr=0x142f318+k*44
    put(addr+4,0x1000);put(addr+8,8192);put(addr+12,48640);put(addr+16,0)
    cpu.mem_write(addr+20,bytes([80,41,20]))
for fixed,mode,prior_ms in ((0,1,37),(0,5,37),(1,1,37),(1,5,37),(1,1,0),(1,1,8)):
    angle_times=[]
    put(0x301e6dcc,fixed)
    put(0x300d0528,prior_ms)
    draw('real-'+str(mode),mode,1025)
    row=measured[-1]
    row.update(fixed=fixed,mode=mode,prior_ms=prior_ms,angle_ms=angle_times,trap251=len(submitted))
    assert row['time']==(1024 if fixed else 1020) and row['ground']==2047
    assert row['bound']==row['steps']==(3 if fixed else 1)
    assert row['angles']==len(angle_times) and angle_times==([prior_ms]*2+[8]*3 if fixed else [20])
    assert row['before_view']==([46.40625,-90,5.625] if mode==1 else [11,-22,3])
    assert row['trap251']==int(mode==1)
    assert abs(row['lean']+(sum(angle_times)/350 if mode==1 else 0))<1e-6,row
report=dict(experiment='E0444',driver_lf=hashlib.sha256(driver442.read_bytes().replace(b'\r\n',b'\n')).hexdigest(),
            engine=reference['ENGINE_SHA256'],cgame=CG_SHA,rows=measured)
(w442/'coupled.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
print(len(measured),[row['lean'] for row in measured])
