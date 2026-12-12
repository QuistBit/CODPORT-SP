"""GAME field-ownership probe. Engine-side tree copy and clear measured in E0391."""
from pathlib import Path
import runpy,struct,hashlib,sys,json
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_FPCW
ev=Path('docs/optimization/native-game-runtime/evidence')
w=Path('build/native-game-runtime/iteration-0396')
ref=runpy.run_path(str(ev/'iteration-0339/verify_retail_actor_grenade_reference.py'))
old=runpy.run_path(str(ev/'iteration-0389/verify_retail_prediction.py'))
modes=old['MODE_TOKENS']
raw=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(raw).hexdigest()==ref['GAME_SHA256']
a,stop,sp,slot=ref['ACTORS'],ref['STOP'],ref['STACK']+0xf000,ref['SLOT']
class Trial(ref['Fixture']):
    def setup(self):
        self.events=[]
        for addr,val in [(0x200e9950,old['GET_STRING']),(0x200e9960,old['GET_VEC']),(0x200e99ec,old['SCRIPT_ERROR']),
            (0x202dfcf0,old['LIVE']),(old['SCRATCH_SLOT'],old['SAVED']),(old['SCRATCH_RECORD'],old['RECORD']),
            (old['LEVEL_DEPTH'],0),(old['LIVE'],old['ANIMS']),(old['SAVED'],old['ANIMS']),(0x202db224,ref['ENTITIES'])]:
            self.put(addr,val)
        for name,(token,addr,text,mode) in modes.items():
            assert bytes(self.cpu.mem_read(text,len(name)+1))==name.encode()+b'\0'
            self.cpu.mem_write(addr,struct.pack('<H',token))
        self.vector(self.entity+0xe0,(5,6,7))
    def observe(self,cpu,ip,size,_):
        s=cpu.reg_read(UC_X86_REG_ESP)
        def arg(n):return self.get(s+4+n*4)
        if ip==ref['TRAP']:
            assert arg(0) in (0x81,0x69)
            self.events.append(hex(arg(0)))
            self.stop_after_call()
        elif ip==old['GET_STRING']:
            assert arg(0)==0
            self.events.append(self.mode)
            self.stop_after_call(result=modes[self.mode][0] if self.mode in modes else 900)
        elif ip==old['GET_VEC']:
            self.vector(arg(1),((6.5,6,8),(-12.125,95.125,-7))[arg(0)])
            self.events.append('vector'+str(arg(0)))
            self.stop_after_call()
        elif ip==old['SCRIPT_ERROR']:
            assert arg(0)==0x2008ccc8
            self.events.append('script_error')
            cpu.emu_stop()
    def call(self,key,name=None):
        self.mode=name
        self.put(sp,stop)
        self.put(sp+4,slot)
        self.cpu.reg_write(UC_X86_REG_ESP,sp)
        self.cpu.reg_write(UC_X86_REG_FPCW,0x027f)
        self.cpu.emu_start(old[key],stop,count=50000)
        assert self.cpu.reg_read(UC_X86_REG_EIP)==(old['SCRIPT_ERROR'] if name=='unknown' else stop)
    def state(self):
        return [self.get(a+0x264),hex(self.get(self.entity+0x134)),list(self.vector(self.entity+0xe0))]
cases=[]
for start,name in [('gravity','nophysics'),('nophysics','angle deltas'),('nophysics','unknown')]:
    p=Trial(raw)
    p.setup()
    p.put(p.entity+0x134,0x4000200)
    p.call('ANIM_MODE',start)
    before=p.state()
    p.call('BEGIN')
    p.call('ANIM_MODE',name)
    if name=='nophysics':p.call('LERP')
    during=p.state()
    assert during[0]==(8 if name=='unknown' else modes[name][3])
    assert during[1]==('0x4010200' if name=='nophysics' else '0x4000200')
    assert during[2]==([6.5,6,8] if name=='nophysics' else [5,6,7])
    after=None
    if name!='unknown':
        p.call('END')
        after=p.state()
        assert after==[before[0],during[1],before[2]]
        assert p.get(old['LEVEL_DEPTH'])==0
    cases.append(dict(start=start,command=name,events=p.events,before=before,during=during,after=after))
print(cases)
(w/'ORIGINAL.json').write_bytes((json.dumps(dict(game=ref['GAME_SHA256'],cases=cases),indent=2)+'\n').encode())
