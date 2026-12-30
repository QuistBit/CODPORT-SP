"""Read installed CoD BSP/GSC metadata only. Never save original resource payloads."""
import collections,hashlib,json,re,struct,subprocess,zipfile
from pathlib import Path
R=Path(r'C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime')
MAIN=Path(r'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main')
OUT=R/'docs/optimization/native-game-runtime/evidence/iteration-0036/campaign-module-metadata.json'
PARENT='6b1260f143ccb06b11f480124fbde7e5b94a4ed9'
SRC='5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a'
CAPACITY=32
def sha(b):return hashlib.sha256(b).hexdigest()
def lower(s):return ''.join(chr(ord(c)+32)if'A'<=c<='Z'else c for c in s)
def fskey(s):return lower(s.replace('\\','/').replace(':','/'))
def need(ok,msg):
 if not ok:raise ValueError(msg)

def tokens(data):
 # Source-aligned COM_ParseExt: comments/whitespace; quoted bytes have no
 # backslash-escape rule. This is a finite metadata parser, not a VM.
 end=data.find(b'\0');data=data[:end]if end>=0 else data;i=0;n=len(data)
 while i<n:
  while i<n and data[i]<=32:i+=1
  if i==n:return
  if data[i:i+2]==b'//':
   j=data.find(b'\n',i+2);i=n if j<0 else j;continue
  if data[i:i+2]==b'/*':
   j=data.find(b'*/',i+2);need(j>=0,'Closed entity comment');i=j+2;continue
  if data[i]==34:
   j=data.find(b'"',i+1);need(j>=0,'Closed quoted entity token');raw=data[i+1:j];i=j+1
  else:
   j=i
   while j<n and data[j]>32:j+=1
   raw=data[i:j];i=j
  need(len(raw)<1024,'Entity metadata token within actual buffer domain')
  yield raw.decode('latin1')

def entities(payload):
 stream=iter(tokens(payload));rows=[]
 while True:
  try:first=next(stream)
  except StopIteration:return rows
  need(first=='{','Entity open brace');pairs=[]
  while True:
   key=next(stream,None);need(key is not None,'Entity closing brace')
   if key=='}':break
   value=next(stream,None);need(value is not None and value!='}','Entity key/value pair');pairs.append((key,value))
  rows.append(pairs)

def member(meta,archive,ordinal,data):
 return {'archive':archive,'zip_ordinal':ordinal,'member':meta.filename,'fs_key':fskey(meta.filename),'bytes':len(data),'crc32':f'{meta.CRC:08x}','sha256':sha(data)}

def analyze_bsp(meta):
 data=meta.pop('_payload');need(data[:4]==b'IBSP'and struct.unpack_from('<I',data,4)[0]==59,'Original BSP59 domain')
 need(len(data)>=272,'BSP59 header');offset,length=struct.unpack_from('<ii',data,8+29*8)
 need(offset>=272 and length>=20 and offset<=len(data)and length<=len(data)-offset,'Retail entity lump29 bounds')
 payload=data[offset:offset+length];pairs=entities(payload);classes=collections.defaultdict(list);all_classnames=[];dups=[];other_aitype_fields=[]
 for ordinal,row in enumerate(pairs):
  found=[v for k,v in row if k=='classname']
  if len(found)>1:dups.append({'entity_ordinal':ordinal,'values':found})
  if found:
   value=found[0];all_classnames.append((ordinal,value))
   if lower(value[:6])=='actor_':classes[value].append(ordinal)
  for k,v in row:
   if lower(k)in('aitype','script_aitype'):other_aitype_fields.append({'entity_ordinal':ordinal,'key':k,'name':v})
 class_rows=[]
 for name,ids in sorted(classes.items()):
  suffix=name[6:];canonical=lower(suffix);shape=bool(re.fullmatch('[A-Za-z0-9_]{1,120}',suffix))
  accepted=name.startswith('actor_')and bool(re.fullmatch('[a-z0-9_]{1,120}',suffix))
  class_rows.append({'classname':name,'suffix':suffix,'ascii_lower_suffix':canonical,'occurrences':len(ids),'entity_ordinals':ids,'baseline_lowercase_grammar_accepted':accepted,'ascii_casefold_grammar_accepted':shape,'exact_lowercase_prefix':name.startswith('actor_'),'raw_module':'aitype/'+suffix,'canonical_module':'aitype/'+canonical if shape else None})
 byfold=collections.defaultdict(list)
 for row in class_rows:byfold[row['ascii_lower_suffix']].append(row['suffix'])
 raw_count=len(classes);fold_count=len(byfold)
 actor_occ=[(i,name)for i,name in all_classnames if lower(name[:6])=='actor_']
 bad=[(i,name)for i,name in actor_occ if not(name.startswith('actor_')and re.fullmatch('[a-z0-9_]{1,120}',name[6:]))]
 meta.update(entity_lump={'index':29,'offset':offset,'bytes':length,'sha256':sha(payload)},entity_count=len(pairs),classname_count=len(all_classnames),max_entity_pairs=max((len(x)for x in pairs),default=0),duplicate_classname_keys=dups,actor_occurrences=len(actor_occ),distinct_raw_actor_suffixes=raw_count,distinct_ascii_lower_suffixes=fold_count,capacity=CAPACITY,raw_exceeds_capacity=raw_count>CAPACITY,canonical_exceeds_capacity=fold_count>CAPACITY,casefold_suffix_alias_groups=[{'canonical_suffix':k,'raw_suffixes':v}for k,v in sorted(byfold.items())if len(v)>1],first_baseline_grammar_refusal={'entity_ordinal':bad[0][0],'classname':bad[0][1]}if bad else None,actor_classes=class_rows,explicit_aitype_fields=other_aitype_fields,map_category='mp-path'if '/mp/'in fskey(meta['member'])else'non-mp-path')
 return meta

