"""Bounded read-only scalar UI sampling for an explicitly launcher-owned port process.

No attach/debug/injection/suspension, no writes, no arbitrary memory/string export.
Only qualified module RVAs and actual x86 header layouts are accepted.
"""
import argparse
import ctypes as C
from ctypes import wintypes as W
import hashlib
import json
from pathlib import Path
import struct
import time
from native_campaign_runtime import Module, process_identity, pin


def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def require(test, text):
    if not test:raise ValueError(text)


class Reader:
    def __init__(self, owner):
        self.api=C.WinDLL('kernel32',use_last_error=True)
        for n,args,rest in [
            ('OpenProcess',[W.DWORD,W.BOOL,W.DWORD],W.HANDLE),
            ('CloseHandle',[W.HANDLE],W.BOOL),
            ('GetProcessTimes',[W.HANDLE]+[C.POINTER(W.FILETIME)]*4,W.BOOL),
            ('ReadProcessMemory',[W.HANDLE,C.c_void_p,C.c_void_p,C.c_size_t,C.POINTER(C.c_size_t)],W.BOOL),
            ('CreateToolhelp32Snapshot',[W.DWORD,W.DWORD],W.HANDLE),
            ('Module32FirstW',[W.HANDLE,C.POINTER(Module)],W.BOOL),
            ('Module32NextW',[W.HANDLE,C.POINTER(Module)],W.BOOL)]:
            f=getattr(self.api,n);f.argtypes=args;f.restype=rest
        self.owner=owner
        self.handle=self.api.OpenProcess(0x1000|0x10,False,owner['pid'])
        if not self.handle:raise C.WinError(C.get_last_error())
        try:require(process_identity(self.api,self.handle,owner['pid'])==owner,'Owned process identity mismatch')
        except BaseException:self.close();raise

    def close(self):
        if self.handle:self.api.CloseHandle(self.handle);self.handle=None

    def read(self, address, size):
        require(0<address<0x100000000 and 0<size<=256*1024 and address+size<=0x100000000,'Bounded PE32 read')
        out=C.create_string_buffer(size);got=C.c_size_t()
        if not self.api.ReadProcessMemory(self.handle,address,out,size,C.byref(got)) or got.value!=size:
            raise C.WinError(C.get_last_error())
        return out.raw

    def modules(self, specification):
        snapshot=self.api.CreateToolhelp32Snapshot(8|16,self.owner['pid'])
        if snapshot==C.c_void_p(-1).value:raise C.WinError(C.get_last_error())
        found={}
        try:
            m=Module();m.size=C.sizeof(m);ok=self.api.Module32FirstW(snapshot,C.byref(m))
            while ok:
                for key,spec in specification.items():
                    if Path(m.path).name.casefold()==Path(spec['accepted_path']).name.casefold():
                        actual=pin(m.path)
                        require(actual['sha256']==spec['accepted_sha256'],'Loaded module SHA mismatch')
                        require(Path(m.path).parent==Path(self.owner['image']).parent,'Module outside own private runtime')
                        found[key]={**actual,'base':C.cast(m.base,C.c_void_p).value,'image_bytes':m.base_size}
                ok=self.api.Module32NextW(snapshot,C.byref(m))
        finally:self.api.CloseHandle(snapshot)
        return found


