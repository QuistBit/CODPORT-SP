/* Standalone finite sampler sanity fixture; contains no GAME implementation. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
static volatile uint32_t probeSink;
#pragma code_seg(push, ".wprobe")
__declspec(noinline) uint32_t Wow64SamplingProbe(uint32_t seed) {
    uint32_t i,value=seed;
    for(i=0;i<UINT32_C(1048576);++i) {
        value=value*UINT32_C(1664525)+UINT32_C(1013904223);
        value=(value<<7)|(value>>25);
    }
    probeSink=value;return value;
}
#pragma code_seg(pop)
__declspec(noinline) uint32_t Wow64SamplingStep(uint32_t seed) {
    volatile uint32_t value=Wow64SamplingProbe(seed);
    return value^UINT32_C(0xa58f713c);
}
int main(int argc,char **argv) {
    char path[MAX_PATH],input[32]={0};DWORD length,available=0,read=0;
    uint32_t state=UINT32_C(0x12345678);unsigned long long rounds=0;
    ULONGLONG start=GetTickCount64();HANDLE control=GetStdHandle(STD_INPUT_HANDLE);
    HMODULE image=GetModuleHandleA(NULL);(void)argv;
    if(argc!=1)return 2;
    length=GetModuleFileNameA(NULL,path,MAX_PATH);
    if(!length||length>=MAX_PATH)return 2;
    for(length=0;path[length];++length) {
        if(path[length]=='\\')path[length]='/';
        if((unsigned char)path[length]<32||path[length]=='"')return 2;
    }
    printf("WOW64_FIXTURE_READY {\"schema\":1,\"pid\":%lu,\"tid\":%lu,\"image_path\":\"%s\",\"image_base\":%lu,\"probe_rva\":%lu,\"pointer_bits\":32,\"watchdog_ms\":15000,\"probe_iterations\":1048576}\n",
        GetCurrentProcessId(),GetCurrentThreadId(),path,(unsigned long)(uintptr_t)image,
        (unsigned long)((uintptr_t)&Wow64SamplingProbe-(uintptr_t)image));fflush(stdout);
    while(GetTickCount64()-start<15000) {
        state=Wow64SamplingStep(state);++rounds;
        if(!PeekNamedPipe(control,NULL,0,NULL,&available,NULL))return 2;
        if(available) {
            if(!ReadFile(control,input,sizeof(input)-1,&read,NULL)||read!=5||memcmp(input,"stop\n",5))return 2;
            printf("WOW64_FIXTURE_STOP {\"schema\":1,\"rounds\":%llu,\"state\":%lu,\"elapsed_ms\":%llu}\n",rounds,(unsigned long)state,(unsigned long long)(GetTickCount64()-start));
            fflush(stdout);return 0;
        }
    }
    fputs("WOW64 fixture watchdog expired\n",stderr);return 3;
}
