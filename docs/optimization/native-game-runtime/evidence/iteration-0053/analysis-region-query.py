"""Read only minidump memory descriptors and known diagnostic marker locations.

No instructions, object payloads, arbitrary strings or memory bytes are emitted.
"""
import hashlib,json,mmap,struct
from pathlib import Path
R=Path(r'C:/Users/Administrator/Documents/Codex/CODPORT-SP-native-game-runtime')
B=R/'build/native-campaign-runtime/e0055-original-crash-capture'
cap=json.loads((B/'debug/exception-001.json').read_bytes())
f=(B/'debug/process-001.dmp').open('rb');mm=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
def unpack(fmt,at):
 size=struct.calcsize(fmt);assert 0<=at<=len(mm)-size;return struct.unpack_from(fmt,mm,at)
assert mm[:4]==b'MDMP'
n,dirs=unpack('<II',8);assert n<1000
streams={}
for i in range(n):
 typ,size,at=unpack('<III',dirs+12*i);assert at+size<=len(mm);streams[typ]=(at,size)
at,size=streams[9];count,base=unpack('<QQ',at);assert count<100000
ranges=[];cursor=base
for i in range(count):
 addr,length=unpack('<QQ',at+16+16*i);assert cursor+length<=len(mm)
 ranges.append((addr,addr+length,cursor));cursor+=length
def read(addr,length):
 for lo,hi,off in ranges:
  if lo<=addr and addr+length<=hi:return mm[off+addr-lo:off+addr-lo+length]
 return None
at,size=streams[16];head,entry,count=unpack('<IIQ',at);assert head>=16 and entry>=48 and count<100000
infos=[]
for i in range(count):
 row=unpack('<QQIIQIIII',at+head+i*entry)
 infos.append(dict(zip(('base','allocation_base','allocation_protect','alignment1','region_size','state','protect','type','alignment2'),row)))
ctx=cap['context'];fault=cap['parameters'][1];esp=ctx['Esp']
def region(addr):
 return next((x for x in infos if x['base']<=addr<x['base']+x['region_size']),None)
sp=region(esp);fr=region(fault)
assert sp is not None and fr is not None
out={'schema':1,'experiment':'E0055','method':'Minidump MemoryInfoList/Memory64/ThreadList descriptors and fixed known ASCII diagnostic markers only',
 'exception_code':hex(cap['code']),'access_kind':cap['parameters'][0],'fault_address':hex(fault),'esp':hex(esp),
 'esp_region':sp,'fault_region':fr,'fault_equals_esp_region_upper_bound':fault==sp['base']+sp['region_size'],
 'thread_stack_descriptor':None,'validated_tib_stack_bounds':None,'known_marker_metadata':[],
 'limits':['Descriptor/marker evidence only, not instruction decoding or root-cause proof.','No arbitrary strings, commercial code or memory bytes emitted.']}
at,size=streams[3];threads=unpack('<I',at)[0];assert threads<100000
for i in range(threads):
 rowat=at+4+48*i;tid=unpack('<I',rowat)[0]
 if tid!=cap['thread_id']:continue
 teb=unpack('<Q',rowat+16)[0];saddr,sbytes,srva=unpack('<QII',rowat+24)
 out['thread_stack_descriptor']={'tid':tid,'teb':hex(teb),'start':hex(saddr),'bytes':sbytes,'contains_wow64_esp':saddr<=esp<saddr+sbytes}
 for bits,size,bo,lo,so in [(32,28,4,8,24),(64,56,8,16,48)]:
  data=read(teb,size)
  if data is None:continue
  fmt='<I'if bits==32 else'<Q';base=struct.unpack_from(fmt,data,bo)[0];limit=struct.unpack_from(fmt,data,lo)[0];selfptr=struct.unpack_from(fmt,data,so)[0]
  if selfptr==teb and limit<=esp<base:out['validated_tib_stack_bounds']={'bits':bits,'base':hex(base),'limit':hex(limit),'fault_equals_stack_base':fault==base}
length=min(sp['region_size'],1024*1024);data=read(sp['base'],length)
if data is not None:
 for marker in (b'GL_EXTENSIONS:',b'GL_ARB_multisample',b'GL_EXT_texture'):
  start=0;found=[]
  while len(found)<12:
   pos=data.find(marker,start)
   if pos<0:break
   end=data.find(b'\0',pos);tail=data[pos:end]if end>=0 else data[pos:]
   found.append({'address':hex(sp['base']+pos),'bytes_until_NUL_or_region_end':len(tail),'NUL_in_region':end>=0,'span_sha256':hashlib.sha256(tail).hexdigest()});start=pos+len(marker)
  out['known_marker_metadata'].append({'marker':marker.decode(),'matches':found})
dest=R/'docs/optimization/native-game-runtime/evidence/iteration-0053/analysis-memory-region-metadata.json'
dest.write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out,indent=2))
mm.close();f.close()
