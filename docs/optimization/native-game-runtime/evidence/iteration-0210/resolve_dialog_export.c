
#include <windows.h>
#include <stdio.h>
#include <stdint.h>
int main(void){HMODULE h=LoadLibraryA("user32.dll");IMAGE_DOS_HEADER*d=(IMAGE_DOS_HEADER*)h;IMAGE_NT_HEADERS*n=(IMAGE_NT_HEADERS*)((char*)h+d->e_lfanew);IMAGE_EXPORT_DIRECTORY*e=(IMAGE_EXPORT_DIRECTORY*)((char*)h+n->OptionalHeader.DataDirectory[0].VirtualAddress);DWORD*names=(DWORD*)((char*)h+e->AddressOfNames);WORD*ord=(WORD*)((char*)h+e->AddressOfNameOrdinals);DWORD*funcs=(DWORD*)((char*)h+e->AddressOfFunctions);DWORD i;printf("base=%p size=%lx MessageBoxA=%p target=75dc1490\n",(void*)h,n->OptionalHeader.SizeOfImage,(void*)(uintptr_t)GetProcAddress(h,"MessageBoxA"));for(i=0;i<e->NumberOfNames;i++){const char*name=(char*)h+names[i];if((uintptr_t)h+funcs[ord[i]]==0x75dc1490)printf("RAW_MATCH %s\n",name);if((uintptr_t)GetProcAddress(h,name)==0x75dc1490)printf("MATCH %s\n",name);}return 0;}