def main():
 need(not OUT.exists(),'Preserve prior census');need(subprocess.check_output(['git','rev-parse',PARENT+':src'],cwd=R,text=True).strip()==SRC,'Pinned original source tree')
 archives=[];scripts=[];maps=[]
 paths=sorted(MAIN.glob('*.pk3'),key=lambda p:lower(p.name));need(len(paths)==16,'Installed 16 archives')
 for pi,path in enumerate(paths):
  with zipfile.ZipFile(path)as z:
   count_gsc=0;count_bsp=0
   for zi,info in enumerate(z.infolist()):
    if info.is_dir():continue
    key=fskey(info.filename)
    if key.endswith('.gsc'):
     data=z.read(info);scripts.append(member(info,path.name,zi,data));count_gsc+=1
    elif key.endswith('.bsp'):
     data=z.read(info);row=member(info,path.name,zi,data);row['_payload']=data;maps.append(analyze_bsp(row));count_bsp+=1
   archives.append({'name':path.name,'bytes':path.stat().st_size,'entry_count':len(z.infolist()),'GSC_members':count_gsc,'BSP_members':count_bsp,'PK3_sort_ordinal':pi})
 scriptgroups=collections.defaultdict(list);mapgroups=collections.defaultdict(list)
 for row in scripts:scriptgroups[row['fs_key']].append(row)
 for row in maps:mapgroups[row['fs_key']].append(row)
 # Main-only installed archive set has no sp_/mp_ pack-name exceptions.
 need(all(not p.name.startswith(('sp_','mp_'))for p in paths),'No special pack ordering branch')
 order={x['name']:i for i,x in enumerate(archives)}
 def effective(rows):return max(rows,key=lambda x:(order[x['archive']],x['zip_ordinal']))
 duplicate_gsc=[{'fs_key':key,'raw_member_spellings':sorted(set(x['member']for x in rows)),'distinct_content_hashes':len(set(x['sha256']for x in rows)),'members':[{'archive':x['archive'],'member':x['member'],'bytes':x['bytes'],'sha256':x['sha256']}for x in rows],'effective_Main_archive_member':{'archive':effective(rows)['archive'],'member':effective(rows)['member'],'sha256':effective(rows)['sha256']}}for key,rows in sorted(scriptgroups.items())if len(rows)>1]
 modules={};missing=[]
 for row in maps:
  for cls in row['actor_classes']:
   key=fskey(cls['raw_module']+'.gsc');candidates=scriptgroups.get(key,[]);cls['script_fs_key']=key;cls['script_members']=[{'archive':x['archive'],'member':x['member'],'bytes':x['bytes'],'sha256':x['sha256']}for x in candidates];cls['script_found_by_FS_casefold']=bool(candidates);cls['exact_case_script_member_present']=any(x['member']==cls['raw_module']+'.gsc'for x in candidates)
   if not candidates:missing.append({'map':row['member'],'classname':cls['classname'],'module_fs_key':key})
   m=modules.setdefault(key,{'canonical_module':key[:-4],'raw_classnames':set(),'raw_modules':set(),'maps':set(),'occurrences':0,'script_members':cls['script_members']});m['raw_classnames'].add(cls['classname']);m['raw_modules'].add(cls['raw_module']);m['maps'].add(row['fs_key']);m['occurrences']+=cls['occurrences']
 for m in modules.values():
  for k in('raw_classnames','raw_modules','maps'):m[k]=sorted(m[k])
 nonmp=[effective(v)for k,v in sorted(mapgroups.items())if '/mp/'not in k]
 effective_maps=[effective(v)for k,v in sorted(mapgroups.items())]
 grammar_bad=sorted(set(x['classname']for m in maps for x in m['actor_classes']if not x['baseline_lowercase_grammar_accepted']))
 report={'schema':1,'status':'completed_original_metadata_census','source_parent':PARENT,'production_src_tree':SRC,'generator_sha256':sha(Path(__file__).read_bytes()),'main':str(MAIN),'resource_payloads_written':False,'original_GSC_or_BSP_text_published':False,'scope':'Every BSP/GSC member in all 16 installed Main PK3 archives; static metadata only, not runtime classname/usage/capacity or full campaign acceptance','parsing':{'BSP_version':59,'retail_entity_lump':29,'token_model':'COM_ParseExt whitespace/comments/quoted tokens without backslash escape; G_SpawnString first exact classname key','max_token_bytes':1023,'capacity_source':'GSC_ACTOR_BOOTSTRAP_MODULE_CAPACITY=32','source_parent_grammar':'exact actor_ prefix, suffix [a-z0-9_]{1,120}'},'FS_assumption':{'scope':'Main archive-only search; no fs_homepath/mod/loose overrides or current live VFS inspection','archive_precedence':'later alphabetical installed PK3 shadows earlier, as FS_AddGameDirectory for this no-sp_/mp_ set','member_identity':'ASCII lower plus separator normalization matches these ASCII actor-module paths; current ENGINE also lowercases loaded ZIP names','within_archive_duplicate_key_handling':'all metadata retained; effective marker uses last central-directory row only if relevant, not a universal proof'},'archives':archives,'counts':{'archives':len(archives),'BSP_member_records':len(maps),'unique_BSP_FS_keys':len(mapgroups),'non_mp_unique_maps':len(nonmp),'GSC_member_records':len(scripts),'unique_GSC_FS_keys':len(scriptgroups),'aitype_GSC_member_records':sum(x['fs_key'].startswith('aitype/')for x in scripts),'unique_actor_module_FS_keys_from_BSP':len(modules),'actor_class_occurrences_all_BSP_members':sum(x['actor_occurrences']for x in maps),'non_mp_effective_actor_class_occurrences':sum(x['actor_occurrences']for x in nonmp),'maximum_non_mp_raw_modules':max((x['distinct_raw_actor_suffixes']for x in nonmp),default=0),'maximum_non_mp_canonical_modules':max((x['distinct_ascii_lower_suffixes']for x in nonmp),default=0)},'baseline_grammar_rejected_stock_classnames':grammar_bad,'casefold_grammar_rejected_stock_classnames':sorted(set(x['classname']for m in maps for x in m['actor_classes']if not x['ascii_casefold_grammar_accepted'])),'prefix_case_variants':sorted(set(x['classname']for m in maps for x in m['actor_classes']if not x['exact_lowercase_prefix'])),'per_map_capacity_exceeded':[{'map':x['member'],'raw':x['distinct_raw_actor_suffixes'],'canonical':x['distinct_ascii_lower_suffixes']}for x in effective_maps if x['canonical_exceeds_capacity']],'per_map_casefold_alias_groups':[{'map':x['member'],'groups':x['casefold_suffix_alias_groups']}for x in effective_maps if x['casefold_suffix_alias_groups']],'missing_actor_module_resources':missing,'duplicate_GSC_FS_keys':duplicate_gsc,'duplicate_BSP_FS_keys':[{'fs_key':k,'members':[{'archive':x['archive'],'member':x['member'],'sha256':x['sha256']}for x in v]}for k,v in sorted(mapgroups.items())if len(v)>1],'actor_modules_from_BSP':sorted(modules.values(),key=lambda x:x['canonical_module']),'BSP_members':sorted(maps,key=lambda x:(x['fs_key'],order[x['archive']])),'GSC_members':sorted(scripts,key=lambda x:(x['fs_key'],order[x['archive']],x['zip_ordinal']))}
 OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(report,indent=2,ensure_ascii=True)+'\n',encoding='utf-8',newline='\n')
 print(json.dumps({'status':report['status'],'output':str(OUT),'bytes':OUT.stat().st_size,'sha256':sha(OUT.read_bytes()),'counts':report['counts'],'grammar_bad':grammar_bad,'casefold_bad':report['casefold_grammar_rejected_stock_classnames'],'prefix_case':report['prefix_case_variants'],'cap_exceeded':report['per_map_capacity_exceeded'],'module_missing':missing,'duplicate_GSC_keys':len(duplicate_gsc)}))
if __name__=='__main__':main()
