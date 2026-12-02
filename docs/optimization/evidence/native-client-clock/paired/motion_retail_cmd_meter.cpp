// Passive, single-site x86 debugger observation of this private stock renderer only.
#include <windows.h>
#include <dbgeng.h>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <fstream>
struct Row {
    LONGLONG returned,readEnd;
    long tid,frame,game,cg,view,a,b,ps;
    unsigned char command[44];
    int commandNumber, commandNumberAfter, commandCoherent, clientNow, clientPrev;
    int w,h;float fovx,fovy,v[12],pos[3],angle[3];bool coherent;
};
static LONGLONG now(){LARGE_INTEGER q;QueryPerformanceCounter(&q);return q.QuadPart;}
static HANDLE proc;
static bool readmem(DWORD p,void *v,SIZE_T s){SIZE_T n;return p && ReadProcessMemory(proc,(void*)(uintptr_t)p,v,s,&n)&&n==s;}
static int word(DWORD p,int d=-1){int w;return readmem(p,&w,4)?w:d;}
int wmain(int argc,wchar_t**argv){
    if(argc!=7)return 2;
    // The launcher has already validated its own stock GAME and CGAME file hashes.
    DWORD pid=wcstoul(argv[1],0,10), cg=wcstoul(argv[2],0,16),game=wcstoul(argv[3],0,16);
    proc=OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION|PROCESS_VM_READ|SYNCHRONIZE,FALSE,pid);
    WCHAR path[1024]={};DWORD pathlen=1024;
    if(!proc||!QueryFullProcessImageNameW(proc,0,path,&pathlen)||_wcsicmp(wcsrchr(path,L'\\')?wcsrchr(path,L'\\')+1:path,L"CoDSP.exe"))return 3;
    unsigned char site[6],expected[]={0xff,0x15,0x2c,0x30,0x53,0};
    if(!readmem(0x4ffba3,site,6)||memcmp(site,expected,6))return 4;
    IDebugClient*cli=0;IDebugControl*ctrl=0;IDebugRegisters*reg=0;IDebugSystemObjects*sys=0;IDebugBreakpoint*bp=0;
    HRESULT hr=DebugCreate(__uuidof(IDebugClient),(void**)&cli);
    if(FAILED(hr)||FAILED(cli->QueryInterface(__uuidof(IDebugControl),(void**)&ctrl))||FAILED(cli->QueryInterface(__uuidof(IDebugRegisters),(void**)&reg))||FAILED(cli->QueryInterface(__uuidof(IDebugSystemObjects),(void**)&sys)))return 5;
    ctrl->AddEngineOptions(DEBUG_ENGOPT_INITIAL_BREAK);
    if(FAILED(hr=cli->AttachProcess(0,pid,DEBUG_ATTACH_DEFAULT))||(hr=ctrl->WaitForEvent(0,12000))!=S_OK){printf("attach %08lx\n",hr);return 6;}
    printf("attached %08lx\n",hr);
    if(FAILED(hr=ctrl->AddBreakpoint(DEBUG_BREAKPOINT_DATA,DEBUG_ANY_ID,&bp))||FAILED(hr=bp->SetOffset(0x4ffba9))||FAILED(hr=bp->SetDataParameters(1,DEBUG_BREAK_EXECUTE))||FAILED(hr=bp->AddFlags(DEBUG_BREAKPOINT_ENABLED))){printf("tracepoint %08lx\n",hr);cli->DetachProcesses();return 7;}
    FILE *ready=_wfopen(argv[5],L"wb");if(ready){fputs("ready",ready);fclose(ready);}
    std::vector<Row> rows;rows.reserve(9000);
    UINT64 initial=GetTickCount64();int unexpected=0,seen=0;
    while(GetTickCount64()-initial<125000&&WaitForSingleObject(proc,0)==WAIT_TIMEOUT){
        if(GetFileAttributesW(argv[6])!=INVALID_FILE_ATTRIBUTES)break;
        if(FAILED(hr=ctrl->SetExecutionStatus(DEBUG_STATUS_GO))||(hr=ctrl->WaitForEvent(0,12000))!=S_OK)break;
        LONGLONG t=now();ULONG64 ip=0;ULONG tid=0;
        if(FAILED(reg->GetInstructionOffset(&ip))||ip!=0x4ffba9){++unexpected;continue;}
        sys->GetCurrentThreadSystemId(&tid);Row r={};r.returned=t;r.tid=tid;r.frame=++seen;
        DWORD snaps[2]={};unsigned char ref[80]={},ps[0xbc]={};
        if(readmem(cg+0x125724,ref,80)&&readmem(cg+0x10b8a8,snaps,8)&&readmem(snaps[0]+8,ps,sizeof(ps))){
            memcpy(&r.w,ref+8,8);memcpy(&r.fovx,ref+16,8);memcpy(r.v,ref+24,48);memcpy(&r.view,ref+72,4);
            r.game=word(game+0x2db258);r.cg=word(cg+0x11e0a4);r.a=word(snaps[0]+4);r.b=word(snaps[1]+4);
            memcpy(&r.ps,ps,4);memcpy(r.pos,ps+0x14,12);memcpy(r.angle,ps+0xb0,12);
            r.coherent=r.w>0&&r.cg==r.view&&r.fovx>0&&r.fovx<179&&r.a>0;
        }
        r.commandNumber = word(0x142fe18);
        const DWORD commandSlot = 0x142f318 + (r.commandNumber & 63) * sizeof r.command;
        const bool commandRead = readmem(commandSlot, r.command, sizeof r.command);
        r.clientNow = word(0x142e260);
        r.clientPrev = word(0x142e264);
        r.commandNumberAfter = word(0x142fe18);
        r.commandCoherent = commandRead && r.commandNumber > 0 && r.commandNumber == r.commandNumberAfter;
        r.readEnd=now();rows.push_back(r);
    }
    ctrl->RemoveBreakpoint(bp);cli->DetachProcesses();
    LARGE_INTEGER hz;QueryPerformanceFrequency(&hz);
    FILE*f=_wfopen(argv[4],L"wb");if(!f)return 9;
    fputs("present_qpc,read_end_qpc,hz,tid,frame,coherent,game_ms,cg_ms,refdef_ms,snap_a_ms,snap_b_ms,ps_ms,width,height,fov_x,fov_y,view_x,view_y,view_z,forward_x,forward_y,forward_z,right_x,right_y,right_z,up_x,up_y,up_z,ps_x,ps_y,ps_z,ps_pitch,ps_yaw,ps_roll,cmd_before,cmd_after,cmd_coherent,cmd_ms,cl_ms,cl_prev_ms,cmd_bytes\n",f);
    for(const auto&r:rows){
        fprintf(f,"%lld,%lld,%lld,%ld,%ld,%d,%ld,%ld,%ld,%ld,%ld,%ld,%d,%d,%.9g,%.9g",r.returned,r.readEnd,hz.QuadPart,r.tid,r.frame,(int)r.coherent,r.game,r.cg,r.view,r.a,r.b,r.ps,r.w,r.h,r.fovx,r.fovy);
        for(float v:r.v)fprintf(f,",%.9g",v);for(float v:r.pos)fprintf(f,",%.9g",v);for(float v:r.angle)fprintf(f,",%.9g",v);int commandTime = -1;
        if (r.commandCoherent) memcpy(&commandTime, r.command, sizeof commandTime);
        fprintf(f,",%d,%d,%d,%d,%d,%d,", r.commandNumber, r.commandNumberAfter, r.commandCoherent,
                commandTime, r.clientNow, r.clientPrev);
        for (unsigned char value : r.command) fprintf(f,"%02x", (unsigned)value);
        fputc('\n',f);
    }
    fclose(f);printf("WGL returns=%u other-events=%d HRESULT=%08lx\n",(unsigned)rows.size(),unexpected,hr);
    sys->Release();reg->Release();ctrl->Release();cli->Release();CloseHandle(proc);return rows.empty()?8:0;
}
