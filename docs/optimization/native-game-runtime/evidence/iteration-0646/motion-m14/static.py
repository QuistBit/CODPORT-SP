"""M14 node identity audit. GAME is an input file only. Emit aggregate checks."""
if not __debug__:
 raise RuntimeError('Use regular Python without -O')
from pathlib import Path
import struct,hashlib,re,sys
raw=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(raw).hexdigest()=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
def u(o):return struct.unpack_from('<I',image,o)[0]
pe=struct.unpack_from('<I',raw,60)[0]
size=struct.unpack_from('<I',raw,pe+80)[0]
image=bytearray(size)
for k in range(struct.unpack_from('<H',raw,pe+6)[0]):
    name,_,rva,n,off=struct.unpack_from('<8sIIII',raw,pe+24+struct.unpack_from('<H',raw,pe+20)[0]+40*k)
    image[rva:rva+n]=raw[off:off+n]
    if name.startswith(b'.text'):lo,hi=rva,rva+n
def positions(v):
 return [m.start() for m in re.finditer(re.escape(struct.pack('<I',v)),image)]
def z(addr):
 p=addr-0x20000000
 return bytes(image[p:p+40]).split(b'\0')[0].decode('ascii','replace')
import subprocess
def decode():
 d=subprocess.run([sys.argv[2],'/nologo','/disasm:nobytes',sys.argv[1]],capture_output=True,check=True)
 ops={}
 for s in d.stdout.decode('latin1').splitlines():
  m=re.match(r'^\s*([0-9A-Fa-f]{8}):\s+(\w+)\s*(.*)$',s)
  if m:ops[int(m[1],16)-0x20000000]=(m[2].lower(),m[3].strip().lower())
 return ops
assert hashlib.sha256(Path(sys.argv[2]).read_bytes()).hexdigest()=='12736faca82117d653b92cbc3b64f43e84a8637411a5eedf46894eb7e42a8f69'
ops=decode()
def window(lo,hi):return [(x,*ops[x]) for x in range(lo,hi) if x in ops]
keys=sorted(ops)
nextpc=dict(zip(keys,keys[1:]))
def verify(*patterns):
 for pc, op, arg in patterns:
  assert ops[pc][0]==op and arg in ops[pc][1],hex(pc)


def table(entry,name,offset,kind):
 assert z(u(entry))==name and [u(entry+4*i) for i in (1,2,3)]==[offset,kind,0]


assert z(u(0x891e0))=='setgoalnode' and u(0x891e4)==0x200743f0
assert z(u(0xa4a60))=='getnode' and u(0xa4a64)==0x2006df00
table(0xa0098,'targetname',0x2c,4)
table(0xa00a8,'target',0x30,4)
table(0xa00d8,'origin',0x38,5)
assert u(0x41d08+2*4)==0x20041cce
assert [u(0x41c60+i*4) for i in (4,5)]==[0x20041b73,0x20041b8e]

# Spawn, placement (including fallthrough from invalid type), sort, remap.
verify((0x6dced,'mov','[esi+28h],ax'),(0x6dcf6,'mov','[eax*2+201245d0h],ax'),
       (0x1e418,'call','2006dbb0'),(0x6dc22,'mov','200ea5d0h'),(0x6dc27,'call','2006d9f0'),
       (0x6dc32,'add','esi,74h'),(0x6da0f,'lea','[esi+38h]'),(0x6db90,'mov','[esi+24h],0'),
       (0x6db9f,'mov','[esp+44h]'),(0x6dba3,'mov','[edi],edx'),(0x6dba5,'mov','[esi+3ch],eax'),
       (0x6dba8,'mov','[esi+40h],ecx'),(0x6fde0,'call','2006ff50'),(0x700eb,'push','74h'),
       (0x700ee,'push','200ea5d0h'),(0x700f3,'call','20074920'),
       (0x70113,'movzx','[ecx+200ea5f8h]'),(0x7011a,'mov','[ecx*2+201245d0h],ax'))