def sample(reader,modules,spec,layout):
    u=modules['ui']['base'];w=modules['wolf']['base']
    ur=spec['ui']['symbols'];wr=spec['wolf']['symbols']
    def rv(name):return u+ur[name]['rva']
    def i(address):return struct.unpack('<i',reader.read(address,4))[0]
    def ptr(address):return struct.unpack('<I',reader.read(address,4))[0]
    off=layout['ui']['offsetof'];size=layout['ui']['sizeof'];constants=layout['ui']['constants']
    cls=w+wr['_cls']['rva'];info=rv('_uiInfo')
    before=[i(cls+layout['client']['offsetof']['clientStatic_t.keyCatchers']),i(rv('_menuCount')),
            i(info+off['uiInfo_t.uiDC.cursorx']),i(info+off['uiInfo_t.uiDC.cursory'])]
    require(0<=before[1]<=constants['MAX_MENUS'],'Menu count outside actual header bounds')
    menus=[]
    for index in range(before[1]):
        address=rv('_Menus')+index*size['menuDef_t'];data=reader.read(address,size['menuDef_t'])
        def mi(name):return struct.unpack_from('<i',data,off['menuDef_t.'+name])[0]
        flags=mi('window.flags');count=mi('itemCount')
        require(0<=count<=constants['MAX_MENUITEMS'],'Item count outside actual header bounds')
        if not flags&constants['WINDOW_VISIBLE']:continue
        menu={'index':index,'flags':flags,'focused':bool(flags&constants['WINDOW_HASFOCUS']),
              'rect':list(struct.unpack_from('<4f',data,off['menuDef_t.window.rect'])),
              'item_count':count,'cursor_item':mi('cursorItem'),'items':[]}
        for j in range(count):
            address=struct.unpack_from('<I',data,off['menuDef_t.items']+j*4)[0]
            if not address:continue
            item=reader.read(address,size['itemDef_t'])
            def ii(name):return struct.unpack_from('<i',item,off['itemDef_t.'+name])[0]
            f=ii('window.flags')
            if f&(constants['WINDOW_HASFOCUS']|constants['WINDOW_MOUSEOVER']):
                menu['items'].append({'index':j,'flags':f,'type':ii('type'),
                    'rect':list(struct.unpack_from('<4f',item,off['itemDef_t.window.rect'])),
                    'text_rect':list(struct.unpack_from('<4f',item,off['itemDef_t.textRect'])),
                    'action_pointer_nonzero':ii('action')!=0})
        menus.append(menu)
    after=[i(cls+layout['client']['offsetof']['clientStatic_t.keyCatchers']),i(rv('_menuCount')),
           i(info+off['uiInfo_t.uiDC.cursorx']),i(info+off['uiInfo_t.uiDC.cursory'])]
    return {'catchers':before[0],'client_state':i(cls),'menu_count':before[1],
            'cursor':before[2:],'dc_matches_uiInfo':ptr(rv('_DC'))==info,
            'ui_time':i(info+off['uiInfo_t.uiDC.realTime']),'open_menu_count':i(rv('_openMenuCount')),
            'waiting_for_key':i(rv('_g_waitingForKey')),'editing_field':i(rv('_g_editingField')),
            'visible_menus':menus,'bracket_equal':before==after,
            'atomic_snapshot_claim':False,'configured_action_is_execution':False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ['report','symbols','layout','out']:p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--seconds',type=int,default=30);p.add_argument('--interval-ms',type=int,default=100)
    a=p.parse_args();require(1<=a.seconds<=120 and 20<=a.interval_ms<=1000,'Bounded sampling interval')
    require(not a.out.exists(),'Fresh metadata output required')
    report=load(a.report);require(report['case']=='port','Port only')
    spec=load(a.symbols);proof_path=Path(spec['mapping_proof'])
    require(hashlib.sha256(proof_path.read_bytes()).hexdigest()==spec['mapping_proof_sha256'],'RVA proof hash')
    proof=load(proof_path)
    require(proof.get('source_edits') is False and proof.get('passed') is True,'Qualified MAP relink proof')
    for key in ['wolf','ui']:
        entry=proof['modules'][key]
        require(entry['returncode']==0 and entry['inputs_unchanged'] and entry['comparison']['passed']
                and entry['comparison']['unexplained_difference_count']==0,'MAP byte/input proof')
        for section in entry['comparison']['sections']:
            require(section['equal_after_enumerated_timestamp_normalization'],'MAP section proof')
            if section['name'] in ['.text','.data','.reloc','.fptable']:
                require(section['raw_equal'],'Executable/data/relocation bytes changed')
        require(pin(spec['modules'][key]['map'])['sha256']==spec['modules'][key]['map_sha256'],'MAP input hash')
    require(hashlib.sha256(a.layout.read_bytes()).hexdigest()=='26ea65d8b589242177bfe7d8e0f0d6318c1a27e3e5bb1ffa8ce0cbcecf71748f','Actual x86 header layout pin')
    layout=load(a.layout);require(layout['pointer_bytes']==4 and layout['ui']['sizeof']['menuDef_t']==2312,'Qualified native x86 layout')
    reader=Reader(report['owner']);records=[];start=time.monotonic()
    output={'source_head':report['source_head'],'src_tree':report['production_src_tree'],'owner':report['owner'],
            'read_only':True,'process_writes':False,'strings_or_payloads_exported':False,
            'symbols_sha256':hashlib.sha256(a.symbols.read_bytes()).hexdigest(),
            'layout_sha256':hashlib.sha256(a.layout.read_bytes()).hexdigest(),'records':records}
    try:
        modules=reader.modules(spec['modules']);require(set(modules)=={'wolf','ui'},'Qualified UI not loaded yet')
        output['loaded_modules']=modules
        while time.monotonic()-start<a.seconds:
            require(process_identity(reader.api,reader.handle,reader.owner['pid'])==reader.owner,'Owned process changed')
            records.append({'t_seconds':time.monotonic()-start,**sample(reader,modules,spec['modules'],layout)})
            a.out.write_text(json.dumps(output,indent=2,allow_nan=False)+'\n',encoding='utf-8')
            time.sleep(a.interval_ms/1000)
        output['completed']=True
    finally:
        reader.close();output['wall_seconds']=time.monotonic()-start
        a.out.write_text(json.dumps(output,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({'samples':len(records),'completed':True,'read_only':True}))


if __name__=='__main__':main()
