"""Read-only original PE/table/range identities, no disassembler or native run."""
from pathlib import Path
import hashlib,json,struct
ROOT=Path(r'C:/Users/Administrator/Documents/Codex/CODPORT-SP-native-game-runtime')
E=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0037'
def req(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(p):
 p=Path(p).resolve();b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':sha(b)}
d=json.loads((E/'original-native-metadata.json').read_bytes());index=json.loads((E/'packed/raw-index.json').read_bytes());rawpaths={r['path']for r in index['raw_records']};files=[]
for row in d['original_binaries']:
 p=Path(row['path']);raw=p.read_bytes();req(len(raw)==row['bytes']and sha(raw)==row['sha256'],'Exact original binary identity');pe=struct.unpack_from('<I',raw,0x3c)[0];req(raw[pe:pe+4]==b'PE\0\0','PE signature');machine,n=struct.unpack_from('<HH',raw,pe+4);optbytes=struct.unpack_from('<H',raw,pe+20)[0];opt=pe+24;req(machine==row['machine']==332 and struct.unpack_from('<H',raw,opt)[0]==267,'PE32 COFF/optional header');image=struct.unpack_from('<I',raw,opt+28)[0];req(image==row['image_base'],'Actual image base');sections=[]
 for i in range(n):
  at=opt+optbytes+i*40;name=raw[at:at+8].rstrip(b'\0').decode();virtual,rva,size,offset=struct.unpack_from('<IIII',raw,at+8);flags=struct.unpack_from('<I',raw,at+36)[0];sections.append({'name':name,'rva':rva,'virtual_bytes':virtual,'raw_offset':offset,'raw_bytes':size,'executable':bool(flags&0x20000000)})
 req(sections==row['sections'],'Independent actual PE section metadata')
 def address(va,count):
  rva=va-image;hits=[s for s in sections if s['rva']<=rva and rva+count<=s['rva']+s['raw_bytes']];req(len(hits)==1,'Unique file-backed VA mapping');s=hits[0];return s,s['raw_offset']+rva-s['rva']
 witnesses=[]
 for w in row['native_string_pointer_witnesses']:
  s,at=address(w['string_VA'],len(w['name'])+1);req(at==w['string_file_offset']and s['name']==w['string_section']and raw[at:at+len(w['name'])+1]==w['name'].encode()+b'\0','Actual name string identity')
  for ref in w['pointer_references']:
   s,at=address(ref['pointer_VA'],12);words=list(struct.unpack_from('<III',raw,at));req(at==ref['pointer_file_offset']and s['name']==ref['section']and words==ref['possible_name_function_flags_words']and words[0]==w['string_VA'],'Actual data tuple readback');code,_=address(words[1],1);req(code['executable']is True and ref['second_word_in_executable_CODE']is True,'Possible function pointer targets actual executable section')
  req(w['function_body_or_semantics_claim']is False,'String/tuple proof does not claim complete semantics');witnesses.append({'name':w['name'],'tuple_count':len(w['pointer_references']),'semantic_implementation_claim':False})
 ranges=[]
 if p.name.lower()=='gamex86.dll':
  for r in d['bounded_retail_instruction_observations']['range_decodes']:
   a,z=map(lambda x:int(x,16),r['requested_range']);_,at=address(a,z-a);req(sha(raw[at:at+z-a])==r['raw_range_sha256'],'Exact original bounded range bytes');dump=r['bounded_disassembly'];dumpbytes=Path(dump['scratch_path']).read_bytes();req(len(dumpbytes)==dump['bytes']and sha(dumpbytes)==dump['sha256']and dump['scratch_path']not in rawpaths,'Scratch disassembly pinned and not losslessly packed');ranges.append({'native':r['native'],'requested_range':r['requested_range'],'raw_range_sha256':r['raw_range_sha256'],'scratch_disassembly_hash_only':True})
 files.append({'file':pin(p),'actual_sections_checked':len(sections),'name_tuple_witnesses':witnesses,'bounded_range_identities':ranges})
out={'schema':1,'status':'passed','source_metadata':pin(E/'original-native-metadata.json'),'files':files,'original_text_or_binary_payload_written':False,'native_or_disassembler_jobs_invoked':0,'instructions_redecoded_by_this_auditor':False,'full_native_semantics_claim':False,'script':pin(__file__)}
dest=Path(__file__).with_suffix('.json');dest.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps({'status':'passed','output':pin(dest),'binary_files':len(files)}))
