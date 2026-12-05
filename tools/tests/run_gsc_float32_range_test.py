"""Typed numeric range using whole production VM/Session and existing builder."""
import argparse,json,os,struct
from pathlib import Path
from fractions import Fraction
import run_gsc_float32_randomfloat_test as w
ROOT=w.ROOT
SOURCE=ROOT/'tools/tests/gsc_float32_range_test.c'

def value(bits):return Fraction(*struct.unpack('<f',struct.pack('<I',bits))[0].as_integer_ratio())
def round32(v):
 sign=int(v<0);v=abs(v)
 if not v:return sign<<31
 n,d=v.numerator,v.denominator;e=n.bit_length()-d.bit_length()
 if (e>=0 and n<d<<e) or (e<0 and n<<-e<d):e-=1
 shift=149 if e<-126 else 23-e;a=n<<shift if shift>=0 else n;b=d if shift>=0 else d<<-shift;q,r=divmod(a,b);q+=int(2*r>b or (2*r==b and q&1))
 if e<-126:return (sign<<31)|q
 if q==1<<24:q>>=1;e+=1
 return (sign<<31)|((e+127)<<23)|(q&0x7fffff)

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--asan',action='store_true');a=p.parse_args();d=a.build_dir.resolve();w.require(os.name=='nt' and os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()=='x86','Initialized MSVC x86');w.require(d.is_relative_to(ROOT/'build/native-game-runtime') and (not d.exists() or not any(d.iterdir())),'Fresh private build directory');d.mkdir(parents=True,exist_ok=True)
 w.SOURCE=SOURCE;original_sources=w.tool_sources;w.tool_sources=lambda:sorted(set(original_sources())|{Path(__file__).resolve()},key=str);report={'status':'running','steps':[]}
 try:
  w.build(d,a.asan,False,report);verified=w.verify_inputs(d);step=w.measure([str(d/w.EXE)],d,'native',w.windows_api(),90);report['steps'].append(step);w.require(step['exit_code']==0 and not step['timed_out'] and not Path(step['stderr']).read_bytes(),'Actual native completion/ASan')
  lines=Path(step['stdout']).read_text().splitlines();expected=[]
  for backend in ('control','stack'):
   expected += [('case',backend,k,False,53,0) for k in range(23)]
   expected += [('case',backend,0,True,pc,rc) for pc in (24,53,64) for rc in range(4) if pc!=53 or rc]
   expected += [('counter',backend)]
  w.require(len(lines)==71 and lines[-1].startswith('RANGE_RESULT '),'Exact finite output');rows=[]
  for line,identity in zip(lines[:-1],expected):
   tag,data=line.split(' ',1);row=json.loads(data);rows.append(row)
   if identity[0]=='counter':w.require(tag=='RANGE_COUNTER' and row=={'backend':identity[1],'draws':1,'operation':(1<<64)-1},'Actual exhaustion');continue
   _,backend,k,unsupported,pc,rc=identity;good=unsupported or k<4 or k in (14,15,16,17,19,20,21);draws=0 if 4<=k<=8 or k in (18,22) else 2 if k in (15,16,17) else 1
   if unsupported:draws=1
   w.require(tag=='RANGE_CASE' and (row['backend'],row['case'],row['unsupported'],row['pc'],row['rc'])==(backend,k,unsupported,pc,rc) and row['success']==good and row['draws']==draws and row['selected']==(not unsupported),'Exact case/selection/commit semantics')
   bits=0xdeadbeef
   if good:
    if unsupported:bits=w.projection(0x3e4ccccd,16383,rc)
    elif k==16:bits=w.projection(0x3e4ccccd,16383,0)
    else:
     low,high=(0x44004000,0x44008000) if k==1 else (0x4b7fffff,0x4b800000) if k==2 else (0xbf800000,0x3f800000) if k==3 else (0,1) if k==19 else (0x3e4ccccd,0x3f4ccccd);draw=0 if k==20 else 32767 if k==21 else 16383;bits=round32(value(low)+(value(high)-value(low))*draw/32768)
   w.require(row['bits']==bits and row['operation']==(0 if not draws else 2 if k in (15,16) else 1),'Independent exact-rational bits and operation sequence')
  result=json.loads(lines[-1].split(' ',1)[1]);w.require(result=={'status':'passed','cases':70,'GAME_authority':False},'Bounded result');w.verify_inputs(d);report['inputs']=verified;report['validation']={'rows':rows,'result':result};report['status']='passed'
 except BaseException:report['status']='failed';raise
 finally:w.save(d/'report.json',report)
 print(json.dumps({'status':report['status'],'cases':70,'configuration':'asan' if a.asan else 'plain'}))
if __name__=='__main__':main()