assert nextpc[0x6db90]==0x6db97
# The two name fields stay outside the endpoint and key stores.
assert [pc for pc,(k,v) in ops.items() if '201245d0' in v and k=='mov']==[0x6dcf6,0x7011a]
verify((0x6df31,'add','200a0098h'),(0x6df3a,'cmp','[edi+8],4'),(0x6df59,'mov','200ea5d0h'),
       (0x6df66,'mov','[edi+4]'),(0x6df69,'mov','[esi+eax]'),(0x6df72,'cmp','ax,bx'),
       (0x6df94,'add','esi,74h'),(0x6df9f,'jb','2006df66'),(0x6dfa5,'movzx','[ecx+28h]'),
       (0x6dfa9,'push','2'),(0x6dfac,'call','200e998c'))
# Class 2 generic field dispatch, then command argument conversion.
verify((0x41cd6,'call','2006d730'),(0x6d730,'movzx','[eax*2+201245d0h]'),
       (0x6d738,'imul','74h'),(0x6d740,'add','200a0098h'),(0x6d749,'add','200ea5d0h'),
       (0x6d761,'jmp','20041b60'),(0x41b73,'movzx','[ecx+eax]'),
       (0x41b8e,'add','ecx,eax'),(0x41b91,'call','200e99a0'),
       (0x74435,'cmp','ecx,2'),(0x7443a,'cmp','200ea5c8h'),(0x74442,'movzx','[eax*2+201245d0h]'),
       (0x7444a,'imul','74h'),(0x7444d,'add','200ea5d0h'),(0x74453,'jmp','20074467'),
       (0x74467,'lea','[esi+38h]'),(0x7446c,'call','200739a0'),
       (0x739c3,'fld','[ecx+8]'),(0x739c6,'fcomp','[esi+14h]'),(0x739ce,'jnp','20073a7a'),
       (0x739df,'mov','[ecx+8]'),(0x739e3,'mov','[esi+14h],eax'),
       (0x74471,'test','[esi+2bh],80h'),(0x74477,'fld','[esi+44h]'),(0x74483,'fstp','[edi+20h]'))
for a,b in ((0x6df50,0x6dfb5),(0x6d730,0x6d768),(0x74442,0x74453),(0x74467,0x74471)):
 assert all('+24h]' not in arg for _,_,arg in window(a,b))
# Ordinary goal with no planes. Query center is the copied Sentient vector.
verify((0x51fd6,'mov','[esi+4]'),(0x51fe4,'lea','[eax+0ch]'),(0x5203d,'push','edx'),
       (0x5203f,'call','20052160'),(0x521fe,'call','200735d0'),(0x5220a,'je','20052244'),
       (0x52256,'mov','[esp+58h]'),(0x52261,'call','2005ff40'),(0x5ff47,'mov','esi,eax'),
       (0x5ff58,'push','43400000h'),(0x5ff5e,'mov','0fffffffeh'),(0x5ff63,'mov','40h'),
       (0x5ff68,'call','20071240'),(0x71251,'push','42800000h'),(0x71259,'call','2006f0b0'),
       (0x6f123,'call','2006ef70'),(0x6f02c,'mov','[edx+24h]'),(0x6f034,'shl','eax,cl'),
       (0x6f036,'test','ebx,eax'),(0x6f038,'je','2006f098'),(0x6f03a,'test','[edx+2ah],1'),
       (0x6f045,'fld','[edx+40h]'),(0x6f052,'fcomp','201255ech'),
       (0x6f265,'mov','200ea5d0h'),(0x6f276,'mov','[edx+eax*4],ecx'),(0x6f280,'add','74h'),
       (0x6f28e,'call','2006ebb0'),(0x6f296,'mov','[201255d4h]'),(0x6f0b0,'mov','201255d4h'))
print("PASS static allocation, placement, remap, names, origin, command, empty goal search")
